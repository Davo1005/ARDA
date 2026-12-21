"""Verify Tec-9 and Galil AR reloads in a real two-client Chrome room."""
from argparse import ArgumentParser
import json
from pathlib import Path

import bridle_room as room
from roundtrip_series import save

GUNS={25:('tec-9',15,1030),30:('galil-ar',16,1350)}


def verify(data,root=None):
    """Check wire and render evidence offline, plus both images per trial if supplied."""
    totals=room.verify(data,root,guns=GUNS)
    assert data['travel'] is True
    if not data['reference']:
        for row in data['rows']:
            a=row['actor']
            early,peak=a['travel'],a['mid']
            # The pistol travels diagonally and the rifle drops more steeply.
            # Use the actual seated offset because each sprite crops its own padding.
            full=a['samples'][1]
            seated=next((s for s in full if s[2]==3 and s[1]<=20),None)
            assert seated is not None
            left,down=seated[3]-peak[3],peak[4]-seated[4]
            assert left>0 and peak[3]<early[3]
            if row['slot']==25:
                assert .9*down<left<1.1*down
            else:
                assert .3*down<left<.45*down
            assert any(t>peak[0] and layers==3 and abs(x-seated[3])<=1 and abs(y-seated[4])<=1
                       for t,_,layers,x,y,*_ in full)
    return totals


def compare(before,after):
    first,second=verify(before),verify(after)
    assert before['reference'] and not after['reference']
    assert before['worldRevision']==after['worldRevision']
    for old,new in zip(before['rows'],after['rows'],strict=True):
        for role in ('actor','observer'):
            for key in ('wire','cues'):
                assert old[role][key]==new[role][key]
    return dict(before=first,after=second)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('game',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--reference',action='store_true')
    args=parser.parse_args()
    if not __debug__ or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Enable assertions and choose a separate output folder')
    args.out.mkdir(parents=True,exist_ok=True)
    receipt=json.loads(args.receipt.read_bytes())
    report=room.run(args.game.resolve(),args.out.resolve(),receipt,args.reference,travel=True,guns=GUNS)
    print('Verified',verify(report,args.out))
    save(args.out/'summary.json',report)
