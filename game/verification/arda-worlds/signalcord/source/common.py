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
