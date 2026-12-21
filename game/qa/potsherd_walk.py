"""Verify second-touch releases and the private Water tug camera."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import gzip
import json
import math
import shutil

import cobaltshift_frames as framing
from dewlace_turn import check_pose
from waxmark_walk import ROOT as PRIOR

ROOT=PRIOR.parents[1]/'potsherd/walk'


def read(folder,key):
    return json.loads((folder/(key+'.json')).read_bytes())


def sweep(url,folder):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in framing.SIZES:
            row=framing.capture(browser,url,size,True,folder,route_scripts=False)
            (folder/f'public-{size[0]}.json').write_bytes(json.dumps(row).encode())


def check_touch(row,modified):
    frames=row['frames']
    assert not row['errors']
    phases={key:[r for r in frames if r['phase']==key]for key in dict.fromkeys(r['phase']for r in frames)}
    events=row['events']
    assert all(e['trusted'] for e in events if e['type']!='click')
    initial='1111100000000' if modified else '1'*12
    returning='0000011111111' if modified else '1'*12
    expected=dict(release=initial,**{'return':returning},cancel='1'*12,drag='1'*12,
                  pinchIn='110000',pinchOut='111111',reverse1='000',reverse2='111',
                  slow1='000',slow2='111',rest='1'*16)
    assert list(phases)==list(expected)
    assert {k:''.join(str(int(r['zoom']))for r in v)for k,v in phases.items()}==expected
    for phase in ('release','return'):
        contacts=[e for e in events if e['phase']==phase and e['type']=='touchend']
        assert [(t['changed'],t['count']) for t in contacts]==[([2],1),([1],0)]
        assert contacts[0]['id']=='inspect-magnify'
        assert sum(t['type']=='click'and t.get('id')=='inspect-magnify'and t['phase']==phase for t in events)==int(modified)
        v=phases[phase]
        if modified:
            assert v[4]['body']==v[5]['body'] and abs(v[4]['eye']-v[5]['eye'])<1e-7
            assert abs(abs(v[6]['z']-v[5]['z'])-.096)<1e-7
    assert any(t['type']=='touchcancel'and t['phase']=='cancel' for t in events)
    assert any(t['type']=='touchmove'and t['phase']=='drag' for t in events)
    assert not any(t['type']=='click' for t in events if t['phase'] in ('cancel','drag'))
    assert all(r['body']['yaw']==r['heading']==r['yaw']==0 and r['compass']=='Facing N'for r in frames)
    assert all(r['body']['x']==r['x']==-3.529 and r['body']['z']==r['z']for r in frames)
    for key,z in [('release',-7.03),('return',-7.99),('cancel',-7.51),('drag',-8.47),('rest',-8.47)]:
        assert abs(phases[key][-1]['z']-z)<1e-7
    for key in ('slow1','slow2'):
        assert phases[key][1]['body']['dt']==.096
    assert abs(frames[-1]['eye']-1.10968)<1e-6
    switches=[i for i in range(1,len(frames))if frames[i]['zoom']!=frames[i-1]['zoom']]
    assert len(switches)==(8 if modified else 6)
    assert all(abs(frames[i]['eye']-frames[i-1]['eye'])<1e-7 for i in switches)
    return dict(screen=row['viewport'],frames=len(frames),secondFinger=int(modified)*2,
                pinch=2,reverse=2,slow=2,unwanted=0,settledMm=round(1000*frames[-1]['eye'],2))


def pictures(data):
    for tag in ('prior','test'):
        for row in data[tag]['runs']:
            yield from row['shots'].values()
        for item in data[tag]['cards']:
            for row in item['rows'].values():
                if 'postcard' in row:
                    yield row['postcard']
    for sweep_row in data['sweep']:
        for row in sweep_row['records']:
            if 'photo' in row:
                yield dict(file=row['photo'],sha256=row['sha256'])


def analyse(data,base):
    report={}
    revision=read(PRIOR,'walk')['revision']
    for tag in ('prior','test'):
        row=data[tag]
        assert all(r['revision']==revision for r in row['runs'])
        checks=[check_touch(run,tag=='test')for run in row['runs']]
        assert [item['screen']for item in checks]==[[320,568],[390,844]]
        modes={}
        for held in row['held']:
            frames=held['frames']
            assert min(r['z']for r in frames)>-8.422
            assert abs(max(r['z']for r in frames)+5.925)<1e-7
            assert abs(frames[-1]['z']+8.421)<1e-7
            assert all(abs(r['yaw']-.026)<1e-7 for r in frames if r['phase']=='bearing')
            changes=[r for a,r in zip(frames,frames[1:])if a['zoom']!=r['zoom']and r['phase']in ('off','on')]
            modes[held['mode']]=len(changes)
        assert modes==dict(keyboard=2,hybrid=2,touch=2 if tag=='test'else 0)
        for visit in row['cards']:
            steps=visit['rows']
            assert steps['origin']==steps['restored']
            for key in ('entry','turn','walk'):
                step=steps[key]
                assert step['revision']==revision
                assert step['raw']==step['heading']==step['yaw']
                assert step['postcard']['size'][0]>0
        report[tag]=dict(contacts=checks,held=modes,frames=sum(len(r['frames'])for r in row['held']))
    assert {k for k,v in data['test']['scripts'].items()if v!=data['prior']['scripts'][k]}=={'client.js'}
    for old,new in zip(data['prior']['runs'],data['test']['runs'],strict=True):
        # Switching zoom makes an additional redraw of the same physical frame.
        physical=[r['body']for i,r in enumerate(new['frames'])if i not in (5,18)]
        assert physical==[r['body']for r in old['frames']]
    reference=json.loads(gzip.decompress((framing.ROOT/'visits.json.gz').read_bytes()))
    choices=regular=poses=0
    for size,visit,saved in zip(framing.SIZES,data['sweep'],reference,strict=True):
        check_pose(size,visit,saved['trial'])
        assert visit['revision']==revision
        choices+=sum(len(p['steps'])for p in visit['paths'])
        regular+=len(visit['regular'])
        poses+=len(visit['records'])
    assert (choices,regular,poses)==(272,32,144)
    shots=list(pictures(data))
    for item in shots:
        assert sha256((base/item['file']).read_bytes()).hexdigest()==item['sha256']
    return dict(revision=revision,checks=report,choices=choices,regular=regular,poses=poses,photos=len(shots))


def seal(folder):
    data={tag:read(folder,tag)for tag in ('prior','test')}
    data['sweep']=[read(folder,'public-'+str(w))for w,h in framing.SIZES]
    report=analyse(data,folder)
    ROOT.mkdir(parents=True,exist_ok=True)
    for item in pictures(data):
        shutil.copyfile(folder/item['file'],ROOT/item['file'])
    raw=gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0)
    (ROOT/'frames.json.gz').write_bytes(raw)
    report['sha256']=sha256(raw).hexdigest()
    (ROOT/'walk.json').write_bytes((json.dumps(report,indent=2)+'\n').encode())


def verify():
    report=read(ROOT,'walk')
    raw=(ROOT/'frames.json.gz').read_bytes()
    assert sha256(raw).hexdigest()==report.pop('sha256')
    assert analyse(json.loads(gzip.decompress(raw)),ROOT)==report
    print('Two portrait sizes, 272 choices, 144 poses, 32 controls and 12 postcards verified.')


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
