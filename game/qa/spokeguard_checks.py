"""Recheck the prior Goldspoke fixtures and isolate the two repaired workshop edges."""
from collections import Counter
import json
from pathlib import Path
from sys import argv

from frontline_render_check import write
from goldspoke_checks import paired, digest, fields
from goldspoke_checks_masks import PAIRS, TICKS


def compare(root, output, report):
    def read(stem):
        return json.loads((root/(stem+'.json')).read_bytes())

    old=json.loads((Path(__file__).resolve().parents[1]/
        'verification/arda-worlds/goldspoke/checks/regression.json').read_bytes())
    reference=old['frostwheel']
    revisions=report['stations']['revisions']
    assert revisions['montreal'][0]==old['stations']['revisions']['montreal'][1]
    for world,name in [('gyumri','sight'),('montreal','frost-sight')]:
        data=read(name)
        assert [data['priorRevision'],data['revision']]==revisions[world]
        assert data['serverSha256']==report['files']['after']['serverSha256'] and data['samples']==92160
        assert not any(data[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
        report[name]=data
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    edges,masks,bodies=[],[],[]
    for stage,rev in zip(('before','after'),revisions['montreal'],strict=True):
        room,mask,body,edge=[read(stage+'-'+k) for k in ('damage','masks','body','edges')]
        assert room['mapRevision']==mask['revision']==body['revision']==rev
        assert room['serverSha256']==report['files'][stage]['serverSha256']
        assert digest(fields(room,'opening','offsets','local'))==reference['room']['sha256']
        assert len(mask['results'])==4*(len(PAIRS)+sum(map(len,TICKS.values())))==472
        assert len(body['rows'])==len(edge)==200
        edges.append(edge)
        masks.append(mask)
        bodies.append(body['rows'])
    crossfire=read('crossfire')
    assert crossfire['before']==crossfire['after']==reference['crossfire']['counts']
    assert digest(edges[0])==reference['workshop']['sha256']
    assert digest(fields(masks[0],'floor','results'))==reference['masks']['sha256']
    assert masks[0]['floor']==masks[1]['floor'] and len(masks[0]['floor'])==152
    assert masks[0]['results'].keys()==masks[1]['results'].keys()
    # No mask change outside the stand and bench, including the moving opponents.
    full=Counter()
    for k,r in masks[0]['results'].items():
        v=masks[1]['results'][k]
        assert r['config']==v['config']
        if k.split('/')[0] not in ('stand','bench'):
            assert r==v,k
        for api,count in (('webgl',6),('canvas',2)):
            assert len(r[api])==len(v[api])==count
            for x,y in zip(r[api],v[api],strict=True):
                assert bool(x['visible'])==bool(y['visible']),k
                if api=='webgl':
                    assert x['fullHash']==y['fullHash'] and x['silhouette']==y['silhouette']
                full[api+'Changed']+=int(x!=y)
                full[api]+=1
    snapshots={}
    totals=Counter()
    for key,line in edges[1].items():
        place,num,side,stance=key.split('/')
        team='amber' if side=='a' else 'cyan'
        target=f"{place}/{num}/{team}/{stance[0]}"
        i=int(stance[1]=='C')
        a,b=edges[0][key],line
        assert a['wall']==b['wall']
        hit=room['local'][key][8]=='*'
        assert hit==(b['wall'] is None)==(b['mesh'] is None),key
        status='clear' if hit else 'backed' if a['mesh'] else 'repaired'
        totals[status]+=1
        if status=='repaired':
            assert b['mesh']['mesh']=='frostwheel-apron'
            assert a['wall']==reference['workshop']['gaps'][key]['point']
        row=dict(status=status,point=b['wall'],first=b['mesh'])
        for stage,mask,body in zip(('before','after'),masks,bodies,strict=True):
            equipped=mask['results'][target]
            alpha=equipped['webgl'][3*i:3*i+3]
            assert len({s['visibleHash'] for s in alpha})==1
            propFree=body[key]
            assert len(set(propFree['ordinary']))==len(set(propFree['smooth']))==1
            counts=[alpha[0]['visible'],equipped['canvas'][i]['visible'],
                    propFree['ordinary'][0],propFree['smooth'][0],propFree['canvas']]
            assert min(counts)>0,(stage,key)
            row[stage]=counts
        if hit:
            totals['clearEquippedChanged']+=int(row['before'][:2]!=row['after'][:2])
            totals['clearBodiesChanged']+=int(row['before'][2:]!=row['after'][2:])
        snapshots[key]=row
    assert totals['clear']==128 and totals['backed']==30 and totals['repaired']==42
    assert full['webgl']==2832 and full['canvas']==944
    clear=[r for r in snapshots.values() if r['status']=='clear']
    minima=[min(r['after'][i] for r in clear) for i in range(5)]
    write(output/'workshop.json',dict(columns=['webgl480','canvas480','body360','body360Smooth','bodyCanvas360'],
                                      rows=snapshots))
    return dict(room=reference['room'],centres=reference['centres'],crossfire=reference['crossfire'],
                masks=full,poses=472,sites=152,ticks=reference['masks']['ticks'],
                workshop=dict(**totals,minimumClear=minima,first=Counter(e['mesh']['mesh'] for e in
                    edges[1].values() if e['mesh']),occupiedBodies=200),
                maskHashes=[digest(fields(m,'floor','results')) for m in masks],
                bodyHashes=list(map(digest,bodies)),edgeHashes=list(map(digest,edges)))


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    root,before,after,out=map(Path,argv[1:])
    report=paired(root,before,after,{'montreal'})
    out.mkdir(parents=True,exist_ok=True)
    report['frostwheel']=compare(root,out,report)
    write(out/'regression.json',report)
    print(report['frostwheel']['masks'],report['frostwheel']['workshop'])
