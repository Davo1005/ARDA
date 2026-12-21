"""Verify interrupted Water tug lens taps and ordinary input in two private copies."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json
import shutil

import cobaltshift_frames as framing
from dewlace_turn import check_pose
from potsherd_walk import pictures, read, check_touch, sweep

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/rivetmark/walk'
TAGS=('prior','test')


def interruptions(run,fixed):
    phases=['single','firstUp','thirdGone','thirdHeld','cancel','blur','again','stop']
    assert [row['phase']for row in run['results']]==phases
    clicks=[]
    for case in run['results']:
        p=case['phase']
        log=[e for e in run['events']if e.get('phase')==p]
        taps=[e for e in log if e['type']=='click' and e['id']=='inspect-magnify']
        touches=[e for e in log if e['type'].startswith('touch')]
        assert all(e['trusted']for e in touches)
        assert [e['count']for e in touches[:2]]==[1,2]
        assert touches[1]['id']=='inspect-magnify' and touches[-1]['count']==0
        if p.startswith('third'):
            assert touches[2]['count']==3 and touches[2]['id']=='inspect-view'
            order=[e['changed'][0]for e in touches if e['type']=='touchend']
            assert order==([3,2,1]if p=='thirdGone'else [2,3,1])
        if p=='cancel':
            assert touches[-1]['type']=='touchcancel'
        if p=='stop':
            assert any(e['type']=='click'and e['id']=='inspect-frontline'for e in log)
            assert not case['end']['zoom']
            for dim in ('x','z'):
                assert abs(case['end'][dim]-run['origin'][dim])<1e-8
        else:
            assert case['begin']['zoom'] and case['end']['zoom']==(not taps)
            assert case['end']['yaw']==0
        clicks.extend([p]*len(taps))
    assert clicks==(['single','firstUp','again'] if fixed else ['single','firstUp','thirdGone','thirdHeld','again'])
    return dict(screen=run['viewport'],frames=len(run['frames']),clicks=clicks,
                stale=sum(p.startswith('third')for p in clicks),restored=True)


def analyse(data,folder):
    old,new=(data[k]for k in TAGS)
    rev=read(ROOT.parent,'atlas')['sectors']['harbor']['after']
    assert {k for k,v in old['scripts'].items()if new['scripts'][k]!=v}=={'client.js'}
    for a,b in zip(old['runs'],new['runs'],strict=True):
        assert a['frames']==b['frames']and a['events']==b['events']
    for a,b in zip(old['held'],new['held'],strict=True):
        assert a['frames']==b['frames']
    report={}
    for tag in TAGS:
        row=data[tag]
        assert all(r['revision']==rev for r in row['runs']+row['interrupt'])
        contacts=[check_touch(run,True)for run in row['runs']]
        checks=[interruptions(r,tag=='test')for r in row['interrupt']]
        for trial in (contacts,checks):
            assert [r['screen']for r in trial]==[[320,568],[390,844]]
        modes={}
        for hold in row['held']:
            frames=hold['frames']
            assert abs(max(p['z'] for p in frames)+5.925)<1e-7
            assert abs(frames[-1]['z']+8.421)<1e-7
            modes[hold['mode']]=sum(a['zoom']!=b['zoom'] and b['phase']in ('off','on')for a,b in zip(frames,frames[1:]))
        assert modes==dict(keyboard=2,hybrid=2,touch=2)
        for card in row['cards']:
            steps=card['rows']
            assert steps['origin']==steps['restored']
            for stop in ('entry','turn','walk'):
                p=steps[stop]
                assert p['revision']==rev and p['raw']==p['heading']==p['yaw']
        report[tag]=dict(contacts=contacts,held=modes,interrupt=checks)
    baseline=json.loads(gzip.decompress((framing.ROOT/'visits.json.gz').read_bytes()))
    choices=regular=poses=0
    for size,item,reference in zip(framing.SIZES,data['sweep'],baseline,strict=True):
        check_pose(size,item,reference['trial'])
        assert item['revision']==rev
        choices+=sum(len(p['steps'])for p in item['paths'])
        regular+=len(item['regular'])
        poses+=len(item['records'])
    assert (choices,regular,poses)==(272,32,144)
    shots=list(pictures(data))
    for tag in TAGS:
        for item in data[tag]['interrupt']:
            shots.extend(item['shots'].values())
    files={p['file']:p['sha256'] for p in shots}
    assert len(files)==len(shots)==32
    assert all(sha256((folder/k).read_bytes()).hexdigest()==v for k,v in files.items())
    return dict(revision=rev,checks=report,choices=choices,regular=regular,poses=poses,photos=files)


def seal(folder):
    data={tag:dict(read(folder,tag),interrupt=read(folder,tag+'-interrupt'))for tag in TAGS}
    data['sweep']=[read(folder,'public-'+str(w))for w,h in framing.SIZES]
    report=analyse(data,folder)
    ROOT.mkdir(parents=True,exist_ok=True)
    for name in report['photos']:
        shutil.copyfile(folder/name,ROOT/name)
    content=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    report['sha256']=sha256(content).hexdigest()
    (ROOT/'frames.json.gz').write_bytes(content)
    (ROOT/'walk.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def verify():
    report=read(ROOT,'walk')
    raw=(ROOT/'frames.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==report.pop('sha256')
    assert analyse(json.loads(gzip.decompress(raw)),ROOT)==report
    print('Two touch sizes, 32 interruption sequences, 272 choices, 144 poses and 32 pictures verified.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('sweep','seal','verify'))
    parser.add_argument('--folder',type=Path)
    parser.add_argument('--url',default='http://127.0.0.1:7285')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='sweep':
        sweep(args.url,args.folder)
    else:
        if args.action=='seal':
            seal(args.folder)
        verify()
