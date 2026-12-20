"""Replay the exact Nutfall market rays in each unmodified published scene."""
from collections import Counter
import gzip
import json
from pathlib import Path
from sys import argv
from brassline_edges import COIL, capture, read, sha, sync_playwright, write
from nutfall_slot import ROOT, replay

def source():
    control=read(ROOT/'regression.json')['coil']
    archive=ROOT/'coil.json.gz'
    assert sha(archive)==control['traceSha256']
    return control,json.loads(gzip.decompress(archive.read_bytes()))['traces']


def test(stage,url,out):
    control,traces=source()
    chosen={k:r for k,r in traces.items() if r['group'] in ('direct','gapOffset')}
    data={k:t['native'] for k,t in chosen.items()}
    assert len(data)==508 and all(r['recipient']==r['target'] for r in data.values())
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        reply=browser.new_page().request.get(url.rstrip('/')+'/api/arena?world=tokyo')
        assert reply.ok
        revision=reply.json()['mapRevision']
        contacts=replay(browser,url,revision,data,[])
        print('Opaque intersections before entry',len(contacts),Counter(r['material'] for r in contacts.values()),flush=True)
        if stage=='before':
            assert revision==control['revision']
            body={k:r['body']['visible'] for k,r in traces.items()}
            original={k:r['full']['shotMesh'] for k,r in chosen.items()}
            assert contacts=={k:r for k,r in original.items() if r and r['d']<data[k]['entry']}
        else:
            # Existing capture routes counter/* to the market. Preserve the original keys in the report.
            keys={f'counter/{i}/'+k.split('/',2)[2]:k for i,k in enumerate(traces)}
            samples=dict(rows={key:traces[k]['native'] for key,k in keys.items()},maps={COIL:revision})
            actor=capture(browser,samples,url,COIL,'body')
            assert actor.keys()==keys.keys()
            body={k:actor[key]['visible'] for key,k in keys.items()}
    assert all(min(body[k])>0 for k in chosen)
    write(out,dict(archive=control['traceSha256'],revision=revision,contacts=contacts,body=body))


if __name__=='__main__':
    test(argv[1],argv[2],Path(argv[3]))
