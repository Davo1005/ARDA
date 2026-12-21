"""Survey the touch controls at the stops adjoining the new crossing layouts."""
from argparse import ArgumentParser
from pathlib import Path

from playwright.sync_api import sync_playwright
from chartfold_clue import Tour, SECTORS, write


def try_landscape_rules(page):
    """Try the existing compact landscape rules on other route stops in this tab."""
    page.evaluate("""()=>{
        const sheet=[...document.styleSheets].find(s=>s.href?.includes('/yard.css'));
        const rules=[...sheet.cssRules].filter(r=>r.conditionText?.includes('landscape') &&
            r.cssText.includes('#inspect-reverse:not([hidden])'));
        if(rules.length!==3)throw Error('Expected three crossing rules, found '+rules.length);
        const trial=document.createElement('style');
        trial.textContent=rules.map(r=>r.cssText.replaceAll('#inspect-reverse:not([hidden])',
            '#inspect-district:not([hidden])')).join(' ');
        document.head.append(trial);
    }""")


def measure(t,stop,example):
    rows=[]
    for w,h in [(320,568),(568,320)]:
        t.page.set_viewport_size(dict(width=w,height=h))
        shot=stop+'-'+str(w) if example else None
        data=t.snap(shot)
        rows.append({k:data[k] for k in ('frame','overflow','missed','hint','visible','clipped','photo') if k in data})
    t.page.set_viewport_size(dict(width=320,height=568))
    return rows


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',required=True)
    parser.add_argument('--folder',type=Path,default=Path('.local-check/bridgeview-neighbours'))
    parser.add_argument('--trial',action='store_true',help='Apply a landscape-only extension in a private tab')
    args=parser.parse_args()
    if args.trial:
        args.folder=args.folder/'trial'
    args.folder.mkdir(exist_ok=True,parents=True)
    results={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as b:
        for key,sector in SECTORS.items():
            t=Tour(b,args.url,key,args.folder,'webgl',True)
            if args.trial:
                try_landscape_rules(t.page)
            t.tap('inspect-frontline')
            near=measure(t,'approach',key=='harbor')
            t.tap('inspect-frontline')
            crossing=measure(t,'crossing',False)
            t.tap('inspect-cover')
            cover=measure(t,'cover',key=='harbor')
            t.tap('inspect-district')
            t.tap('inspect-frontline')
            far=measure(t,'outpost',key=='harbor')
            t.finish()
            results[sector['name']]=dict(approach=near,crossing=crossing,cover=cover,outpost=far)
    for key in ('approach','crossing','cover','outpost'):
        for n in (0,1):
            rows=[r[key][n] for r in results.values()]
            print(key,n,len(rows),sum(any(r['overflow']) for r in rows),'overflows',
                  sum(not r['hint'] for r in rows),'hidden hints',sum(bool(r['missed']) for r in rows),'missed')
    write(args.folder/'survey.json',results)
