"""Compare candidate market trims on the same 112 historical open views."""
import argparse,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from tideguard_sight import cases,read,distinct,prepare,MODES,SOFT,WORLD,OPEN,HERE

ORIGINAL='base=quay ? .72 : .74, height=quay ? .62 : .75;'
OPTIONS=[(740,750),(740,700),(740,695),(790,650),(795,640),(820,620),(840,600)]
def trim(src,base,height):
    assert src.count(ORIGINAL)==1
    num=lambda n:str(n/1000)[1:]
    value='.62' if height==620 else 'quay ? .62 : '+num(height)
    return src.replace(ORIGINAL,'base=quay ? .72 : '+num(base)+', height='+value+';')

def main(url,out):
    tests,keys=cases()
    rows={k:v for k,v in tests.items() if keys[k]['open']}
    historical=read(HERE/'before/data.json.gz')['modes']
    previous=read(HERE/'after/data.json.gz')['modes']
    data={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        src=browser.new_page().request.get(url+'/assets/worlds/cape-town/repair-loft.js').text()
        for base,height in OPTIONS:
            code=trim(src,base,height)
            p=browser.new_page(viewport=dict(width=360,height=204))
            p.route('**/repair-loft.js*',lambda route:route.fulfill(body=code,content_type='text/javascript'))
            p.goto(url+'/health')
            p.evaluate(OPEN.replace('gyumri',WORLD))
            trial=data[f'{base}-{height}']={'height':height}
            for mode in MODES:
                canvas=mode=='canvas'
                prepare(p,'360-off' if canvas else mode)
                if canvas:p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFT)
                result=distinct(p,rows)
                baseline=previous[mode]['still']
                legacy=historical[mode]['still']
                subset=[k for k in rows if baseline[k]['body']<legacy[k]['body']]
                delta=[result[k]['body']-baseline[k]['body'] for k in rows]
                assert min(result[k]['body'] for k in rows)>0
                if height==750:assert min(delta)==max(delta)==0
                trial[mode]=dict(gain=sum(delta),better=sum(x>0 for x in delta),worse=sum(x<0 for x in delta),
                                 originalLoss=sum(legacy[k]['body']-baseline[k]['body'] for k in subset),
                                 main=result['north-11-1-SC']['body'],smaller=len(subset))
                print(base,height,mode,trial[mode],flush=True)
            p.close()
            out.write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('url',help='origin serving the Filigree control')
    cli.add_argument('out',type=Path)
    args=cli.parse_args()
    main(args.url.rstrip('/'),args.out)
