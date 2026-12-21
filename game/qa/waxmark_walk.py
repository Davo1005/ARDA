"""Check the private Breakwater stance trial against the earlier 1.2 m transition."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import gzip
import json
import math
import shutil

import cobaltshift_frames as framing
import copperband_walk as walking
import dewlace_turn as turn
import waxmark_hold

ROOT=walking.ROOT.parents[1]/'waxmark/walk'
MODES=('keyboard','hybrid','touch')


def read(folder,name):
    return json.loads((folder/(name+'.json')).read_bytes())


def write(folder,name,record):
    (folder/(name+'.json')).write_bytes((json.dumps(record,indent=2)+'\n').encode())


def capture(scratch,old,new):
    from playwright.sync_api import sync_playwright
    folder=scratch/'walk-data'
    with patch.object(walking,'CODES',('old','new')):
        walking.capture(folder,[old,new])
    waxmark_hold.capture(scratch/'held',old,new)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in framing.SIZES:
            data=framing.capture(browser,new,size,True,folder,route_scripts=False)
            write(folder,'public-'+str(size[0]),data)
        cards={tag:[turn.run(browser,url,s,tag,folder)for s in walking.SIZES]
               for tag,url in (('old',old),('new',new))}
        write(folder,'cards',cards)


def check_frames(previous,trial):
    assert len(previous)==len(trial)
    weight=1
    steps=[]
    last=trial[0]
    for a,b in zip(previous,trial,strict=True):
        assert {k:v for k,v in a.items()if k!='eye'}=={k:v for k,v in b.items()if k!='eye'}
        body=b['body']
        # The two extra draws for the zoom buttons use the same timestamp.
        if b['zoom']==last['zoom']:
            weight=max(0,min(1,weight+(.1 if b['zoom'] else -.1)))
        else:
            assert abs(b['eye']-last['eye'])<1e-8
        t=min(1,math.hypot(b['x']+3.529,b['z']+7.99)/1.2)
        blend=weight**2*(3-2*weight)
        expected=body['y']+(.95 if body['crouching'] else 1.33-.34*blend*(1-t*t*(3-2*t)))
        assert math.isclose(b['eye'],expected,abs_tol=1e-7),(b,expected)
        if b['phase'] in ('zoomOff','zoomOn','wideWalk','return'):
            steps.append(abs(b['eye']-last['eye']))
        last=b
    return round(max(steps)*1000,4)


def check_held(old,new):
    assert old['mode']==new['mode']
    mode=new['mode']
    touch=mode=='touch'
    before,after=old['frames'],new['frames']
    assert len(before)==len(after)==(99 if touch else 101)
    # At exactly the entry yaw, retain the player's bearing across zoom.
    steps=[]
    gap=[]
    for i,(a,b) in enumerate(zip(before,after,strict=True)):
        phase=b['phase']
        assert phase==a['phase'] and b['zoom']==a['zoom']
        assert b['body']['yaw']==b['heading']==b['yaw']
        assert b['compass']=='Facing N'
        assert all(a['body'][k]==b['body'][k]for k in ('x','z','y','crouching','sprinting'))
        assert b['x']==a['x']==b['body']['x']==-3.529
        assert b['z']==a['z']==b['body']['z']
        assert b['z']<=-5.925+1e-8
        if phase=='bearing':
            assert abs(b['yaw']-.026)<1e-7
            gap.append(abs(a['yaw']-b['yaw']))
        elif phase not in ('ArrowLeft','ArrowRight'):
            assert b['yaw']==a['yaw']==0
        if phase=='wall':
            assert abs(b['z']+5.925)<1e-8
        if phase in ('off','on','ArrowUp','ArrowDown','wall','stop'):
            steps.append(abs(b['eye']-after[i-1]['eye']))
    assert abs(max(gap)-.16352093661032016)<1e-7
    assert abs(after[-1]['z']+8.421)<1e-8
    cuts=[i for i,b in enumerate(after)if b['phase']in ('off','on')and b['zoom']!=after[i-1]['zoom']]
    assert len(cuts)==(0 if touch else 2)
    for i in cuts:
        assert after[i]['z']==after[i-1]['z']
        assert abs(abs(after[i+1]['z']-after[i]['z'])-.096)<1e-7
        assert abs(after[i]['eye']-after[i-1]['eye'])<1e-7
    assert max(steps)<.08
    return dict(mode=mode,frames=len(after),switches=len(cuts),limitZ=round(max(b['z']for b in after),3),
                beforeStepMm=[round(1000*(before[i]['eye']-before[i-1]['eye']),4)for i in cuts],
                afterStepMm=[round(1000*(after[i]['eye']-after[i-1]['eye']),4)for i in cuts],
                maxStepMm=round(max(steps)*1000,4),bearingDriftBeforeDeg=round(math.degrees(max(gap)),4))


def pictures(data):
    for build in data['walks'].values():
        for run in build['runs']:
            yield from run['shots'].values()
    for records in data['cards'].values():
        for run in records:
            for row in run['rows'].values():
                if 'postcard' in row:
                    yield row['postcard']
    for visit in data['sweep']:
        for row in visit['records']:
            if 'photo'in row:
                yield dict(file=row['photo'],sha256=row['sha256'])


def analyse(data,base):
    old,new=[data['walks'][tag]for tag in ('old','new')]
    revision=old['runs'][0]['revision']
    assert {name for name,value in old['scripts'].items()if new['scripts'][name]!=value}=={'client.js'}
    walks=[]
    for a,b in zip(old['runs'],new['runs'],strict=True):
        ref=walking.check_run('trial',a,base)
        assert b['revision']==revision and not b['errors']
        assert all(b['origin'][k]==b['restored'][k]for k in b['origin']if k!='dt')
        max_step=check_frames(a['frames'],b['frames'])
        assert all(abs(row['eye']-.95)<1e-8 for row in b['frames']if row['body']['crouching'])
        walks.append(dict(input=b['input'],before=ref,afterCrouchMm=950,maxZoomWalkStepMm=max_step))
    held=[check_held(data['held']['old'][m],data['held']['new'][m])for m in MODES]
    ref=json.loads(gzip.decompress((framing.ROOT/'visits.json.gz').read_bytes()))
    choices=regular=poses=0
    for size,visit,saved in zip(framing.SIZES,data['sweep'],ref,strict=True):
        turn.check_pose(size,visit,saved['trial'])
        assert visit['revision']==revision
        choices+=sum(len(p['steps'])for p in visit['paths'])
        regular+=len(visit['regular'])
        poses+=len(visit['records'])
    assert (choices,regular,poses)==(272,32,144)
    for records in data['cards'].values():
        for record in records:
            rows=record['rows']
            assert rows['origin']==rows['restored']
            assert rows['turn']['raw']>.43 and rows['first']['heading']==0
            for key in ('entry','turn','walk'):
                row=rows[key]
                assert row['revision']==revision and row['raw']==row['yaw']==row['heading']
                assert row['postcard']['size'][0]>0
    shots=list(pictures(data))
    for shot in shots:
        assert sha256((base/shot['file']).read_bytes()).hexdigest()==shot['sha256']
    return dict(revision=revision,walks=walks,held=held,choices=choices,regular=regular,poses=poses,
                postcards=12,photos=len(shots),unique=len({s['file']for s in shots}))


def seal(scratch):
    folder=scratch/'walk-data'
    data=dict(walks=read(folder,'input'),cards=read(folder,'cards'),
              sweep=[read(folder,f'public-{w}')for w,h in framing.SIZES],
              held={tag:{m:read(scratch/'held',tag+'-'+m)for m in MODES}for tag in ('old','new')})
    report=analyse(data,folder)
    ROOT.mkdir(parents=True,exist_ok=True)
    for shot in pictures(data):
        shutil.copyfile(folder/shot['file'],ROOT/shot['file'])
    raw=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (ROOT/'frames.json.gz').write_bytes(raw)
    write(ROOT,'walk',dict(report,sha256=sha256(raw).hexdigest()))


def verify():
    raw=(ROOT/'frames.json.gz').read_bytes()
    report=read(ROOT,'walk')
    assert sha256(raw).hexdigest()==report.pop('sha256')
    assert analyse(json.loads(gzip.decompress(raw)),ROOT)==report
    print('Water tug camera verified on eight layouts, 272 choices and 12 postcards.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','seal','verify'))
    parser.add_argument('--scratch',type=Path)
    parser.add_argument('--old',default='http://127.0.0.1:7284')
    parser.add_argument('--new',default='http://127.0.0.1:7285')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.task!='verify' and not args.scratch:
        parser.error('Supply a scratch folder')
    if args.task=='capture':
        capture(args.scratch,args.old,args.new)
    elif args.task=='seal':
        seal(args.scratch)
        verify()
    else:
        verify()
