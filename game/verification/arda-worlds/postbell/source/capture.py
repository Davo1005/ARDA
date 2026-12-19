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
POLICIES={'ideal':'renderActors','c1-late':'isolatedDelayedActors','c1-drop':'isolatedOmittedActors','room-late':'delayedActors','room-drop':'omittedActors'}
def cases(raw):
    bysig={};alias={};lookup={}
    for f in raw['frames']:
        assert f['camera']['id']=='c5' and f['shot']['accepted'] and f['shot']['yaw']==f['camera']['yaw']
        assert f['hit']==f['shot']['recipient']
        for policy,attr in POLICIES.items():
            crew=[actor(v)for v in f[attr]if v['id']!='c5'];assert len(crew)==15
            q=dict(timeMs=f['timeMs'],camera=actor(f['camera']),actors=crew,target='a3')
            k=f"{f['side']}/{f['posture']}/{policy}/{f['tick']}";sig=json.dumps(q,separators=(',',':'))
            bysig.setdefault(sig,(k,q));alias[k]=bysig[sig][0]
            lookup[k]=q
    return dict(bysig.values()),alias,lookup
def ptr(k):return '/'.join(map(str,k))
def record(r):
    assert r['c']>0;px={x//256 for x in r['v']};overlap=[n for n in r['rgb'] if n//256 in px];assert len(overlap)==r['onBody']
    return [len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(overlap)]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('folder',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('action',choices=['target','second','photos']);ap.add_argument('--plan',type=Path);a=ap.parse_args()
    by=read_file(a.frames);raw=json.loads(by);unique,alias,lookup=cases(raw);w=a.folder;w.mkdir(parents=True,exist_ok=True);mode=a.mode;width,height,smooth=MODES[mode];src=Path(__file__).parent
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(a.url.rstrip('/')+'/health');rev=p.evaluate(LOAD);assert rev==raw['revision']
        p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        if a.action=='photos':
            images=w/'photos';images.mkdir(exist_ok=True)
            for name,k in json.loads(a.plan.read_bytes()).items():
                image=p.evaluate('q=>stepPhoto(q)',lookup[k]);(images/(name+'.png')).write_bytes(base64.b64decode(image))
            return
        if a.action=='second':
            secondary(p,lookup,raw,w,mode);return
        path=w/(mode+'.json');d=dict(revision=rev,sourceSha256=hashlib.sha256(by).hexdigest(),fields=FIELDS,unique=len(unique),alias=alias,measured={},roi={})
        if path.exists():
            prev=json.loads(path.read_bytes())
            if prev['sourceSha256']==d['sourceSha256']:d=prev
        def priority(k):
            side,stance,policy,t=k.split('/');return not(3<=int(t)<=16),stance not in ('CS','SS'),side,stance,int(t),policy
        todo=sorted((k for k in unique if k not in d['measured']),key=priority)
        for i in range(0,len(todo),8):
            batch=todo[i:i+8]
            for k,r in zip(batch,p.evaluate('qs=>qs.map(q=>stepSample(q))',[unique[k]for k in batch])):
                d['measured'][k]=record(r);d['roi'][k]=r['box']
            if i%24==0 or i+8>=len(todo):write(path,d)
        print('target',mode,len(unique),len(alias),flush=True)
def secondary(p,lookup,raw,w,mode):
    output={};cache={};seen={}
    for f in raw['frames']:
        side,stance,t=f['side'],f['posture'],f['tick']
        pick=9 if stance[0]=='S'else (6 if side=='left'else 3)
        if not pick-1<=t<=pick+9:continue
        for kind in ('late','drop'):
            key=f'{side}/{stance}/{kind}/{t}'
            qa={**lookup[f'{side}/{stance}/c1-{kind}/{t}'],'target':'c3'}
            qb={**lookup[f'{side}/{stance}/room-{kind}/{t}'],'target':'c3'}
            actorA={v['id']:v for v in qa['actors']};actorB={v['id']:v for v in qb['actors']}
            different=[id for id in actorA if actorA[id]!=actorB[id]]
            # The local C5 camera is native. Steady actors may acquire different
            # interpolation metadata; only their actual renderer fields enter here.
            if any(k!='c3' for k in different):raise ValueError(('extra moving actors',different))
            sig=json.dumps([qa,qb],separators=(',',':'))
            if sig not in cache:
                measured=p.evaluate('([a,b])=>deliveryCompare(a,b)',[qa,qb])
                cache[sig]=key;seen[key]=measured
            ref=cache[sig];m=seen[ref]
            output[key]=dict(measurement=ref,changedRoster=different,isolatedX=actorA['c3']['x'],isolatedZ=actorA['c3']['z'],wholeX=actorB['c3']['x'],wholeZ=actorB['c3']['z'])
    write(w/(mode+'-second.json'),dict(revision=raw['revision'],comparisons=output,measurements=seen,method='Independent C3 alpha and natural with/without C3 body, retaining all boot shadows. Per-pixel signed colour contributions are subtracted between otherwise identical historical deliveries. Only the moved C3 body contributes to this diagnostic.'))
    print('C3',mode,len(output),len(seen),max(m['bodyRgbContributionChanged'] for m in seen.values()),flush=True)
if __name__=='__main__':main()
