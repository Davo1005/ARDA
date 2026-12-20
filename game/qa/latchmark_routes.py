"""Latchmark. Preserve Rime Ferry's native channel rules and moving sight lines."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from ParallaxArrivals import run as nav
from seedwake_visibility import race_cases
import filigree_lamp as f

OUT=f.ROOT/'latchmark/routes'
WORK=Path('.local-check/latchmark-routes')
SEALED=WORK/'sealed'
ICE=f.ROOT/'icewire'
STAGES=('before','after')
LABELS={'before':'Chalkline','after':'Latchmark'}
MODES={'webgl':'800-off','narrow':'360-off','canvas':'canvas'}
SOURCE='/assets/worlds/stockholm/icewire.js'


def measure(stage,url,override=None):
    source=override.read_bytes() if override else urlopen(url.rstrip('/')+SOURCE).read()
    dest=WORK if override else OUT
    dest.mkdir(exist_ok=True,parents=True)
    result=dict(source=sha256(source).hexdigest(),masks={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        if override:
            page.route('**/icewire.js*',lambda route:route.fulfill(content_type='text/javascript',body=source))
        page.goto(url.rstrip('/')+'/health')
        rev=page.evaluate(f.OPEN.replace('gyumri','stockholm'))
        poses={}
        floor={}
        for family in ('contact','parked'):
            prefix='before' if override else stage
            data=nav.read(SEALED/f'{prefix}-rime-{family}.json')
            assert rev==data['mapRevision']
            questions,_=race_cases(page,data,family=='parked')
            for name,pose in questions.items():
                _,_,site,tick=name.split('/')
                if site=='travel':
                    continue
                target=pose['actors'][0]
                floor[name]=[target['x'],target['z']]
                if 310<=int(tick)<=332:
                    poses[name.replace('/','-')]=pose
        assert len(poses)==276 and len(floor)==4872
        feet=page.evaluate("""pts=>Object.fromEntries(Object.entries(pts).map(
            ([k,[x,z]])=>[k,[x,z,view.floorAt(x,z),view.floorAt.heightAt(x,z)]]))""",floor)
        result.update(revision=rev,chrome=browser.version,poseDigest=nav.digest(poses),feet=feet)
        for engine,mode in MODES.items():
            f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",f.SOFTWARE)
            readings=result['masks'][engine]=f.distinct(page,poses)
            f.store(dest/(stage+'-masks.json.gz'),result)
            print(stage,engine,len(readings),'masks, minimum',min(r['body'] for r in readings.values()),flush=True)
        page.close()


def cameras(url):
    poses={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        for family in ('contact','parked'):
            data=nav.read(SEALED/f'before-rime-{family}.json')
            questions,_=race_cases(page,data,family=='parked')
            poses.update({k.replace('/','-'):v for k,v in questions.items()
                          if '/travel/' not in k and 310<=int(k.split('/')[-1])<=332})
    f.store(OUT/'poses.json.gz',poses)


def camera_rows(a,b,raw):
    frames={}
    body=raw['contact']['assignments'][0]['samples'][320]['cyanToAmber']['centreHit']
    face,=body['faces']
    wall=face['block']
    assert face['index']==19 and wall['h']==.1
    south=wall['z']-wall['d']/2
    east=wall['x']+wall['w']/2
    for engine,left in a['masks'].items():
        rows=frames[engine]={}
        right=b['masks'][engine]
        for key,old in left.items():
            code,seat,site,num=key.split('-')
            tick=int(num)
            family='parked' if site=='parked' else 'contact'
            trace,=[v for v in raw[family]['assignments'] if (v['cyanMark']+v['amberMark']).lower()==code]
            point=trace['samples'][tick]
            c,r=point['cyan'],point['amber']
            shot=point['cyanToAmber' if seat=='c7' else 'amberToCyan']
            first=322 if family=='parked' else 321
            clear=tick>=first
            assert trace['first']==first and shot['torsoSight']==shot['pulseReaches']==clear
            if not clear:
                assert all(shot[p]['faces']==[face] for p in ('centreHit','pulseHit'))
            mm=None
            if c['z']<=south<=r['z']:
                x=c['x']+(south-c['z'])/(r['z']-c['z'])*(r['x']-c['x'])
                mm=round(1000*(x-east),4)
                assert clear==(mm>0)
            else:
                assert clear
            new=right[key]
            assert old['bodyHash']==new['bodyHash'] and old['body']==new['body']>0
            assert old['onBody']==new['onBody']>0
            rows[key]=dict(tick=tick,first=first,clear=clear,clearanceMm=mm,
                           before=old['body'],after=new['body'],beforeRGB=old['onBody'],afterRGB=new['onBody'])
        assert len(rows)==276
    return frames


def script(frames):
    return b'window.latchmarkRoutes='+f.encode(frames)+b';\n'


def sweep(stage,url):
    """Check Icewire aim and parked samples outside the focused interval."""
    started=time.monotonic()
    result=dict(masks={})
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page=browser.new_page()
        page.goto(url.rstrip('/')+'/health')
        rev=page.evaluate(f.OPEN.replace('gyumri','stockholm'))
        poses={}
        for family in ('contact','parked'):
            data=nav.read(SEALED/f'{stage}-rime-{family}.json')
            assert rev==data['mapRevision']
            questions,_=race_cases(page,data,family=='parked')
            for name,pose in questions.items():
                _,_,site,tick=name.split('/')
                if site in ('aim','parked') and not 310<=int(tick)<=332:
                    poses[name.replace('/','-')]=pose
        result.update(revision=rev,poseDigest=nav.digest(poses),chrome=browser.version)
        assert len(poses)==3064
        for engine in ('narrow','webgl','canvas'):
            mode=MODES[engine]
            f.prepare(page,mode if engine!='canvas' else '800-off')
            if engine=='canvas':
                page.evaluate("src=>{view.depot=null;window.readBody=(0,eval)(src)}",f.SOFTWARE)
            rows=result['masks'][engine]={}
            for lo,hi in [(260,405),(180,259),(0,179)]:
                inputs={k:v for k,v in poses.items() if lo<=int(k.split('-')[-1])<=hi}
                new=f.distinct(page,inputs)
                rows.update(new)
                f.store(WORK/f'{stage}-sweep.json.gz',result)
                print(stage,engine,lo,hi,len(rows),round(time.monotonic()-started,2),flush=True)
        page.close()


PILOTS=('pilot','under','underb','bridge','bridgeb')
BUILDS={'before':'chalkline-live','after':'latchmark-live'}
URLS={'before':'http://127.0.0.1:5081','after':'http://127.0.0.1:7249'}


def load_native(stage):
    data={}
    for suffix in ('contact','parked','openings','returns','tracks','channel','report'):
        name=f'{stage}-rime'+('' if suffix=='report' else '-'+suffix)+'.json'
        data[suffix]=f.read(SEALED/(name+'.gz')) if suffix=='tracks' else nav.read(SEALED/name)
    return data


def pack():
    base=f.read(OUT/'before-masks.json.gz')
    for stage in STAGES:
        f.store(OUT/f'{stage}-native.json.gz',load_native(stage))
        f.store(OUT/f'{stage}-sweep.json.gz',f.read(WORK/f'{stage}-sweep.json.gz'))
    trials={}
    for name in PILOTS:
        path=WORK/f'{name}.js'
        if not path.is_file():
            path=WORK.parent/'latchmark-final'/f'{name}.js'
        data=f.read(WORK/f'{name}-masks.json.gz')
        assert all(data[k]==base[k] for k in ('revision','chrome','feet','poseDigest'))
        assert sha256(path.read_bytes()).hexdigest()==data['source']
        changes={m:{k:r for k,r in rows.items() if r!=base['masks'][m][k]} for m,rows in data['masks'].items()}
        trials[name]=dict(source=path.read_bytes().decode(),sha256=data['source'],delta=changes,digest=nav.digest(data))
    f.store(OUT/'trials.json.gz',trials)


def pilots(a,b):
    trials=f.read(OUT/'trials.json.gz')
    assert set(trials)==set(PILOTS)
    result={}
    for name,meta in trials.items():
        assert sha256(meta['source'].encode()).hexdigest()==meta['sha256']
        rows={m:dict(a['masks'][m],**delta) for m,delta in meta['delta'].items()}
        full=dict(a,source=meta['sha256'],masks=rows)
        assert nav.digest(full)==meta['digest']
        if name=='bridge':
            assert dict(full,revision=b['revision'])==b
        samples={}
        for mode,new in rows.items():
            old=a['masks'][mode]
            loss=min((r['body']-old[k]['body'],k,old[k]['body'],r['body']) for k,r in new.items())
            samples[mode]=dict(changed=sum(v['bodyHash']!=old[k]['bodyHash'] for k,v in new.items()),
                               smaller=sum(v['body']<old[k]['body'] for k,v in new.items()),
                               lost=sum(old[k]['body']>0 and v['body']==0 for k,v in new.items()),
                               worst=loss if loss[0]<0 else None)
            assert len(new)==276 and samples[mode]['lost']==0
        result[name]=dict(samples=samples,sha256=meta['sha256'],digest=meta['digest'])
    return result


def native_pair():
    before,after=(f.read(OUT/f'{s}-native.json.gz') for s in STAGES)
    assert before['report']['fingerprints']==after['report']['fingerprints']
    historic=nav.read(ICE/'after-rime.json')
    for stage,native in zip(STAGES,(before,after)):
        report=native['report']
        assert report['release']==LABELS[stage] and report['tickRate']==60
        assert report['windowEdges']==historic['windowEdges']
        for packet in native.values():
            assert packet['tickRate']==60
            assert packet.get('mapRevision',packet.get('revision'))==report['mapRevision']
            assert packet.get('serverSha256',report['serverSha256'])==report['serverSha256']
        tracks=native['tracks']['tracks']
        openings=native['openings']['contacts']
        assert len(tracks)==32 and sum(map(len,tracks.values()))==12526 and len(openings)==128
        focus={k:{x['cyanMark']:x['samples'] for x in native[k]['assignments']} for k in ('contact','parked')}
        assert nav.rime_edges(focus['contact'],focus['parked'])==report['windowEdges']
        for row in openings:
            for run in (row,row['stopped']):
                assert run['cyanToAmber']==run['amberToCyan'] and run['first']==run['cyanToAmber'][0][0]
            if (row['cyan'],row['amber'])==(7,8):
                assert (row['cyanDeckTick'],row['amberDeckTick'],row['first'],row['stopped']['first'])==(187,405,321,322)
                for k,views in focus.items():
                    nav.check_frames(views[row['cyanMark']],row,tracks,k=='parked')
        prints=dict(positions=nav.digest(tracks),openings=nav.digest(openings),
                    focus=nav.digest(focus['contact']),stopped=nav.digest(focus['parked']),
                    channel=nav.digest(native['channel']['contacts']),
                    visits=nav.digest({k:native['returns'][k] for k in ('trips','handRelease','district')}))
        assert prints==report['fingerprints']
        assert all(v==historic['fingerprints'][k] for k,v in prints.items() if k!='visits')
    return before,after


def all_samples(before,after):
    sweeps=[f.read(OUT/f'{stage}-sweep.json.gz') for stage in STAGES]
    assert sweeps[0]['poseDigest']==sweeps[1]['poseDigest']
    for extra,focus in zip(sweeps,(before,after),strict=True):
        assert extra['revision']==focus['revision'] and extra['chrome']==focus['chrome']
    result={}
    for mode in MODES:
        pairs=[]
        for extra,focus in zip(sweeps,(before,after),strict=True):
            rows={**extra['masks'][mode],**focus['masks'][mode]}
            assert len(rows)==3340
            assert all(f'{code}-{eye}-{view}-{t}' in rows for code in ('ab','ba') for eye in ('c7','a8')
                       for view in ('aim','parked') for t in range(406))
            pairs.append(rows)
        left,right=pairs
        assert left.keys()==right.keys()
        changed={}
        for k,old in left.items():
            new=right[k]
            assert old.keys()==new.keys()
            if old!=new:
                assert all(old[p]==new[p] for p in old if p not in ('colourDeltaHash','onBodyDelta'))
                changed[k]=[old['onBodyDelta'],new['onBodyDelta']]
        result[mode]=dict(samples=len(right),visible=sum(bool(v['body']) for v in right.values()),
                          depthChanges=0,visibleCountChanges=0,contrastChanges=changed)
    return result


def compare(verify):
    native=native_pair()
    masks=[f.read(OUT/f'{stage}-masks.json.gz') for stage in STAGES]
    a,b=masks
    historic=nav.read(ICE/'art/icewire.json')['poses']
    poses=f.read(OUT/'poses.json.gz')
    assert len(historic.keys() & poses.keys())==20
    assert all(historic[k]==poses[k] for k in historic.keys() & poses.keys())
    assert nav.digest(poses)==a['poseDigest']==b['poseDigest']
    assert a['chrome']==b['chrome'] and a['feet']==b['feet'] and len(a['feet'])==4872
    original={k:v for k,v in a['feet'].items() if '/parked/' not in k}
    ice_floor=nav.read(ICE/'motion/icewire-sight.json')['floorLookup']
    assert len(original)==ice_floor['samples']==3248 and nav.digest(original)==ice_floor['sha256']
    builds={}
    for stage,raw,view in zip(STAGES,native,masks,strict=True):
        report=raw['report']
        assert report['mapRevision']==view['revision']
        builds[LABELS[stage]]=dict(server=report['serverSha256'],revision=report['mapRevision'],
                                   source=view['source'],native=nav.digest(raw),masks=nav.digest(view))
    frames=camera_rows(a,b,native[0])
    js=script(frames)
    report=dict(builds=builds,chrome=a['chrome'],sight=all_samples(a,b),pilots=pilots(a,b),
                positions=12526,assignments=128,firstTick=dict(cyan=187,moving=321,parked=322,amber=405),
                margins=native[0]['report']['windowEdges'],fingerprints=native[0]['report']['fingerprints'],
                feet=dict(samples=len(a['feet']),digest=nav.digest(a['feet']),matchedIcewire=len(original)),
                poseDigest=a['poseDigest'],framesSha256=sha256(js).hexdigest())
    if verify:
        assert nav.read(OUT/'comparison.json')==json.loads(f.encode(report))
        assert (OUT/'frames.js').read_bytes()==js
    else:
        (OUT/'comparison.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())
        (OUT/'frames.js').write_bytes(js)
    print('Matched 128 assignments, 12,526 native movement samples, 4,872 floor readings and',
          sum(x['samples'] for x in report['sight'].values()),'actor masks')
    print('First available shot ticks',report['firstTick'])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*STAGES,'pilots','compare','verify'))
    parser.add_argument('--url')
    parser.add_argument('--publication',type=Path)
    args=parser.parse_args()
    stage=args.action
    if stage in STAGES:
        pub=args.publication or WORK.parent/BUILDS[stage]
        url=args.url or URLS[stage]
        subprocess.run([sys.executable,'-B',nav.HERE/'run.py',stage,pub,WORK,LABELS[stage],'--world','rime'],
                       check=True)
        measure(stage,url)
        if stage=='before':
            cameras(url)
        sweep(stage,url)
    elif stage=='pilots':
        for key,trial in f.read(OUT/'trials.json.gz').items():
            path=WORK/f'{key}.js'
            path.write_bytes(trial['source'].encode())
            measure(key,args.url or URLS['before'],path)
    else:
        if stage=='compare':
            pack()
        compare(stage=='verify')


if __name__=='__main__':
    main()
