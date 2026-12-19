"""Capture native Switchyard eastern step traces from two final-sized WebGL surfaces."""
import argparse
import base64
import gzip
import hashlib
import json
import struct
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

MODES = {"360-on": (360,204,True), "360-off": (360,204,False), "800-off":(800,450,False)}
FIELDS = ["bodyPixels","summedAlpha","peakAlpha","rawRGBPixels","onBodyRGBPixels",
          "peakRawRGBDelta","summedRawRGBDelta","unobstructedBodyPixels","bodyAlphaSha256","rgbDeltaSha256","onBodyRgbDeltaSha256"]
LOAD = """async()=>{const {ArenaView}=await import('/arena.js');const {eyeHeight}=await import('/movement-stance.js');
const c=document.createElement('canvas');c.style.display='block';document.body.replaceChildren(c);window.view=new ArenaView(c);
window.boardingEyeHeight=eyeHeight;const a=await(await fetch('/api/arena?world=depot')).json();await view.setArena(a);
if(!view.depot?.gl|| a.world!=='depot')throw Error('Missing Switchyard WebGL');return a.mapRevision;}"""
ACTOR_FIELDS = 'id team modelId x y z yaw crouching grounded sprinting spawnSequence activeSlot walkPhase walkAmount wallContactSequence pulseSequence catalogUsePulse'.split()
OUTLINE = ('SS','SC','CS','CC')
def actor(v):return {k:v.get(k,0) for k in ACTOR_FIELDS}
def read_file(p):
    content=p.read_bytes()
    return gzip.decompress(content) if p.suffix=='.gz' else content
def write(p,d):
    temp=p.with_suffix(p.suffix+'.tmp')
    temp.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
    temp.replace(p)
def packed(v):
    return hashlib.sha256(struct.pack('<'+'I'*len(v),*v)).hexdigest()
def run_samples(p,inputs,raw=False):
    bysig={};alias={}
    for key,q in inputs.items():
        sig=json.dumps(q,separators=(',',':'));bysig.setdefault(sig,(key,q));alias[key]=bysig[sig][0]
    unique=list(bysig.values());rows={}
    for i in range(0,len(unique),12):
        batch=unique[i:i+12];items=p.evaluate('qs=>qs.map(q=>stepSample(q))',[q for _,q in batch])
        for (key,_),r in zip(batch,items):
            assert r['c']>0
            pix={v//256 for v in r['v']};rg=[v for v in r['rgb']if v//256 in pix];assert len(rg)==r['onBody']
            row=[len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(rg)]
            rows[key]=dict(row=row,alpha=r['v'],rgbOnBody=rg,roi=r['box']) if raw else row
    return {key:rows[ref]for key,ref in alias.items()}
def compact_key(f):return '/'.join(map(str,[f['sh'],f['posture'],f['offsetMm'],f['tick']]))
def inputs_from(src):
    data={};meta={}
    for f in src['frames']:

        key=compact_key(f);crew=[actor(v)for v in f['renderActors']if v['id']!=f['sh']]
        assert len(crew)==15 and f['shot']['yaw']==f['camera']['yaw']
        data[key]=dict(timeMs=f['timeMs'],camera=actor(f['camera']),actors=crew,target=f['aim'])
        meta[key]=dict(tick=f['tick'],yaw=f['camera']['yaw'],x=f['camera']['x'],z=f['camera']['z'],recipient=f['hit'],damage=f['shot']['damage'],angle='asin'if f['chord']else'atan2')
    return data,meta
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('out',type=Path);ap.add_argument('mode',choices=MODES);a=ap.parse_args()
    d=json.loads(read_file(a.frames));source,meta=inputs_from(d);w=a.out;w.mkdir(exist_ok=True,parents=True);mode=a.mode;ww,h,sm=MODES[mode];root=Path(__file__).parent
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding'])as br:
        p=br.new_page(viewport=dict(width=ww,height=h));p.goto(a.url.rstrip('/')+'/health');revision=p.evaluate(LOAD)
        p.evaluate((root/'probe.js').read_text('utf-8-sig'),dict(width=ww,height=h,smooth=sm));scene=p.evaluate((root/'scene.js').read_text('utf-8-sig'),True);write(w/(mode+'-scene.json'),scene)
        q0=source['c5/SS/432/0'];qs=[source[f'c5/SS/432/{t}']for t in range(4)]
        families={'actual-trace':{str(t):q for t,q in enumerate(qs)},'xy-yaw-grid':{},'actors-and-time':{},'duel':{},'sample-phase':{}}
        for t,q in enumerate(qs):
            families['actors-and-time'][str(t)]={**q,'camera':q0['camera']}
            families['duel'][str(t)]={**q,'actors':[v for v in q['actors']if v['id']==q['target']]}
            for y,other in enumerate(qs):
                cam={**q0['camera'],'x':q['camera']['x'],'z':q['camera']['z'],'yaw':other['camera']['yaw']}
                families['xy-yaw-grid'][f'{t}/{y}']={**q0,'camera':cam}
            for step in range(-4,5):
                # Small diagnostic rotations move the camera's central projection
                # by step/8 of a 360-wide pixel, without translating any actor.
                import math
                cam={**q['camera'],'yaw':q['camera']['yaw']+math.atan((step/8)/min(ww*.77,h*1.25))}
                families['sample-phase'][f'{t}/{step}']={**q,'camera':cam}
        results={}
        out=dict(revision=revision,sourceRevision=d['revision'],mode=mode,native=meta,fields=FIELDS,families=results)
        for name,inputs in families.items():results[name]=run_samples(p,inputs,True)
        write(w/(mode+'.json'),out)
        out['stationaryActors']=all(q['actors']==q0['actors']for q in qs)
        out['signed']=run_samples(p,source)
        write(w/(mode+'.json'),out)
        if any(v['id']=='reader-splice' for v in scene):
            p.evaluate('()=>treat(["reader-splice"])')
            out['withoutSpliceSigned']=run_samples(p,source)
            results['without-splice']=run_samples(p,{str(t):q for t,q in enumerate(qs)},True)
        selected=['frontline-screen-7','bench-gantry','frontline-foundry','service-bench']
        if a.mode=='360-on':print('near',[(v['id'],v['p'])for v in scene if 4<v['p'][0]<13 and abs(v['p'][2])<12],flush=True)
        for id in selected:
            p.evaluate('ids=>treat(ids)',[id])
            results['omit-'+id]=run_samples(p,{str(t):q for t,q in enumerate(qs)},True)
        p.evaluate('()=>treat([])')
        photos=w/'photos';photos.mkdir(exist_ok=True)
        for sourceId in ('c5/SS/432','c5/SS/378','c5/SS/360','a5/SS/-432'):
            for t in (range(4)if sourceId=='c5/SS/432'else(0,3)):
                q=source[sourceId+'/'+str(t)];name=mode+'-'+sourceId.replace('/','-')+'-t'+str(t)
                (photos/(name+'.png')).write_bytes(base64.b64decode(p.evaluate('q=>stepPhoto(q)',q)))
        write(w/(mode+'.json'),out);print(mode,revision[:8],[[r['row'][0],r['row'][4]]for r in results['actual-trace'].values()],flush=True)
if __name__=='__main__': main()
