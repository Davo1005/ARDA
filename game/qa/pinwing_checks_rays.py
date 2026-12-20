"""Recheck the Nutfall camera rays on the two live games, with their respective scene rigs."""
from pathlib import Path
from sys import argv

import brassline_edges as edges
from brassline_edges import COIL, sync_playwright, write
from gatefoil_checks_rays import source
from nutfall_slot import replay


def capture(url,out):
    control,traces=source()
    assert len(traces)==860
    # The diagnostic must select the same rig as the renderer. Older games ignore the extra arg.
    assert edges.JOINTS.count('rigFor(actor)')==1
    edges.JOINTS=edges.JOINTS.replace('rigFor(actor)','rigFor(actor,globalThis.view?.scene?.crewOutfit)')
    with sync_playwright() as p,p.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        reply=browser.new_page().request.get(url.rstrip('/')+'/api/arena?world=tokyo')
        assert reply.ok
        revision=reply.json()['mapRevision']
        selected={k:t['native'] for k,t in traces.items() if t['group'] in ('direct','gapOffset','doorOffset')}
        assert len(selected)==546 and all(r['recipient']==r['target'] for r in selected.values())
        contacts=replay(browser,url,revision,selected,[])
        print('Pre-entry scene contacts',len(contacts),flush=True)
        assert not contacts, list(contacts.items())[:3]

        def samples(keys,part):
            # Brassline routes counter/* keys to Coil. Keep original keys in the saved receipt.
            internal={f'counter/{i}/'+k.split('/',2)[2]:k for i,k in enumerate(keys)}
            data=dict(rows={tag:traces[k]['native'] for tag,k in internal.items()},maps={COIL:revision})
            rows=edges.capture(browser,data,url,COIL,part)
            assert rows.keys()==internal.keys()
            return {k:rows[tag] for tag,k in internal.items()}

        doorway=[k for k,row in traces.items() if row['group']=='doorOffset']
        assert len(doorway)==38
        full=samples(doorway,'full')
        print('Door offsets with equipment',sum(min(r['visible'])>0 for r in full.values()),
              'native centre intersects mesh',sum(bool(r['body']) for r in full.values()),flush=True)
        write(out.with_suffix('.doors.json'),full)
        body=samples(traces,'body')
        print('Body-only door views',sum(min(body[k]['visible'])>0 for k in doorway),flush=True)
        write(out,dict(archive=control['traceSha256'],revision=revision,contacts=contacts,
               body={k:r['visible'] for k,r in body.items()},door={k:body[k] for k in doorway},
               full=full,intersections={k:r['body'] for k,r in body.items() if k in selected}))


if __name__=='__main__':
    capture(argv[1],Path(argv[2]))
