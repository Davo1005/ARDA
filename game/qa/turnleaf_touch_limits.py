"""Check final skiff widths and isolate one synthetic narrow cutout case."""
from argparse import ArgumentParser
from pathlib import Path
from turnleaf_touch import (BRANCHES,Journal,SCRATCH,WIDE,faults,measure,rotate,
                            schedule,set_insets,sync_playwright,write)


def limits(url,folder):
    folder.mkdir(exist_ok=True,parents=True)
    key='saffron-tideworks'
    jobs=schedule()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        t=Journal(browser,url,key,folder,size=WIDE)
        for i,(branch,idx,n,control) in enumerate(jobs[key]):
            t.tap('inspect-'+branch)
            for k in (idx,n):
                t.tap('inspect-'+list(t.page.evaluate(BRANCHES))[k])
            for changed in (False,True):
                if changed:
                    t.tap('inspect-magnify')
                for size in ((512,320),(559,320),(512,332),(560,320)):
                    rotate(t,size)
                    r=measure(t,f'skiff-{i}-{changed}', 'saffron.jpg' if not i and not changed and size==(512,320) else None)
                    assert r['clue']==control['clue']
                    t.rows[-1]['skiff']=t.page.locator('#inspect-panel').get_attribute('data-skiff')
                    if faults(r):
                        print(i,size,faults(r))
                rotate(t,WIDE)
            t.tap('inspect-frontline')
        write(folder/'saffron.json',t.finish())
        t=Journal(browser,url,'cloudbell-conservatory',folder,size=WIDE)
        session=t.page.context.new_cdp_session(t.page)
        for _ in range(3):
            t.tap('inspect-story')
        t.tap('journal-toggle')
        rotate(t,(480,320))
        insets=(0,47,21,47)
        set_insets(t,session,insets)
        row=measure(t,'cutout','stress.jpg',insets)
        print('Stress',faults(row),row['tapMiss'])
        set_insets(t,session)
        session.detach()
        rotate(t,WIDE)
        t.tap('journal-toggle')
        t.tap('inspect-frontline')
        write(folder/'stress.json',t.finish())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--url',default='http://127.0.0.1:7322')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    limits(args.url,args.folder/'limits')
