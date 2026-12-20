"""Replay the Cape controls against each Salt Archive publication and its own catalog."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import gzip
import json

import fairlead_smoke
import keelson_trace
import undertow_quay

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/foilmark'


def check(path,stage,release=ROOT):
    sector=json.loads((release/'atlas.json').read_bytes())['sectors']['cape-town']
    original=json.loads((ROOT/'atlas.json').read_bytes())['sectors']['cape-town']
    reports=json.loads((release/'checks/regression.json').read_bytes())
    server=sha256((path/'PrismYard.Server.dll').read_bytes()).hexdigest()
    assert server==reports['assemblies'][stage]
    results={}

    def compare(key,current,prior):
        # Historical recordings have the old shared art revision. Check both
        # revisions independently, then compare the entire native payload.
        assert prior['mapRevision']==original['before']
        assert current==dict(prior,server=server,mapRevision=sector[stage]),key
        payload={k:v for k,v in current.items() if k not in ('mapRevision','server')}
        results[key]=sha256(json.dumps(payload,sort_keys=True).encode()).hexdigest()

    with TemporaryDirectory() as scratch:
        folder=Path(scratch)
        controls={'rail':fairlead_smoke.packed('views/after'),
                  'loft':json.loads(gzip.decompress((ROOT.parent/'undertow/loft/after.json.gz').read_bytes()))}
        for key,reference in controls.items():
            specs=[row['spec'] for row in reference['traces']]
            with patch.object(undertow_quay,'WORK',folder), patch.object(undertow_quay,'clocks',lambda:specs):
                undertow_quay.capture(key,path)
            compare(key,json.loads((folder/f'{key}.json').read_bytes()),reference)
        keelson_trace.capture(path,folder,'repeat')
        for clock in keelson_trace.CLOCKS:
            current=json.loads((folder/f'repeat-{clock}.json').read_bytes())
            compare(str(clock),current,keelson_trace.load(keelson_trace.archive('after',clock)))
    return results


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('before',type=Path)
    ap.add_argument('after',type=Path)
    ap.add_argument('--release',type=Path,default=ROOT,help='Directory with atlas and paired assembly checks')
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    data=check(args.before.resolve(),'before',args.release)
    assert data==check(args.after.resolve(),'after',args.release)
    (args.out or args.release/'controls.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())
    print('Both publications match the four rail turns and seven C5 controls.')
