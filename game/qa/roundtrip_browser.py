"""Record the active Chrome tab in 8v8 Gun Game with 15 bots."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright
from frontline_load_check import local_build, register, record


def stats(values):
    return {'p50':round(median(values),2),'p95':round(sorted(values)[int(.95*len(values))],2)}


def trial(browser,package):
    errors=[]
    with local_build(package) as url:
        page=browser.new_page(viewport=dict(width=1040,height=760))
        page.on('pageerror',lambda err:errors.append(str(err)))
        register(page,url)
        page.add_init_script("""
            window.WebSocket=class extends WebSocket {
                constructor(...args){
                    super(...args);
                    this.addEventListener('open',()=>window.negotiated=this.extensions);
                }
            };
        """)
        take,distance=record(page,url,'tokyo')
        negotiated=page.evaluate("window.negotiated")
        page.close()
        assert not errors,errors
        return dict(server=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest(),
                    revision=take['revision'],canvas=take['size'],frames=len(take['cpu']),
                    sampled=len(take['frames']),distance=round(distance,2),
                    extension=negotiated,intervalMs=stats(take['intervals']),submissionMs=stats(take['cpu']))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for arg in ('before','after','out'):
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    results={'before':[],'after':[]}
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for label in ('before','after','after','before'):
            row=trial(browser,getattr(args,label))
            assert ('permessage-deflate' in row['extension'])==(label=='after')
            results[label].append(row)
            print(label,row,flush=True)
    args.out.write_bytes((json.dumps(results,indent=2)+'\n').encode())
