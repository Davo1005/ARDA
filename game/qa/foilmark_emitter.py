"""Foilmark live QA. Record cold rig preparation and replay actor pixels under the held overlay."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import statistics
from unittest.mock import patch

from playwright.sync_api import sync_playwright

import springseal_live as spring
from springseal_live import load

OUT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/foilmark/emitter'


def intercept(route):
    """Instrument ephemeral module responses only. No writes to the package."""
    response=route.fetch()
    source=response.text()
    def swap(old,new):
        nonlocal source
        assert source.count(old)==1,old
        source=source.replace(old,new)
    # Preserve the original order of body triangles and appended device triangles.
    if 'loadout-model.js' in response.url:
        swap('faces: base.faces.concat(faces)','faces: base.faces.concat(faces), propBase:item===prop?base.faces.length:null')
    else:
        swap('if (!rigs.has(key)) {','if (!rigs.has(key)) { const tRig=performance.now();')
        swap('const rig=compileRig({...model,materials});','const tCompile=performance.now(); const rig=compileRig({...model,materials});const tEnd=performance.now();')
        swap('rigs.set(key,rig);','rigs.set(key,rig); window.noteBuild?.(rival,key,tRig,tCompile,tEnd,performance.now());')
        swap('return {id:part.id,pivot:part.pivot,parent,vertices,faces,','return {id:part.id,pivot:part.pivot,parent,propBase:part.mesh.propBase,vertices,faces,')
        swap('gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);',"""if(window.maskActor===rival.id){
          const base=joint.propBase==null ? joint.count :
            joint.faces.slice(0,joint.propBase).reduce((n,face)=>n+3*(face.indices.length-2),0);
          const equipment=window.hideComponent==='item';
          gl.drawArrays(gl.TRIANGLES,joint.first+(equipment?0:base),equipment?base:joint.count-base);
        }else gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);""")
    route.fulfill(response=response,body=source)


HOOK=r"""
    const {LongEmitterFeedback}=await import('/long-emitter-feedback.js');
    const {HeldDeviceView}=await import('/loadout-view.js');
    const feedback=[],built=[],overlays=[],matrices=[];
    let calls=null,activeUpdate=null,activeShot=null;
    const ms=n=>+n.toFixed(3);
    const prototype=LongEmitterFeedback.prototype;
    const update=prototype.update,accept=prototype.acceptShot;
    prototype.update=function(...args){
        const t=performance.now(),prev=built.length;
        activeUpdate=feedback.length;
        try{return update.apply(this,args)}finally{
            feedback.push([ms(performance.now()-t),built.length-prev]);activeUpdate=null;
        }
    };
    const shots=[];
    prototype.acceptShot=function(p,...args){
        const t=performance.now(),prev=built.length;
        const tip=this.tipAt;
        let dt=null;
        this.tipAt=(...a)=>{const u=performance.now();const point=tip(...a);dt=ms(performance.now()-u);return point};
        activeShot=shots.length;
        try{return accept.call(this,p,...args)}finally{
            this.tipAt=tip;activeShot=null;
            shots.push([p.activeSlot,ms(performance.now()-t),dt,built.length-prev]);
        }
    };
    window.noteBuild=(p,key,t,c,e,end)=>{
        const stack=new Error().stack.split('\n').slice(2,11).map(s=>s.trim().replace(/http:\/\/127\.0\.0\.1:\d+\//g,''));
        built.push({next:take.frames.length,inFrame:!!frame,slot:p.activeSlot,key,
            total:ms(end-t),prepare:ms(c-t),compile:ms(e-c),finish:ms(end-e),update:activeUpdate,shot:activeShot,stack});
    };
    const held=HeldDeviceView.prototype.draw;
    HeldDeviceView.prototype.draw=function(ctx,...a){
        if(!frame||!calls)return held.call(this,ctx,...a);
        frame.held=a[0].activeSlot;
        const record=calls;
        const proxy=new Proxy(ctx,{
            get:(o,k)=>{const f=o[k];if(typeof f!=='function')return f;
                return (...args)=>{record.push([k,args]);return f.apply(o,args)}},
            set:(o,k,x)=>{record.push([k,null,x]);o[k]=x;return true}
        });
        return held.call(this,proxy,...a)
    };
"""

AUDIT=r"""
        function pixels(i,id,hide){
            renderer.lastView=null;renderer.stillReady=false;
            ctx.clearRect(0,0,width,height);
            window.maskActor=id;
            window.hideComponent=hide;
            ctx.save();ctx.setTransform(matrices[i]);draw(ctx,...saved[i]);ctx.restore();
            window.maskActor=null;
            const before=ctx.getImageData(0,0,width,height).data;
            for(const [k,args,val] of overlays[i]){if(args===null)ctx[k]=val;else ctx[k](...args)}
            return [before,ctx.getImageData(0,0,width,height).data];
        }
        function different(a,b){
            let n=0;
            for(let i=0;i<a.length;i+=4)
                if(Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))>=2)n++;
            return n;
        }
        const results=[];
        for(const change of changes){
            const {id,at}=change;
            const end=changes.find(x=>x.id===id&&x.at>at)?.at??saved.length;
            const row={...change,end,firstDraw:null,body:null,item:null};
            const target=Array.from(ids.keys())[id];
            for(let i=at;i<end;i++){
                if(!take.frames[i].drawn.includes(id)||!saved[i])continue;
                if(row.firstDraw===null)row.firstDraw=i;
                if(!overlays[i].length)continue;
                const full=pixels(i,null,null);
                for(const part of ['body','item']){
                    if(row[part])continue;
                    const off=pixels(i,target,part),n=different(full[1],off[1]);
                    const before=different(full[0],off[0]);
                    if(before&&row[part+'World']==null)row[part+'World']=i;
                    if(n){
                        if(different(full[1],pixels(i,null,null)[1]))throw Error('Unstable replay');
                        row[part]={i,n,before,delay:ms(take.frames[i].now-take.frames[at].now)}
                    }
                }
                if(row.body&&row.item)break;
            }
            results.push(row);
        }
        if(renderer.gl.getError()!==renderer.gl.NO_ERROR)throw Error('WebGL error');
        return {changes:results,builds:built,feedback,shots,frames:take.frames,held:overlays.filter(a=>a.length).length};
    };
}"""

def record():
    # Keep Springseal's exact frame boundaries and stock keyboard route.
    source=spring.RECORD
    source=source[:source.index('    window.noteBuild=')]+HOOK+source[source.index('    MechanicRenderer.prototype.draw='):]
    source=source[:source.index('        function pixels(i,skip)')]+AUDIT
    return source.replace('inputs=a;return draw(...a)','inputs=a;matrices[take.frames.length]=a[0].getTransform();return draw(...a)').replace(
        'frame={now:', 'calls=[];overlays.push(calls);frame={now:')


def write_room(dest,result):
    # All build information lives in the top-level array.
    for frame in result['frames']:
        assert not frame.pop('builds')
    raw=(json.dumps(result,separators=(',',':'))+'\n').encode()
    dest.write_bytes(gzip.compress(raw,mtime=0))


def run(browser,origin):
    page=browser.new_page(viewport=dict(width=1040,height=760))
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    try:
        load.register(page,origin)
        for module in ('world-renderer','loadout-model'):
            page.route('**/'+module+'.js*',intercept)
        with patch.object(load,'RECORD',record()):
            take=load.record_round(page,origin,'salt-archive')
        print('route',len(take['frames']),take.get('size'),errors[:2],flush=True)
        data=page.evaluate("auditCold()")
        assert not errors,errors
        print(len(data['changes']),len(data['builds']),len(data['shots']),data['held'],flush=True)
        return dict(data,revision=take['revision'],size=take['size'])
    finally:
        page.close()


def capture(package,n):
    OUT.mkdir(exist_ok=True,parents=True)
    with load.local_build(package) as origin,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio','--enable-unsafe-swiftshader']) as browser:
            for i in range(n):
                result=run(browser,origin)
                result.update(browser=browser.version,server=sha256((package/'PrismYard.Server.dll').read_bytes()).hexdigest())
                write_room(OUT/f'room-{i+1}.json.gz',result)


def stats(values):
    values=list(values)
    if not values:
        return {'n':0}
    return dict(n=len(values),min=min(values),median=round(statistics.median(values),3),
                max=max(values),sum=round(sum(values),3))


def summarize(files):
    rooms=[json.loads(gzip.decompress(p.read_bytes())) for p in files]
    assert len(rooms)>=2
    assert len({(r['server'],r['revision']) for r in rooms})==1
    builds=[]
    shots=[]
    updates=[]
    changes=[]
    counts=[]
    for room in rooms:
        frames=room['frames']
        assert room['size']==load.SIZE and len(frames)==room['held']>=45
        assert all('held' in f for f in frames)
        assert all(b['slot']==int(b['key'].split('/')[2]) and
                   0<=b['next']<=len(frames) for b in room['builds'])
        assert all(a['now']<=b['now'] for a,b in zip(frames,frames[1:]))
        assert frames[-1]['now']-frames[0]['now']>=8000
        cold=[b for b in room['builds'] if not b['inFrame']]
        for b in cold:
            assert b['shot'] is not None and b['update'] is not None
            slot,elapsed,tip,n=room['shots'][b['shot']]
            assert slot==b['slot'] and n==1 and elapsed>=tip>=b['total']
            assert room['feedback'][b['update']][1]>=1
            assert abs(b['prepare']+b['compile']+b['finish']-b['total'])<.01
            call=' '.join(b['stack'])
            assert all(s in call for s in ('applyState','LongEmitterFeedback.update',
                       'LongEmitterFeedback.acceptShot','longEmitterTip','rigFor'))
        assert sum(x[-1] for x in room['shots'])==len(cold)
        assert sum(x[-1] for x in room['feedback'])==len(cold)
        for c in room['changes']:
            assert 0<=c['at']<c['end']<=len(frames)
            submitted=next((j for j in range(c['at'],c['end']) if c['id'] in frames[j]['drawn']),None)
            assert c['firstDraw']==submitted
            for part in ('body','item'):
                if p:=c[part]:
                    assert c['at']<=c['firstDraw']<=c[part+'World']<=p['i']<c['end']
                    assert p['n']>0 and p['before']>0 and c['id'] in frames[p['i']]['drawn']
                    assert abs(frames[p['i']]['now']-frames[c['at']]['now']-p['delay'])<.01
        counts.append(dict(frames=len(frames),changes=len(room['changes']),
                           builds=len(room['builds']),between=len(cold),shots=len(room['shots'])))
        builds.extend(cold)
        shots.extend(room['shots'])
        updates.extend(room['feedback'])
        changes.extend(room['changes'])
    assert builds and changes
    return dict(rooms=counts,revision=rooms[0]['revision'],server=rooms[0]['server'],
                slots={str(slot):sum(x['slot']==slot for x in builds)
                       for slot in sorted({x['slot'] for x in builds})},
                buildMs={k:stats(b[k] for b in builds) for k in ('total','prepare','compile','finish')},
                callsMs={label:dict(update=stats(t for t,n in updates if bool(n)==cold),
                             accept=stats(a for _,a,t,n in shots if bool(n)==cold),
                             tip=stats(t for _,a,t,n in shots if bool(n)==cold and t is not None))
                        for label,cold in [('miss',True),('noMiss',False)]},
                exposures={part:dict(world=sum(part+'World' in c for c in changes),
                        withHeld=sum(bool(c[part]) for c in changes),
                        firstPixels=stats(c[part]['n'] for c in changes if c[part]),
                        firstDelayMs=stats(c[part]['delay'] for c in changes if c[part]))
                           for part in ('body','item')})

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['capture','verify'])
    parser.add_argument('--package',type=Path,default=Path('.local-check/foilmark-live'))
    args=parser.parse_args()
    dest=OUT/'summary.json'
    if args.mode=='capture':
        capture(args.package.resolve(),2)
    result=summarize([OUT/f'room-{i}.json.gz' for i in (1,2)])
    blob=json.dumps(result,indent=2)+'\n'
    if args.mode=='capture':
        dest.write_bytes(blob.encode())
    else:
        assert json.loads(dest.read_bytes())==result
    print(blob)


if __name__=='__main__':
    main()
