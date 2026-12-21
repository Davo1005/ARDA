"""Check crossing buttons and journal controls across the landscape CSS boundaries."""
from argparse import ArgumentParser
from pathlib import Path

from bridgeview_touch import Journal, SCRATCH, SIZES, probe, rotate, slug, sync_playwright, write
from chartfold_pin import name

CASES=('opal-viaduct','montreal','harbor','depot','cloudbell-conservatory','saffron-tideworks')
SAMPLES=((512,320),(667,375),(699,320),(700,320),(699,360),(700,360),
         (699,390),(700,390),(740,360),(812,375))


def survey(browser,url,key,folder):
    t=Journal(browser,url,key,folder)
    base=slug(t.name)
    t.tap('inspect-frontline')
    t.tap('inspect-frontline')
    issues=[]
    for reverse in (False,True):
        if reverse:
            t.tap('inspect-reverse')
        for journal in (False,True):
            if journal:
                t.tap('journal-toggle')
            for size in SAMPLES:
                rotate(t,size)
                row=probe(t,'open' if journal else 'closed')
                assert row['reverse'] and bool(row['filter'])==journal
                if any(row['overflow']) or row['tapMiss'] or row['small'] or row['clipped'] or not row['hint']:
                    issues.append([size,journal,row['overflow'],row['tapMiss'],row['small'],row['clipped']])
                    if len(issues)<=2:
                        t.photo(f'{base}-{size[0]}-{size[1]}-{journal}-{reverse}.jpg')
            rotate(t,SIZES[0])
            t.settle()
        t.tap('journal-toggle')
    data=t.finish()
    write(folder/(base+'.json'),data)
    print(base,len(issues),issues[:3],flush=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:7306')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    folder=args.folder/'after/edges'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in CASES:
            if args.resume and (folder/(slug(name(key))+'.json')).exists():
                continue
            survey(browser,args.url,key,folder)
