"""Starboard diagnostic. Identify the blocked fragments by replaying isolated mesh faces."""
import argparse
from pathlib import Path

from starboard_sight import (HERE,WORLD,MODES,OPEN,SOFT,prepare,distinct,read,store,
                              cases,sync_playwright)

FILTER={
    'hat':"part.id==='head' && ['lid','lining','trim'].includes(f.material)",
    'head':"part.id==='head'",
    'rest':"part.id!=='head'",
    'brim':"part.id==='head' && f.material==='lining'",
    'bare':"!f.material.startsWith('equipment-')"
}


def probe(route,kind):
    response=route.fetch()
    source=response.text()
    marker='return { ...model, materials, parts };'
    assert source.count(marker)==1
    edited="""return { ...model, materials, parts:parts.map(part=>({...part,mesh:{
       ...part.mesh,faces:part.mesh.faces.filter(f=>("""+FILTER[kind]+"""))}})) };"""
    route.fulfill(response=response,body=source.replace(marker,edited))


def capture(url):
    test,_=cases()
    poses={k:test[k] for k in (f'north-{n}-0-CS' for n in range(34,42))}
    full=read(HERE/'after/data.json.gz')
    result={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        assert browser.version==full['chrome']
        for part in FILTER:
            p=browser.new_page(viewport=dict(width=360,height=204))
            p.route('**/loadout-model.js*',lambda r:probe(r,part))
            p.goto(url+'/health')
            assert p.evaluate(OPEN.replace('gyumri',WORLD))==full['revision']
            out=result[part]={}
            for mode in MODES:
                canvas=mode=='canvas'
                prepare(p,'360-off' if canvas else mode)
                if canvas:
                    p.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",SOFT)
                else:
                    p.evaluate('''()=>{const original=readBody;window.readBody=async q=>{
                        const record=await original(q);
                        const pixels=stepSample(q).v.map(code=>Math.floor(code/256));
                        const x=pixels.map(i=>i%360),y=pixels.map(i=>Math.floor(i/360));
                        if(x.length)record.ltrb=[Math.min(...x),Math.min(...y),Math.max(...x),Math.max(...y)];
                        return record;
                    }}''')
                out[mode]=distinct(p,poses)
                ref=full['modes'][mode]['still']
                print(part,mode,[(v['body'],v['bodyHash']==ref[k]['bodyHash']) for k,v in out[mode].items()],flush=True)
            p.close()
            store(HERE/'parts.json.gz',result)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--url',default='http://127.0.0.1:7240')
    args=cli.parse_args()
    capture(args.url)
