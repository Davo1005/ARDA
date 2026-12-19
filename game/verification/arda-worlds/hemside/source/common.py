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

MODES = {"360-on": (360,204,True), "800-off": (800,450,False),"360-off":(360,204,False)}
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
