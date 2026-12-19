"""Capture native Rosevault bystander interpolation traces from two final-sized WebGL surfaces."""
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
window.boardingEyeHeight=eyeHeight;const a=await(await fetch('/api/arena?world=yerevan')).json();await view.setArena(a);
if(!view.depot?.gl|| a.world!=='yerevan')throw Error('Missing Rosevault WebGL');return a.mapRevision;}"""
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
POLICIES={'ideal':'renderActors','delayed':'delayedActors','dropped':'omittedActors'}
def cases(raw):
    inputs={};alias={}
    for f in raw['frames']:
        assert f['shot']['accepted'] and f['hit']==f['shot']['recipient']=='a3'
        assert f['camera']['id']=='c5' and f['aim']=='a7'
        assert f['shot']['yaw']==f['camera']['yaw']
        for label,field in POLICIES.items():
            crew=[actor(a)for a in f[field] if a['id']!='c5']
            assert len(crew)==15 and {a['id']for a in crew}=={a['id']for a in f['actors']if a['id']!='c5'}
            q=dict(timeMs=f['timeMs'],camera=actor(f['camera']),actors=crew,target='a3')
            key=f"{f['side']}/{f['posture']}/{label}/{f['tick']}"
            sig=hashlib.sha256(json.dumps(q,separators=(',',':')).encode()).hexdigest()
            inputs.setdefault(sig,(key,q))
            alias[key]=inputs[sig][0]
    return {k:q for k,q in inputs.values()},alias
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('folder',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('--photos',type=Path);a=ap.parse_args()
    payload=read_file(a.frames);native=json.loads(payload);q,alias=cases(native);w=a.folder;w.mkdir(parents=True,exist_ok=True);width,height,smooth=MODES[a.mode]
    path=w/(a.mode+'.json');checksum=hashlib.sha256(payload).hexdigest();fixture=hashlib.sha256(Path(__file__).with_name('probe.js').read_bytes()).hexdigest()
    d=dict(revision=native['revision'],sourceSha256=checksum,fixture=fixture,fields=FIELDS,mode=a.mode,unique=len(q),labels=len(alias),alias=alias,measured={})
    if path.exists():
        previous=json.loads(path.read_bytes())
        if previous['sourceSha256']==checksum and previous['fixture']==fixture:d=previous
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(a.url.rstrip('/')+'/health');revision=p.evaluate(LOAD);assert revision==native['revision']
        p.evaluate(Path(__file__).with_name('probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        if a.photos:
            folder=w/'photos';folder.mkdir(exist_ok=True)
            for name,k in json.loads(a.photos.read_bytes()).items():
                image=p.evaluate('q=>stepPhoto(q)',q[alias[k]])
                (folder/(name+'.png')).write_bytes(base64.b64decode(image))
            return
        def priority(k):
            side,stance,policy,t=k.split('/'); t=int(t)
            return not (3<=t<=16),stance not in ('SS','CS'),side,stance,t,policy
        todo=sorted((k for k in q if k not in d['measured']),key=priority)
        for i in range(0,len(todo),6):
            batch=todo[i:i+6]
            for k,r in zip(batch,p.evaluate('qs=>qs.map(q=>stepSample(q))',[q[k]for k in batch])):
                assert r['c']>0
                pixels={v//256 for v in r['v']};overlap=[v for v in r['rgb'] if v//256 in pixels];assert len(overlap)==r['onBody']
                d['measured'][k]=[len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(overlap)]
            if i%18==0 or i+6>=len(todo):write(path,d)
        print(a.mode,revision[:8],len(d['measured']),len(alias),flush=True)
if __name__=='__main__':main()
