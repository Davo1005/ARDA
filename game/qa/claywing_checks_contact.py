"""Re-render changed masks. Compare individual alpha values and software depth samples."""
import base64
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright
from claywing_checks_local import ACTOR, SOFTWARE, SETUP, OPEN, load, write

GPU = ACTOR.replace('let count=0;', """
    if(!clearDepth){
        let packed='';
        for(let i=0;i<alpha.length;i+=8192)packed+=String.fromCharCode(...alpha.subarray(i,i+8192));
        sample.bytes=btoa(packed);
    }
    let count=0;
""")
CPU = SOFTWARE.replace('result.push({visible,', """
    let packed='';
    for(let i=0;i<raw.length;i+=8192)packed+=String.fromCharCode(...raw.subarray(i,i+8192));
    result.push({bytes:btoa(packed),width:sw.w,focus:sw.focus,visible,
""")


def collect(browser,url,rows,keys):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    assert page.evaluate(SETUP.replace('montreal','yerevan'),[])['revision']==rows['revision']
    page.evaluate(CPU.replace('montreal','yerevan'))
    result={}
    for k in keys:
        row=rows['results'][k]
        config=row['config']
        gpu=page.evaluate(GPU,config)['samples']
        cpu=page.evaluate('cfg=>frostActor(cfg)',config)
        for name,probes in [('webgl',gpu),('canvas',cpu)]:
            for i,(sample,reference) in enumerate(zip(probes,row[name],strict=True)):
                assert all(sample[key]==v for key,v in reference.items())
                result[f'{k}/{name}/{i}']=sample
    page.close()
    return result


def compare(a,b):
    changed={}
    for key,prior in a.items():
        current=b[key]
        p,q=[base64.b64decode(x['bytes']) for x in (prior,current)]
        if p==q:continue
        f=prior.get('focus')
        def height(i):
            if f and i>=f['first']:return f['top']+(i-f['first'])//f['stride']
            return i//prior.get('width',480)
        used=[height(i) for i,x in enumerate(p) if x]
        top,bottom=min(used),max(used)
        diff=[height(i) for i,(x,y) in enumerate(zip(p,q,strict=True)) if x!=y]
        changed[key]=dict(before=prior['visible'],after=current['visible'],different=len(diff),
                          top=top,bottom=bottom,changed=[min(diff),max(diff)],rowsFromFoot=bottom-min(diff)+1,
                          fraction=(bottom-min(diff)+1)/(bottom-top+1))
    return changed


if __name__=='__main__':
    root=Path(argv[1])
    a,b=[load(root/f'{key}-local.json') for key in ('before','after')]
    keys=[k for k,v in a['results'].items() if v!=b['results'][k]]
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        results=compare(collect(browser,argv[2],a,keys),collect(browser,argv[3],b,keys))
    write(root/'contact-rows.json',results)
    for mode in ('webgl','canvas'):
        group=[r for k,r in results.items() if '/'+mode+'/' in k]
        if group: print(mode,len(group),max(g['rowsFromFoot'] for g in group),max(g['fraction'] for g in group))
