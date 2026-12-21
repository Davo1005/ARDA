"""Seal or verify lobby return comparisons."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile

from PIL import Image
from echofoil_draw_lobby import verify as verify_lobby
from foldsignal_draw import ROOT,SCRATCH,SIDES
from foldsignal_draw_views import CASES,write


def read(path):
    return json.loads(path.read_bytes())


def pixel_record(path):
    with Image.open(path)as img:
        return dict(size=list(img.size),sha=sha256(img.convert('RGBA').tobytes()).hexdigest())


def seal(folder):
    ROOT.mkdir(exist_ok=True,parents=True)
    views={}
    for mode,cases in CASES.items():
        for case in cases:
            label=mode+'-'+case
            views[label]={}
            for side in SIDES:
                path=folder/side/(label+'.png')
                row=read(path.with_suffix('.json'))
                assert pixel_record(path)==row['pixels']
                if case=='simple' and mode=='canvas':
                    copyfile(path,ROOT/(side+'-glaze.png'))
                views[label][side]=row
    lobby={mode:read(folder/'after'/(mode+'-lobby.json'))for mode in CASES}
    write(ROOT/'views.json',dict(views=views,lobby=lobby))


def verify():
    data=read(ROOT/'views.json')
    verify_lobby(data['lobby'])
    total=0
    for mode,cases in CASES.items():
        for case in cases:
            before,after=[data['views'][mode+'-'+case][s]for s in SIDES]
            assert before['pixels']==after['pixels']
            width,height=after['pixels']['size']
            total+=width*height
            assert before['events'][0]['camera']==after['events'][0]['camera']
            for side,row in zip(SIDES,(before,after)):
                want=side=='after' and mode=='canvas' and case in ('simple','resize','reopen','grown')
                assert row['mode']==mode and row['focus']=='inspect-lobby' and row['released']
                assert all(not e['open'] and e['key']=='seoul' for e in row['events'])
                assert len(row['transfers'])==(2 if case=='reopen' else 1)
                for i,transfer in enumerate(row['transfers']):
                    assert all(v==(want and i==0)for v in transfer.values())
                assert row['events'][0]['prepared']==want and row['events'][0]['cold']==want
                if case=='simple' and mode=='canvas':
                    assert row['live']==(['data','mesh']if want else []) and not row['switched']
                    assert pixel_record(ROOT/(side+'-glaze.png'))==row['pixels']
    print('Verified',len(data['views']),'views and',total,'matching RGBA pixels')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['seal','verify'])
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
