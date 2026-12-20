"""Generate the offline Drydock frames and exact weather-pixel masks."""
import argparse
import json

from drydock_views import OUT, ENGINES, SIDES, VIEWS, TICKS


def payload():
    log=json.loads((OUT/'comparison.json').read_bytes())
    images={}
    examples={}
    for key in VIEWS:
        for mode in ENGINES:
            rows=examples[mode+'-'+key]=[]
            for tick in TICKS:
                pair=log['rows'][f'{mode}-{key}-{tick}']
                meta=log['shots'][f'{key}-{tick}']
                row=dict(t=tick,ms=meta['timeMs'],diff=pair['diff']['pixels'])
                for side in SIDES:
                    r=pair[side]
                    row[side]=r['file']
                    pixels=images.setdefault(r['file'],r['mask'])
                    assert pixels==r['mask']
                rows.append(row)
    data=dict(masks=images,cases=examples)
    return 'const weather = '+json.dumps(data,separators=(',',':'))+';\n'


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--verify',action='store_true')
    dest=OUT.parent/'frames.js'
    out=payload().encode()
    if ap.parse_args().verify:
        assert dest.read_bytes()==out
    else:
        dest.write_bytes(out)
    print('All camera clocks and mask indices matched.')
