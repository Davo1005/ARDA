"""Measure the painted turns and both tram panels with the same interleaved camera sweep."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write
from punchmark_views import POSES
from quillbend_cost import measure
from quillbend_views import POSES as TURNS
from wellmark_timings import paired


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    panels = {k: POSES[k] for k in ('west-step', 'east-step', 'stop', 'west-north')}
    turns = {k: TURNS[k] for k in ('approach', 'return')}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        report = measure(browser, [args.before, args.after], {**panels, **turns})
    for label, group in [('panels',panels), ('pavement',turns)]:
        report[label] = paired([row for row in report['samples'] if row['view'] in group])
    write(args.output,report)
    print(report['summary'])
