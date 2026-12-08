"""Replay and verify the archived policy-list observations."""
import argparse
import csv
import gzip
import json
import platform
import sys
from importlib.metadata import version
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from src.repro import records, obtain_capture, parse_warc, header_map, sha256

FIELDS = ('record_id', 'source_sha256', 'javascript', 'policy_paragraphs',
          'policy_paragraphs_covered', 'selected_ul_paragraphs', 'display',
          'rect_count', 'positive_area', 'display_none_ancestor', 'text_length',
          'script_errors', 'blocked_requests')
PAIRS = (('Lilly_20190819004537', 'Boehringer_Ingelheim_20190819004700'),
         ('Bayer_20230201190237', 'Sanofi_20230201191324'),
         ('ONO_20240914114855', 'UCB_20241015150157'))
PROBE = """e => {
  const r = e.getBoundingClientRect();
  let hiddenAncestor = false;
  for (let p = e.parentElement; p; p = p.parentElement) {
    if (getComputedStyle(p).display === 'none') hiddenAncestor = true;
  }
  return {display: getComputedStyle(e).display,
    rect_count: e.getClientRects().length,
    positive_area: r.width > 0 && r.height > 0,
    display_none_ancestor: hiddenAncestor, text_length: e.textContent.length};
}"""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_rows(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def keyed(rows, expected):
    index = {(r['record_id'], r['javascript']): r for r in rows}
    require(len(rows) == len(index) == 30 and set(index) == expected,
            'Missing or duplicate capture/mode')
    return index


def verify(path):
    manifest = {r['record_id']: r for r in records()}
    expected = {(i, j) for i in manifest for j in ('False', 'True')}
    require(len(manifest) == 15, 'Unexpected capture count')
    rows = keyed(read_rows(path), expected)
    reference = keyed(read_rows(HERE / 'observations.csv'), expected)
    archived = keyed(read_rows(HERE / 'archived.csv'), expected)
    summary = {}
    for mode in ('False', 'True'):
        lane = [rows[i, mode] for i in manifest]
        for r in lane:
            i = r['record_id']; k = (i, mode); a = archived[k]
            require(set(r) == set(FIELDS), 'Unexpected fields')
            require(r['source_sha256'] == manifest[i]['expected_gzip_sha256'], i + ': digest')
            require(r['policy_paragraphs'] == r['policy_paragraphs_covered'] ==
                    manifest[i]['expected_paragraphs'], i + ': paragraph coverage')
            require(int(r['selected_ul_paragraphs']) >= int(r['policy_paragraphs']), i + ': selection')
            for field in ('positive_area', 'display_none_ancestor'):
                require(r[field] in ('True', 'False'), i + ': invalid boolean')
            require(all(int(r[f]) >= 0 for f in ('rect_count', 'text_length', 'script_errors', 'blocked_requests')),
                    i + ': invalid count')
            require(r['positive_area'] != 'True' or int(r['rect_count']) > 0, i + ': area without rectangle')
            require(not (r['display'] == 'none' or r['display_none_ancestor'] == 'True') or
                    int(r['rect_count']) == 0, i + ': hidden element with rectangle')
            require(r['display'] == a['display'] and
                    str(int(r['rect_count']) > 0) == a['rect_present'] and
                    r['text_length'] == a['text_length'], i + ': November replay differs')
            require(r == reference[k], i + ': December observation differs')
        counts = {
            'display_none': sum(r['display'] == 'none' for r in lane),
            'display_block': sum(r['display'] == 'block' for r in lane),
            'layout_rect': sum(int(r['rect_count']) > 0 for r in lane),
            'positive_area': sum(r['positive_area'] == 'True' for r in lane),
            'block_hidden_ancestor': sum(r['display'] == 'block' and
                r['rect_count'] == '0' and r['display_none_ancestor'] == 'True' for r in lane),
            'script_error_records': sum(int(r['script_errors']) > 0 for r in lane),
        }
        require(list(counts.values()) == [11, 4, 1, 1, 3, 15 if mode == 'True' else 0],
                'Unexpected aggregate')
        for pair in PAIRS:
            require(all(rows[i, mode]['display'] == 'none' and
                        rows[i, mode]['rect_count'] == '0' for i in pair), 'Pair differs')
        summary[mode] = counts
    print(json.dumps({'captures': 15, 'conditions': 30, 'archived_field_checks': 90,
                      'modes': summary}, indent=2))


def replay(args):
    from bs4 import BeautifulSoup
    from playwright.sync_api import sync_playwright
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=args.chromium, headless=True,
                    chromium_sandbox=not args.isolated_no_sandbox,
                    args=['--disable-background-networking'])
        env = {'browser': browser.version, 'python': platform.python_version(),
               'playwright': version('playwright'), 'beautifulsoup4': version('beautifulsoup4')}
        try:
            for row in records():
                rid = row['record_id']
                buf, _ = obtain_capture(row, args.cache, fetch=args.fetch)
                validated = parse_warc(row, buf)
                header, remainder = gzip.decompress(buf).split(b'\r\n\r\n', 1)
                response = remainder[:int(header_map(header)['content-length'])]
                html = response.split(b'\r\n\r\n', 1)[1].decode('utf-8', errors='replace')
                soup = BeautifulSoup(html, 'html.parser')
                paragraphs = soup.find_all('p')
                ul = paragraphs[1].find_parent('ul')
                idx = soup.find_all('ul').index(ul)
                policy = paragraphs[1:] if validated['notice_present'] else paragraphs
                covered = sum(any(parent is ul for parent in q.parents) for q in policy)
                require(covered == len(policy) == int(row['expected_paragraphs']), rid + ': coverage')
                for js in (False, True):
                    ctx = browser.new_context(java_script_enabled=js, service_workers='block',
                          accept_downloads=False, viewport={'width': 1280, 'height': 720})
                    page = ctx.new_page(); errors = []; blocked = []
                    page.on('pageerror', lambda err: errors.append(str(err)))
                    def intercept(route):
                        blocked.append(route.request.resource_type)
                        route.abort()
                    page.route('**/*', intercept)
                    try:
                        page.set_content(html, wait_until='load', timeout=15000)
                        loc = page.locator('ul').nth(idx)
                        require(loc.count() == 1 and loc.locator('p').count() == len(ul.find_all('p')),
                                rid + ': DOM selection')
                        results.append({'record_id': rid, 'source_sha256': sha256(buf),
                            'javascript': js, 'policy_paragraphs': len(policy),
                            'policy_paragraphs_covered': covered, 'selected_ul_paragraphs': len(ul.find_all('p')),
                            **loc.evaluate(PROBE), 'script_errors': len(errors), 'blocked_requests': len(blocked)})
                    finally:
                        ctx.close()
        finally:
            browser.close()
    (args.output / 'environment.json').write_text(json.dumps(env, indent=2) + '\n')
    with (args.output / 'observations.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
        writer.writeheader(); writer.writerows(results)
    verify(args.output / 'observations.csv')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify', type=Path)
    ap.add_argument('--cache', type=Path)
    ap.add_argument('--output', type=Path)
    ap.add_argument('--chromium', default='/usr/bin/chromium')
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--isolated-no-sandbox', action='store_true',
                    help='Use only inside a disposable, network-isolated environment.')
    args = ap.parse_args()
    if args.cache or args.output:
        require(args.cache and args.output and not args.verify, 'Specify cache and output together')
        replay(args)
    else:
        verify(args.verify or HERE / 'observations.csv')
