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

MODES = {"360-on": (360,204,True), "800-off": (800,450,False)}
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
def input_id(f):
    return f"{f['sh']}/{f['posture']}/{f['offsetMm']}/{f['tick']}"
def selected(f):
    return abs(f['offsetMm']) in [378,432] or (abs(f['offsetMm'])==360 and f['posture']=='SS')
def load_frames(raw):
    groups={}
    for f in raw['frames']:
        if not selected(f):continue
        assert f['shot']['accepted'] and f['shot']['yaw']==f['camera']['yaw']
        assert f['hit'] in (None,f['aim']), 'Transferred hit: measure recipient independently'
        actors=[actor(a) for a in f['renderActors'] if a['id']!=f['sh']]
        assert len(actors)==15
        k=input_id(f)
        group=k.rsplit('/',1)[0]
        p=dict(timeMs=f['timeMs'],camera=actor(f['camera']),actors=actors,target=f['aim'])
        groups.setdefault(group,[]).append((k,p,f))
    assert all([v[2]['tick'] for v in rows]==list(range(16)) for rows in groups.values())
    assert len(groups)==18
    return groups
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('folder',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('--photos',type=Path);args=ap.parse_args()
    data=read_file(args.frames);raw=json.loads(data);groups=load_frames(raw);out=args.folder
    out.mkdir(parents=True,exist_ok=True);mode=args.mode;width,height,smooth=MODES[mode]
    path=out/(mode+'.json')
    fixtureVersion=hashlib.sha256(Path(__file__).with_name('probe.js').read_bytes()).hexdigest()
    result=dict(fixtureVersion=fixtureVersion,mode=mode,revision=raw['revision'],sourceSha256=hashlib.sha256(data).hexdigest(),fields=FIELDS,groups={})
    if path.exists():
        previous=json.loads(path.read_bytes())
        if previous['sourceSha256']==result['sourceSha256'] and previous['fields']==FIELDS and previous.get('fixtureVersion')==fixtureVersion:result=previous
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(args.url.rstrip('/')+'/health');revision=p.evaluate(LOAD)
        assert revision==raw['revision'],(revision,raw['revision'])
        p.evaluate(Path(__file__).with_name('probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        if args.photos:
            images=out/'photos';images.mkdir(exist_ok=True)
            bykey={k:payload for rows in groups.values() for k,payload,f in rows}
            for name,k in json.loads(args.photos.read_bytes()).items():
                png=base64.b64decode(p.evaluate('q=>stepPhoto(q)',bykey[k]));(images/(name+'.png')).write_bytes(png)
            return
        for group,rows in sorted(groups.items(),key=lambda item:('SS' not in item[0],item[0])):
            if group in result['groups']:continue
            records=[]
            for i in range(0,len(rows),4):
                batch=rows[i:i+4]
                for r in p.evaluate('qs=>qs.map(q=>stepSample(q))',[x[1] for x in batch]):
                    assert r['c']>0
                    pixels={v//256 for v in r['v']}
                    overlap=[v for v in r['rgb'] if v//256 in pixels]
                    assert len(overlap)==r['onBody']
                    records.append([len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(overlap)])
            result['groups'][group]=records;write(path,result)
            print(mode,group,'body RGB',[(i,r[4]) for i,r in enumerate(records) if r[4]][:3],flush=True)
if __name__=='__main__': main()
