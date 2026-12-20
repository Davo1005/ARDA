"""Chalkline. Compare published lamp colours and verify moving rival visibility."""
import argparse
from hashlib import sha256
import json
from unittest.mock import patch

from PIL import Image

import glasswing_lamp as g
import fairlead_lift as lamp
from glasswing_lamp import PASSES, MODES, STAGES, encode, read

OUT=g.f.ROOT/'chalkline/lamp'
SIZES=lamp.SIZES
MODE={'webgl':'800-off','narrow':'360-off','canvas':'canvas'}
STILLS={'c6-a1':lamp.TICKS,'c7-a2':(125,126,130)}


def capture(stage,url,only):
    # Keep the Glasswing replay, scene loading, and observer stance identical.
    if only in (None,'photos'):
        with patch.multiple(g,OUT=OUT,SIZES=SIZES,STILLS=STILLS):
            g.photographs(stage,url)
    if only in (None,'masks'):
        g.measure(stage,url,OUT)


def plate(stage,engine,key,record,photos):
    photo=photos[stage]
    assert record['chrome']==photo['chrome'] and record['revision']==photo['revision']
    shot=photo['engines'][engine][key]
    path=OUT.parent/shot['path']
    assert sha256(path.read_bytes()).hexdigest()==shot['sha256']
    image=Image.open(path).convert('RGB')
    assert image.size==SIZES[engine] and sha256(image.tobytes()).hexdigest()==shot['rgb']
    x,y,w,h=shot['box']
    assert 0<x<x+w<image.width and 0<y<y+h<image.height
    arm,bare=(record[branch][MODE[engine]][key] for branch in PASSES)
    assert min(arm['onBody'],bare['onBody'])>0
    return dict(path=shot['path'],box=shot['box'],body=arm['body'],onBody=arm['onBody'],bare=bare['body']),image


def album(records,pilot):
    photos={stage:read(OUT/(stage+'-photos.json.gz')) for stage in STAGES}
    first,last=photos.values()
    frames={engine:[] for engine in SIZES}
    baseline=read(lamp.ARCHIVE/'run.json.gz')['live']
    with patch.object(g,'STILLS',STILLS):
        g.audit_room_photos(first['engines'])
        cases=list(g.photo_cases())
    for engine,(width,height) in SIZES.items():
        for key,info in cases:
            old,new=(d['engines'][engine][key] for d in (first,last))
            assert old['pose']==new['pose']==first['engines']['webgl'][key]['pose']
            row=dict(**info,width=width,height=height)
            images=[]
            for stage,record in records.items():
                row[stage],rgb=plate(stage,engine,key,record,photos)
                images.append(rgb)
            paint=lamp.support(*images)
            histogram=paint.histogram()
            row.update(changed=sum(histogram[1:]),strong=sum(histogram[32:]),peak=paint.getextrema()[1])
            assert row['changed'] and row['before']['body']==row['after']['body']
            if info['pair']=='c6-a1':
                name=f"{engine}-{info['observer']}-{info['tick']}"
                assert old['rgb']==baseline['photos'][name]['occupied']
                assert new['rgb']==pilot['photos'][name]
            frames[engine].append(row)
    assert all(len(group)==16 for group in frames.values())
    return frames


def colour(left,right):
    changes={k:right[k]['onBody']-p['onBody'] for k,p in left.items()}
    losses=[(right[k]['onBody']/p['onBody'],k,p['onBody'],right[k]['onBody'])
            for k,p in left.items() if changes[k]<0]
    return dict(fewer=sum(d<0 for d in changes.values()),more=sum(d>0 for d in changes.values()),
                same=sum(d==0 for d in changes.values()),worstLoss=max(0,-min(changes.values())),
                worstFraction=min(losses,default=None))


def check_masks(left,right):
    assert left.keys()==right.keys()
    assert all(left[k]['bodyHash']==r['bodyHash'] and left[k]['body']==r['body']
               and bool(left[k]['onBody'])==bool(r['onBody']) for k,r in right.items())
    report=g.groups(left,right)
    assert report['open']['total']==144 and report['hit']['total']==304
    assert report['success']['visible']==448 and report['glass']['total']==280
    report['colour']=colour(left,right)
    report['success']['colour']=colour(*({k:r for k,r in bank.items() if k.startswith(('open/','hit/'))}
                                        for bank in (left,right)))
    report['t125']={k:[{field:bank[k][field] for field in ('body','onBody','onBodyDelta') if field in bank[k]}
                       for bank in (left,right)] for k in left if k.startswith('glass/AB/') and k.endswith('/125')}
    return report


def check_paint(a,b,pilot):
    assert a['poses']==b['poses'] and a['chrome']==b['chrome'] and a['revision']!=b['revision']
    assert a==read(g.OUT/'after.json.gz')
    assert b['source']==pilot['source'] and b['frame']==pilot['mesh']
    for mode,rows in pilot['masks'].items():
        assert all(v==b['equipped'][mode][k] for k,v in rows.items())
    first,last=a['frame'],b['frame']
    assert first['vertices']==last['vertices'] and len(first['vertices'])==632
    materials={}
    for old,new in zip(first['faces'],last['faces'],strict=True):
        assert old['indices']==new['indices']
        if old!=new:
            name=old['material']+' to '+new['material']
            materials[name]=materials.get(name,0)+1
    assert materials=={'hlSling to hlCut':12,'hlSling to hlLock':12,'hoistGlaze to hlCut':48}
    return dict(vertices=len(first['vertices']),faces=len(first['faces']),materials=materials,
                pilotMatches=dict(photos=len(pilot['photos']),masks=sum(map(len,pilot['masks'].values()))))


def compare(verify):
    records={s:read(OUT/(s+'.json.gz')) for s in STAGES}
    a,b=records.values()
    pilot=read(lamp.ARCHIVE/'paint/runs.json.gz')['bands']
    report=dict(before=a['revision'],after=b['revision'],chrome=a['chrome'],paint=check_paint(a,b,pilot))
    for branch in PASSES:
        modes=report[branch]={}
        for mode in MODES:
            modes[mode]=check_masks(a[branch][mode],b[branch][mode])
        four=modes['360-off']['t125']['glass/AB/a2/c7/native/125']
        assert [r['body'] for r in four]==[4,4] and [r['onBody'] for r in four]==[4,4]
    frames=album(records,pilot)
    js=b'window.chalklineLamp='+encode(frames)+b';\n'
    report.update(frames=frames,jsSha256=sha256(js).hexdigest())
    path=OUT/'comparison.json'
    if verify:
        assert json.loads(encode(report))==json.loads(path.read_bytes())
        assert (OUT/'frames.js').read_bytes()==js
    else:
        path.write_bytes((json.dumps(report,indent=2,sort_keys=True)+'\n').encode())
        (OUT/'frames.js').write_bytes(js)
    print('Verified',sum(len(rows) for rows in frames.values()),'image pairs and',
          sum(len(rows) for branch in PASSES for rows in b[branch].values()),'mask pairs.')
    print('A2 observing C7 at step 125',report['equipped']['360-off']['t125']['glass/AB/a2/c7/native/125'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'compare','verify'))
    parser.add_argument('--url')
    parser.add_argument('--only',choices=('photos','masks'))
    args=parser.parse_args()
    if args.action in STAGES:
        url=args.url or ('http://127.0.0.1:5081' if args.action=='before' else 'http://127.0.0.1:7248')
        capture(args.action,url,args.only)
    else:
        compare(args.action=='verify')
