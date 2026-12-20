"""Measure the rack and tool case with the same interleaved camera sweep."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from spokeguard_views import cameras
from quillbend_cost import measure
from wellmark_timings import paired


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    poses = {r['tag']: (r['x'],r['z'],r['yaw']) for r in cameras().values()}
    rack = {k: poses[k] for k in ('entry', 'rear', 'straight')}
    bench = {k: poses[k] for k in ('bench', 'side', 'caddy')}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        report = measure(browser, [args.before, args.after], {**rack, **bench}, world='montreal')
    for label, group in [('rack',rack), ('bench',bench)]:
        report[label] = paired([row for row in report['samples'] if row['view'] in group])
    write(args.output,report)
    print(report['summary'])
