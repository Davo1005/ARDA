"""Check exact lobby framing, released visit buffers and guarded handoffs."""
from argparse import ArgumentParser
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from echofoil_draw import IMAGES,write
from echofoil_draw_lobby import probe
from foldsignal_draw import ROOT,SCRATCH,SIDES,page_for,sync_playwright

TRACE="""async()=>{
 const {ArenaView}=await import('/arena.js');
 const proto=ArenaView.prototype,render=proto.render,release=proto.releaseTray;
 window.events=[];window.weak={};window.transfers=[];
 proto.render=function(...args){
    const thumb=this.canvas.classList.contains('stage-viewport');
    if(this.canvas.id==='inspect-view')window.inspector=this;
    if(thumb){
        args[3]=2500;
        const s=this.software;
        events.push({key:this.world,open:document.getElementById('inspect-panel').open,
          prepared:!!s,cold:!!s&&!s.cameraKey&&!s.depth&&!s.pixels,
          camera:[args[0].x,args[0].y,args[0].z,args[2]]});
    }
    return render.apply(this,args);
 };
 proto.releaseTray=function(){
    if(this.canvas.id!=='inspect-view'||!this.inspectTray)return release.call(this);
    const visit=this.software,target=lobbyView.software;
    if(visit){
        const geometry=this.tray(this.scene);
        for (const [k,v] of Object.entries({mesh:visit.mesh,data:visit.geometry.buffer,renderer:visit,
          viewPixels:visit.pixels.buffer,depth:visit.depth.buffer,surface:visit.surface,
          cache:this.trayMeshes,tray:this.tray,geometry,normals:geometry.normalData.buffer})){
          weak[k]=new WeakRef(v);
        }
    }
    const handed=!!target&&!!visit&&target.mesh===visit.mesh;
    transfers.push({handed,sharedBuffer:!!target&&!!visit&&visit.geometry===target.geometry,
       fresh:handed&&target!==visit&&target.surface!==visit.surface&&!target.cameraKey&&!target.pixels&&!target.depth});
    return release.call(this);
 };
 window.live=()=>Object.keys(weak).filter(k=>weak[k].deref()).sort();
}"""
TICK='async()=>{for(let i=0;i<3;i++)await new Promise(done=>requestAnimationFrame(done));}'
READY="window.inspector && !document.getElementById('inspect-magnify').disabled"


def snapshot(page,folder,name):
    b64=page.evaluate("lobbyView.canvas.toDataURL('image/png').split(',')[1]")
    png=b64decode(b64)
    (folder/(name+'.png')).write_bytes(png)
    with Image.open(BytesIO(png))as image:
        rgb=image.convert('RGBA')
        assert len(rgb.resize((32,24)).getcolors(768))>40
        return dict(size=list(rgb.size),sha=sha256(rgb.tobytes()).hexdigest())


def collect(browser,url,folder,mode,side,case):
    page,errors=page_for(browser,url,True,init='('+IMAGES+')()')
    session=page.context.new_cdp_session(page)
    page.evaluate(TRACE)
    page.locator('#inspect-lobby').click()
    page.wait_for_function(READY)
    page.evaluate("materialReady(inspector.scene,'seoul')")
    page.evaluate('releasePreview()')
    page.evaluate(TICK)
    if case=='revision':
        page.evaluate("inspector.layout.mapRevision+='-mismatch'")
    if case=='tier':
        page.evaluate("inspector.environmentDetail=.5")
    if case=='lighting':
        page.evaluate("inspector.trayLighting.scene={}")
    if case=='resize':
        page.set_viewport_size(dict(width=804,height=625))
        page.locator('#inspect-frontline').click()
        page.locator('#inspect-magnify').click()
    if case=='failure':
        page.evaluate("()=>{inspector.trayMeshes.get=()=>{throw Error('Simulated handoff failure')}}")
    if case in ('joined','grown'):
        for _ in range(5):
            page.locator('#inspect-story').click()
        page.wait_for_function("inspector.scene!==lobbyView.scene")
        if case=='grown':
            page.locator('#inspect-story').click()
            page.wait_for_function("inspector.scene===lobbyView.scene && !!inspector.software")
    if case=='reopen':
        page.evaluate("document.getElementById('inspect-close').click();document.getElementById('inspect-lobby').click()")
        page.wait_for_function(READY)
        page.evaluate(TICK)
    assert page.evaluate('!events.length')
    page.locator('#inspect-close').click()
    page.wait_for_function('events.length>0')
    page.evaluate(TICK)
    row=page.evaluate("""()=>({events,transfers,focus:document.activeElement.id,
        released:!inspector.tray&&!inspector.trayMeshes&&!inspector.software&&!inspector.ready,
        mode:lobbyView.depot?'webgl':'canvas'})""")
    assert row['released'] and row['focus']=='inspect-lobby' and mode==row['mode']
    assert not any(r['open']for r in row['events'])
    want=side=='after' and mode=='canvas' and case in ('simple','resize','reopen','grown')
    assert row['events'][0]['prepared']==want,(case,row)
    for i,transfer in enumerate(row['transfers']):
        assert all(v==(want and i==0)for v in transfer.values()),(case,row)
    if want:
        assert row['events'][0]['cold']
    row['pixels']=snapshot(page,folder,mode+'-'+case)
    if mode=='canvas' and case=='simple':
        session.send('HeapProfiler.collectGarbage')
        row['live']=page.evaluate('live()')
        page.evaluate("document.querySelector('#world').value='tokyo';document.querySelector('#world').dispatchEvent(new Event('change'))")
        page.wait_for_function("events.at(-1).key==='tokyo'")
        page.evaluate(TICK)
        session.send('HeapProfiler.collectGarbage')
        row['switched']=page.evaluate('live()')
    assert not errors,errors
    page.close()
    print(side,mode,case,row['pixels']['sha'][:10],row.get('live'),row.get('switched'),flush=True)
    return row


CASES={'canvas':['simple','resize','reopen','tier','revision','lighting','failure','joined','grown'],
       'webgl':['simple','resize','reopen','joined']}


def capture(args):
    folder=args.folder/args.side
    folder.mkdir(exist_ok=True,parents=True)
    for mode,cases in CASES.items():
        flags=['--mute-audio']+(['--disable-webgl'] if mode=='canvas'else [])
        with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=flags)as browser:
            for case in cases:
                path=folder/f'{mode}-{case}.json'
                if args.resume and path.exists():
                    continue
                result=collect(browser,args.url,folder,mode,args.side,case)
                write(path,result)
            if args.side=='after':
                write(folder/f'{mode}-lobby.json',probe(browser,args.url,mode))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('side',choices=SIDES)
    p.add_argument('--url',required=True)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    capture(args)
