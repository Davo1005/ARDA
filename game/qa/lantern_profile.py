"""Time paired 360 × 204 Cinder movement on the stock WebGL renderer."""
import argparse
import hashlib
from pathlib import Path
from statistics import median

from playwright.sync_api import sync_playwright

from lampline_check import OPEN, load
from lantern_readability import LIBRARY, OFFSETS, STANCES
from rainfold_visibility import write
from wellmark_timings import stats

BENCH = """({frames,tier,rounds})=>{
 const r=view.depot,gl=r.gl,canvas=document.createElement('canvas');
 canvas.width=360;canvas.height=204;
 const ctx=canvas.getContext('2d',{willReadFrequently:true}),pixel=new Uint8Array(4);
 const sync=()=>{
   gl.finish();gl.readPixels(180,102,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
   ctx.getImageData(180,102,1,1);
 };
 const draw=({camera,timeMs,actors})=>{
   r.lastView=null;r.stillReady=false;ctx.clearRect(0,0,360,204);
   const t=performance.now();
   if(!r.draw(ctx,camera,actors,camera.yaw,timeMs,255,boardingEyeHeight(camera),[],view.floorAt.heightAt))
     throw Error('WebGL unavailable');
   const submit=performance.now();
   sync();
   return [+(submit-t).toFixed(3),+(performance.now()-t).toFixed(3)];
 };
 r.environmentDetail=tier;
 const rows=[];
 for(let i=0;i<rounds;i++)for(const [index,[stance,qs]] of Object.entries(frames).entries()){
   const lead=(i+index)%2;
   for(const mode of [lead,1-lead]){
     r.smoothSmallScreens=!!mode;
     for(const q of qs.slice(0,4))draw(q);
     const times=qs.map(draw);
     const t=performance.now();sync();
     const idle=+(performance.now()-t).toFixed(3);
     if(gl.getError()||r.surface.width!==360||r.surface.height!==(mode?408:204))
       throw Error('Invalid render target');
     rows.push({stance,cycle:i,lead,mode,idle,times});
   }
 }
 return rows;
}"""


def run(args):
    data = load(args.native)
    frames = {}
    for stance in STANCES:
        batch=[]
        for mm in OFFSETS:
            pose=data['poses'][f'a7>c5/{stance}/14/{mm}']
            assert len(pose['actors'])==15 and pose['presented']['id']=='c5'
            actors=[pose['presented'] if a['id']=='c5' else a for a in pose['actors']]
            batch.append(dict(camera=pose['camera'], actors=actors, timeMs=pose['timeMs']))
        frames[stance]=batch
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        p=browser.new_page(viewport=dict(width=360,height=204))
        p.goto(args.url.rstrip('/')+'/health')
        revision=p.evaluate(OPEN.replace('gyumri', LIBRARY))
        assert revision==data['revision']
        captures={}
        for tier,name in ((1,'High'),(.5,'Balanced'),(0,'Low')):
            rows=p.evaluate(BENCH, dict(frames=frames,tier=tier,rounds=args.rounds))
            summary={}
            for mode, key in enumerate(('off','on')):
                batches=[r for r in rows if r['mode']==mode]
                times=[t for r in batches for t in r['times']]
                assert len(times)==23*4*args.rounds and min(t[1] for t in times)>0
                summary[key] = dict(submit=stats(t[0] for t in times),
                                    finish=stats(t[1] for t in times),
                                    idle=stats(r['idle'] for r in batches))
            deltas=[]
            for i in range(0,len(rows),2):
                off,on=sorted(rows[i:i+2],key=lambda r:r['mode'])
                assert off['stance']==on['stance']
                deltas.append(median(t[1] for t in on['times'])-median(t[1] for t in off['times']))
            summary['medianPairedDeltaMs']=round(median(deltas),3)
            print(name,summary,flush=True)
            captures[name]=dict(summary=summary,rows=rows)
        write(args.output/'timings.json',dict(
            revision=revision,chrome=browser.version,
            nativeSHA256=hashlib.sha256(args.native.read_bytes()).hexdigest(),
            method=('High, Balanced, Low at 360x204. Unmodified published WebGL. Four stance pairs at aim 14, '
                    '23 ordered frames with all peers and delayed C5. Four warmups before each batch. '
                    'Alternate first mode by stance and cycle. Each sample records CPU submission and '
                    'wall time through WebGL finish, one pixel readback and one resolved canvas pixel. '
                    'Idle repeats just the readback. No handset timings or GPU queries.'),
            tiers=captures))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('native',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--rounds',type=int,choices=range(1,9),default=2)
    run(parser.parse_args())
