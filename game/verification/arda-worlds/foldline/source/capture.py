"""Capture native Coil Market locker traces from two final-sized WebGL surfaces."""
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

MODES = {"360-on": (360,204,True), "800-off": (800,450,False)}
FIELDS = ["bodyPixels","summedAlpha","peakAlpha","rawRGBPixels","onBodyRGBPixels",
          "peakRawRGBDelta","summedRawRGBDelta","unobstructedBodyPixels","bodyAlphaSha256","rgbDeltaSha256","onBodyRgbDeltaSha256"]
LOAD = """async()=>{const {ArenaView}=await import('/arena.js');const {eyeHeight}=await import('/movement-stance.js');
const c=document.createElement('canvas');c.style.display='block';document.body.replaceChildren(c);window.view=new ArenaView(c);
window.boardingEyeHeight=eyeHeight;const a=await(await fetch('/api/arena?world=tokyo')).json();await view.setArena(a);
if(!view.depot?.gl|| a.world!=='tokyo')throw Error('Missing Coil Market WebGL');return a.mapRevision;}"""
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
def framesets(raw):
    unique={};alias={};meta={}
    for group,frames in [('moving',raw['frames']),('control',raw['controls'])]:
        for f in frames:
            pose=f['pose'];source,aim=pose.split('/')[0].split('>')
            side=f.get('side','stationary');t=f.get('tick',0)
            fixtures=('occupied','duel') if source=='a8' else ('occupied',)
            peers=f.get('renderActors',f.get('actors'))
            for fix in fixtures:
                crew=[actor(v)for v in peers if v['id']!=source and (fix!='duel' or v['id']==aim)]
                p=dict(timeMs=f.get('timeMs',4500),camera=actor(f['camera']),actors=crew,target=aim)
                assert p['camera']['id']==source and len(crew)==(15 if fix=='occupied' else 1)
                k=f"{group}/{pose}/{side}/{fix}/{t}"
                sig=hashlib.sha256(json.dumps(p,separators=(',',':')).encode()).hexdigest()
                unique.setdefault(sig,(k,p)); alias[k]=unique[sig][0]
                if k in meta:raise ValueError('Duplicate key '+k)
                meta[k]=dict(tick=t,x=f['camera']['x'],z=f['camera']['z'],yaw=f['camera']['yaw'],shot=f['shots'][fix])
    return {k:v for k,v in unique.values()},alias,meta
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('out',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('action',choices=['actual','solid','photos']);ap.add_argument('--plan',type=Path);a=ap.parse_args()
    raw=read_file(a.frames);native=json.loads(raw);inputs,alias,meta=framesets(native);out=a.out;out.mkdir(parents=True,exist_ok=True)
    m=a.mode;width,height,smooth=MODES[m];path=out/(m+'.json');rev=native['revision']
    d=dict(revision=rev,mode=m,inputSha256=hashlib.sha256(raw).hexdigest(),fields=FIELDS,alias=alias,measured={},solid={},bodySamples={})
    if path.exists():
        saved=json.loads(path.read_bytes())
        if d['inputSha256']==saved['inputSha256']:d=saved
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(a.url.rstrip('/')+'/health');assert p.evaluate(LOAD)==rev
        p.evaluate(Path(__file__).with_name('probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        locker=p.evaluate(Path(__file__).with_name('solid.js').read_text('utf-8-sig'));d['locker']=locker
        if a.action=='photos':
            folder=out/'photos';folder.mkdir(exist_ok=True)
            for name,k in json.loads(a.plan.read_bytes()).items():
                png=base64.b64decode(p.evaluate('q=>stepPhoto(q)',inputs[alias[k]]));(folder/(name+'.png')).write_bytes(png)
            return
        if a.action=='solid':
            assert len(d['measured'])==len(inputs)
            p.evaluate('()=>switchSolid(true)')
            todo=[k for k in inputs if k not in d['solid'] and d['measured'][k][0]]
            for i in range(0,len(todo),12):
                keys=todo[i:i+12]
                for k,solid in zip(keys,p.evaluate('qs=>qs.map(q=>sampleBody(q))',[inputs[k]for k in keys])):
                    real=d['bodySamples'][k];s=dict(divmod(v,256)for v in solid);removed=[v for v in real if v//256 not in s]
                    reduced=[v for v in real if v%256>s.get(v//256,0)]
                    d['solid'][k]=[len(solid),packed(solid),len(removed),len(reduced),sum(v%256-s.get(v//256,0)for v in reduced),removed[:5]]
                if i%60==0 or i+12>=len(todo):write(path,d)
            d['solidComplete']=True;write(path,d);print('solid',m,len(todo),flush=True);return
        def priority(k):
            gr,who,stance,idx,side,fix,t=k.split('/')
            return gr!='control',fix!='duel',int(idx) not in (16,102),int(t),side,stance,int(idx)
        todo=sorted((k for k in inputs if k not in d['measured']),key=priority)
        for i in range(0,len(todo),10):
            keys=todo[i:i+10]
            for k,r in zip(keys,p.evaluate('qs=>qs.map(q=>stepSample(q))',[inputs[k] for k in keys])):
                assert r['c']
                covered={v//256 for v in r['v']};overlap=[v for v in r['rgb']if v//256 in covered];assert len(overlap)==r['onBody']
                d['measured'][k]=[len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(overlap)]
                d['bodySamples'][k]=r['v']
            if i%30==0 or i+10>=len(todo):write(path,d)
        print('actual',m,len(inputs),len(alias),flush=True)
if __name__=='__main__':main()
