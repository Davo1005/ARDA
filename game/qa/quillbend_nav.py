"""Measure Ink Junction navigation using station_walk_check.check without any steering hooks."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen
import station_walk_check
from playwright.sync_api import sync_playwright

WORLD='melbourne'


def baseline_input(origin,dest):
    dest.mkdir(parents=True,exist_ok=True)
    source=urlopen(origin+'/melbourne-book-walk.js').read()
    info=dict(scriptSha256=hashlib.sha256(source).hexdigest(),browsers={})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader']) as browser:
        info['chrome']=browser.version
        for phone,name in [(False,'keyboard'),(True,'touch')]:
            location=dest/name
            try:
                station_walk_check.check(browser,origin,location,WORLD,phone)
            except AssertionError as exc:
                # On Imprint only, save a direct failure to pass the kitchen.
                detail=exc.args[0] if exc.args else None
                if not isinstance(detail,tuple) or detail[0]!='Guide did not reach':
                    raise
                _,expected,feet,guide=detail
                if 'Book Exchange' not in guide['stop'] or abs(feet[2]-18.95)>.07:
                    raise
                state=dict(passed=False,expected=expected,feet=feet,guide=guide)
                for context in browser.contexts:
                    context.close()
            else:
                state=dict(passed=True,result=json.loads((location/'walk.json').read_bytes()))
            info['browsers'][name]=state
            (dest/'input.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
            print('before',name,state['passed'],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('origin')
    parser.add_argument('dest',type=Path)
    args=parser.parse_args()
    baseline_input(args.origin,args.dest)
