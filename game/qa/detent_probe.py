"""Attribute Salt Archive spikes to first-use work. Never ship or time this hook as gameplay."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from playwright.sync_api import sync_playwright
from frontline_replay_check import PROBE, take, encode

TAPE=Path(__file__).resolve().parents[1]/'verification/arda-worlds/wellmark/salt-archive.json.gz'
TARGETS=[58,78,83]
WINDOWS=[t+d for t in TARGETS for d in (-1,0,1)]


def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new)


def instrument(source):
    text=once(source,'if (!rigs.has(key)) {','''if (!rigs.has(key)) {
    const detentStart=performance.now();''')
    text=once(text,'const rig=compileRig({...model,materials});','''const detentEquipped=performance.now();
    const rig=compileRig({...model,materials});
    const detentCompiled=performance.now();''')
    text=once(text,'rigs.set(key,rig);','''rigs.set(key,rig);
    globalThis.detent?.builds.push({key,equip:detentEquipped-detentStart,
      compile:detentCompiled-detentEquipped,prepare:performance.now()-detentCompiled});''')
    return text+'\nexport {rigFor as detentWarm};\n'


def diagnostic(browser,url,tape,warm):
    page=browser.new_page(viewport=dict(width=1040,height=760))
    hashes=[]
    def inject(route):
        response=route.fetch()
        hashes.append(hashlib.sha256(response.body()).hexdigest())
        route.fulfill(response=response,body=instrument(response.text()))
    page.route('**/world-renderer.js*',inject)
    page.goto(url+'/health')
    script=once(PROBE,'  const finishes = new Map()',"""  if (tier===1 && WARM) {
    const {detentWarm}=await import('/world-renderer.js');
    for (const f of tape.frames) {
      for (const rival of tape.refs[f.args[1]]) {
        if (rival.id!==tape.refs[f.args[0]].id)detentWarm(rival);
      }
    }
  }
  const finishes = new Map()""".replace('WARM','true' if warm else 'false'))
    script=once(script,'  if (profile) {\n    if(verifyUploads)',"""  const submitBuffer=gl.bufferData.bind(gl);
  gl.bufferData=(target,data,usage,...args)=>{
    const t=performance.now();
    submitBuffer(target,data,usage,...args);
    if(frame && pass==='actors')frame.uploads.push({bytes:data.byteLength,ms:performance.now()-t});
  };
  if (profile) {
    if(verifyUploads)""")
    script=once(script,'    if(splitWall)frame.handMs','''    globalThis.detent=frame;
    frame.builds=[];frame.uploads=[];
    if(splitWall)frame.handMs''')
    script=once(script,'    view.render(...args);\n    const returned=', '''    view.render(...args);
    const detentSubmitted=performance.now();
    const returned=''')
    script=once(script,'    rows.push(frame);','''    frame.finish=performance.now()-detentSubmitted;
    rows.push(frame);''')
    try:
        result=page.evaluate(script,dict(tape=tape,world='salt-archive',tier=1,profile=True,sampleIndices=[]))
    finally:
        page.close()
    assert len(hashes)==1
    rows=result['rows']
    assert len(rows)==106
    assert [i for i,r in enumerate(rows) if r['uploads'] and i>=12]==TARGETS
    assert [i for i,r in enumerate(rows) if r['builds'] and i>=12]==([] if warm else TARGETS)
    return dict(warm=warm,renderer=hashes[0],actors=hashlib.sha256(encode([r['ids'] for r in rows])).hexdigest(),
                windows={i:rows[i] for i in WINDOWS})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('out',type=Path)
    parser.add_argument('--rounds',type=int,default=4)
    args=parser.parse_args()
    args.out.parent.mkdir(parents=True,exist_ok=True)
    tape,meta=take(None,None,TAPE,'salt-archive')
    trials=[]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome') as browser:
        for n in range(args.rounds):
            for warm in ([False,True] if n%2==0 else [True,False]):
                r=diagnostic(browser,args.url,tape,warm)
                trials.append(r)
                print(n,warm,[(i,round(r['windows'][i]['actors']['cpuMs'],2),r['windows'][i]['builds']) for i in TARGETS],flush=True)
        data=dict(tape=meta['sha256'],browser=browser.version,trials=trials)
    assert len({r['actors'] for r in trials})==len({r['renderer'] for r in trials})==1
    args.out.write_bytes(gzip.compress(encode(data),mtime=0))
