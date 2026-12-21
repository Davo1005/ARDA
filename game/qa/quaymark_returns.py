"""Replay the two scene switches shared with the ferry release."""
from argparse import ArgumentParser
import json
from pathlib import Path
from hashlib import sha256
from seedrise_story import record, check_row, read, write

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quaymark'
OLD=ROOT.parent/'seedrise'


def verify(data):
    version=read(ROOT/'atlas.json')['sectors']['seoul']
    bowls=read(OLD/'story/tour.json')['builds']['after']
    assert len(data['bowls'])==4
    identical=0
    for a,b in zip(bowls,data['bowls'],strict=True):
        check_row(a,True)
        check_row(b,True)
        assert a['revision']==version['before'] and b['revision']==version['after']
        for k in ('mode','width','initial','zoomed','restored','reopened','ordinary'):
            assert a[k]==b[k],k
        for old,new in zip(a['visits'],b['visits'],strict=True):
            pose=old['screen']['pose']
            yaw=new['screen']['pose']['yaw']
            assert abs(pose['yaw']-yaw)<1e-10
            assert dict(old,screen=dict(old['screen'],revision=b['revision'],pose=dict(pose,yaw=yaw)))==new
        for old,new in zip(a['paths'],b['paths'],strict=True):
            assert old['probe']==new['probe'] and old['faces']==new['faces']
        for old,new in zip(a['cards'],b['cards'],strict=True):
            for key in ('file','world','frame','caption','pose','step','zoom','instant','expanded'):
                assert (key in old)==(key in new) and old.get(key)==new.get(key),key
            identical+=int(old['sha256']==new['sha256'])
    saved=read(OLD/'cableway/controls.json')['after']
    assert len(saved)==len(data['cableway'])==6
    for a,b in zip(saved,data['cableway'],strict=True):
        assert a['visits']==b['visits'] and not b['errors']
        assert (a['mode'],a['width'],a['motion'])==(b['mode'],b['width'],b['motion'])
        if b['mode']=='webgl':
            assert b['postcard']==a['postcard']
    print('Checked 108 bowl stops,',identical,'identical cards of 32 and 198 Cableway visits')
    assert identical==32


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=('record','seal','verify'))
    ap.add_argument('--url',default='http://127.0.0.1:5081')
    ap.add_argument('--folder',type=Path,default=Path('.local-check/quaymark-returns'))
    args=ap.parse_args()
    path=ROOT/'returns.json'
    if args.task=='record':
        record(args.url,args.folder/'bowls')
    elif args.task=='seal':
        rows=[]
        for mode in ('webgl','canvas'):
            for width in (320,1120):
                folder=args.folder/'bowls'
                row=read(folder/f'{mode}-{width}.json')
                for c in row['cards']:
                    assert sha256((folder/c['file']).read_bytes()).hexdigest()==c['sha256']
                rows.append(row)
        data=dict(bowls=rows,cableway=read(args.folder/'cableway/controls.json'))
        verify(data)
        write(path,data)
    else:
        verify(read(path))
