"""Use the original Book walk test. At the kitchen corner finish the side step before turning south."""
from pathlib import Path
import sys
import inspect

from playwright.sync_api import sync_playwright
import station_walk_check


def check(url, output):
    line = '            if phone:\n                follow_touch(heading)'
    source = inspect.getsource(station_walk_check.check)
    assert source.count(line) == 1
    extra = """            if 'right into the lane' in heading['clue']:
                x, _, z = feet()
                if x < -13.84 and 18.8 <= z <= 20.6:
                    yaw = math.atan2(0.01, 0.0)
                    turn = math.degrees(yaw - page.evaluate('walkYaw'))
                    heading.update(angle=(turn+180)%360-180, metres=1)
"""
    namespace = vars(station_walk_check).copy()
    exec(compile(source.replace(line, extra + line),'Book walk with extra side step','exec'), namespace)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for phone in (False, True):
            namespace['check'](browser, url, output/'portrait' if phone else output, world='melbourne', phone=phone)
            print('PASS book walk with extra side step', 'touch' if phone else 'keyboard')


if __name__=='__main__':
    check(sys.argv[1],Path(sys.argv[2]))
