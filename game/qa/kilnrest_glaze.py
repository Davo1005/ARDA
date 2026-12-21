"""Check both publications against the fixed Claylight tray and release probes."""
from argparse import ArgumentParser
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/kilnrest'
TAGS=('before','after')


def read(path):
    return json.loads(path.read_bytes())


def assemble(directory):
    results={}
    for key in ('','-webgl','-canvas','-software'):
        a,b=[read(directory/(side+key+'.json')) for side in TAGS]
        assert a==b,key
        results[key[1:] or 'geometry']=a
    return results


def verify(data):
    from claylight_glaze import digest,verify as verify_reference
    ref=read(ROOT.parent/'claylight/glaze/checks.json')
    verify_reference(ref)
    expected=ref['after']
    geo=data['geometry']
    sw=data['software']
    assert not sw['errors'] and not geo['errors']
    assert geo['revision']==sw['revision']==expected['revision']
    assert geo['checks']==ref['geometry'] and sw['checks']==[geo['checks']]*2
    assert len(geo['photos'])==152 and digest(geo['photos'])==ref['poseFilesSha256']
    assert sw['mask']==expected['lighting']
    assert sw['invalidated']==geo['cleared']==expected['cleared']
    assert sw['expiredReferencesPerVisit']==expected['expiredPerVisit']
    assert sw['firstPreparationReused']==[None,None]+[[True]*4]*3+[None,None]+[[True]*4]*3
    assert sw['firstCanvasSha256']==ref['canvasFirstFrameSha256']
    assert sw['rgbSha256']==ref['canvasRgbSha256'] and sw['poseCount']==125
    assert len(geo['resources'])==5
    for row in geo['resources'][:4]:
        assert row['tiles']==12 and row['maskBytes']==8136 and not any(row['counts'].values())
    for mode in ('canvas','webgl'):
        test=data[mode]
        assert not test['errors'] and test['recovery'] and len(test['visits'])==4
        for i,v in enumerate(test['visits']):
            assert v['maskBytes']==8136 and v['revision']==expected['revision']
            if mode=='webgl':
                assert test['oldHandlesInvalid']
                initial=expected['gpu']['initialBindingBytes']
                joined=expected['gpu']['joinedBindingBytes']
                assert v['initial']['storage']==v['closed']['storage']==initial and not v['initial']['uploads']
                assert v['joined']['storage']==v['joined']['uploads']==joined
                assert v['closed' if i%2 else 'grown']['uploads']==initial


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('task',choices=['capture','compare','verify'])
    ap.add_argument('--scratch',type=Path,default=Path('.local-check/kilnrest-trays'))
    ap.add_argument('--before',default='http://127.0.0.1:5081')
    ap.add_argument('--after',default='http://127.0.0.1:7303')
    args=ap.parse_args()
    path=ROOT/'trays.json'
    if args.task=='capture':
        from claylight_glaze import capture
        for stage in TAGS:
            capture(getattr(args,stage),args.scratch,stage)
    if args.task!='verify':
        data=assemble(args.scratch)
        verify(data)
        path.write_bytes((json.dumps(data,indent=2)+'\n').encode())
    verify(read(path))
    print('152 reference views, 125 Canvas draws, GPU bindings and released meshes verified.')
