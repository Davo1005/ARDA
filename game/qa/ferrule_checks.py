"""Aggregate centre and off-axis coverage from the untouched and revised workshop."""
from collections import Counter
import json
from pathlib import Path
from sys import argv

from ferrule_checks_views import GALLERY, select
from goldspoke_checks import paired, fields, digest, write


def read(root,name):
    return json.loads((root/(name+'.json')).read_bytes())


def angles(root,out):
    a,b=[read(root,s+'-angles') for s in ('before','after')]
    assert a.keys()==b.keys() and len(a)==21800
    chosen={}
    counts=Counter()
    cohort={}
    intervals={}
    for key,old in a.items():
        new=b[key]
        assert fields(old,'start','aim','wall','yaw','kind','offsetRad')==fields(
            new,'start','aim','wall','yaw','kind','offsetRad')
        group,index=key.rsplit('/',1)
        copy=old['kind']=='hit' or key in GALLERY
        if old['kind']=='stop':
            if old['mesh']:
                case='retained' if new['mesh'] else 'lost'
            else:
                case='repaired' if new['mesh'] else 'gap'
                if new['mesh']: assert new['mesh']['mesh']=='frostwheel-ferrule',key
                new=dict(new,kind='gap')
                copy=True
        elif old['kind']=='tangent':
            assert int(index) in (17,106)
            case='tangent'
        else:
            assert old['mesh'] is None
            case='obscured' if new['mesh'] else 'clear'
        if copy:
            chosen[key]=new
        counts[case]+=1
        cohort.setdefault(key.split('/')[0],Counter())[case]+=1
        intervals.setdefault(group,[]).append((old['offsetRad'],int(index),case))
    assert counts['retained']+counts['lost']==7807
    assert counts['repaired']+counts['gap']==1001
    assert counts['clear']+counts['obscured']==12892 and counts['tangent']==100
    windows={}
    for key,beats in intervals.items():
        spans=[]
        for angle,i,case in sorted(beats):
            if not spans or spans[-1][0]!=case:
                spans.append([case,0,i,i,angle,angle])
            spans[-1][1]+=1
            spans[-1][3]=i
            spans[-1][5]=angle
        windows[key]=spans
    # Each pair with a reachable rival has one uninterrupted run of hits.
    assert Counter(sum(s[0]=='clear' for s in spans) for spans in windows.values())=={0:52,1:148}
    for k,r in a.items():
        if r['kind']=='stop' and not r['mesh']:
            hits=[(abs(theta-r['offsetRad']),i) for theta,i,case in intervals[k.rsplit('/',1)[0]]
                  if case=='clear']
            if hits:
                near=k.rsplit('/',1)[0]+'/'+str(min(hits)[1])
                assert near in chosen,near
    out.mkdir(parents=True,exist_ok=True)
    print(dict(counts),cohort)
    write(out/'angles.json',chosen)
    write(out/'windows.json',dict(columns=['status','count','firstAim','lastAim','fromRad','toRad'],rows=windows))
    assert counts['lost']==counts['obscured']==counts['gap']==0
    return dict(counts=counts,locations=cohort,hashes=[digest(a),digest(b)],
                firstMeshes=Counter(line['mesh']['mesh'] for line in b.values() if line['mesh']))



def reductions(rows):
    result={}
    for status in sorted({r['status'] for r in rows.values()}):
        samples=[(k,r) for k,r in rows.items() if r['status']==status]
        indices=range(len(samples[0][1]['before']))
        group=dict(size=len(samples),changed=sum(r['before']!=r['after'] for k,r in samples))
        group['losses']=[k for k,r in samples if any(x and not y for x,y in zip(r['before'],r['after']))]
        group['minimum']=[min(r['after'][i] for k,r in samples) for i in indices]
        group['worstFraction']=[min((r['after'][i]/r['before'][i],k) for k,r in samples if r['before'][i]) for i in indices]
        result[status]=group
    return result


def angle_views(root,out):
    angles=read(root,'before-angles')
    probes=select(angles)
    left,right=[read(root,k+'-angles-view') for k in ('before','after')]
    assert len(probes)==439 and GALLERY<=probes.keys()
    for data,stage in zip((left,right),('before','after')):
        assert data['revision']==read(root,stage+'-damage')['mapRevision']
        assert data['equipped'].keys()==probes.keys()==data['body'].keys()
    rows={}
    for key,pose in probes.items():
        status=pose['kind'] if pose['mesh'] or pose['kind']!='stop' else 'gap'
        rows[key]=dict(status=status,before=left['equipped'][key]+left['body'][key],
                       after=right['equipped'][key]+right['body'][key])
    columns=['webgl','webglSmooth','canvas','body','bodySmooth','bodyCanvas']
    summary=reductions(rows)
    write(out/'angle-views.json',dict(columns=columns,rows=rows,summary=summary))
    print('Angle visibility',summary)
    assert not any(g['losses'] for g in summary.values())
    assert min(summary['hit']['minimum'])>0 and min(summary['clear']['minimum'])>0
    return summary


def compare(root,out,report):
    prior=json.loads((Path(__file__).resolve().parents[1]/
        'verification/arda-worlds/spokeguard/checks/regression.json').read_bytes())
    ref=prior['frostwheel']
    revisions=report['stations']['revisions']
    assert revisions['montreal'][0]==prior['stations']['revisions']['montreal'][1]
    for world,name in [('gyumri','sight'),('montreal','frost-sight')]:
        data=read(root,name)
        assert [data['priorRevision'],data['revision']]==revisions[world]
        assert data['serverSha256']==report['files']['after']['serverSha256'] and data['samples']==92160
        assert not any(data[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
        report[name]=data
    cross=read(root,'crossfire')
    assert cross['before']==cross['after']==ref['crossfire']['counts']
    masks,bodies,edges=[],[],[]
    for stage,rev in zip(('before','after'),revisions['montreal'],strict=True):
        room,mask,body,edge=[read(root,stage+'-'+k) for k in ('damage','masks','body','edges')]
        assert room['mapRevision']==mask['revision']==body['revision']==rev
        assert room['serverSha256']==report['files'][stage]['serverSha256']
        assert digest(fields(room,'opening','offsets','local'))==ref['room']['sha256']
        assert len(mask['results'])==472 and len(edge)==len(body['rows'])==200
        masks.append(mask)
        bodies.append(body['rows'])
        edges.append(edge)
    ledgers=dict(maskHashes=[digest(fields(m,'floor','results')) for m in masks],
                 bodyHashes=list(map(digest,bodies)),edgeHashes=list(map(digest,edges)))
    for key,items in ledgers.items():
        assert items[0]==ref[key][1],key
    assert masks[0]['floor']==masks[1]['floor'] and len(masks[0]['floor'])==152
    assert masks[0]['results'].keys()==masks[1]['results'].keys()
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
    shots={}
    for k,e in edges[1].items():
        place,num,side,stance=k.split('/')
        team='amber' if side=='a' else 'cyan'
        actor=f"{place}/{num}/{team}/{stance[0]}"
        i=int(stance[1]=='C')
        hit=room['local'][k][8]=='*'
        assert edges[0][k]['wall']==e['wall']
        assert hit==(e['wall'] is None)==(e['mesh'] is None)
        row=dict(status='clear' if hit else 'blocked')
        for stage,mask,body in zip(('before','after'),masks,bodies,strict=True):
            p=mask['results'][actor]
            web=p['webgl'][3*i:3*i+3]
            assert len({s['visibleHash'] for s in web})==1
            assert len(set(body[k]['ordinary']))==len(set(body[k]['smooth']))==1
            row[stage]=[web[0]['visible'],p['canvas'][i]['visible'],body[k]['ordinary'][0],
                        body[k]['smooth'][0],body[k]['canvas']]
        shots[k]=row
    detail=reductions(shots)
    write(out/'centres.json',dict(columns=['webgl480','canvas480','body360','body360Smooth','bodyCanvas360'],
                                  rows=shots,summary=detail))
    print('Centre visibility',detail)
    assert detail['clear']['size']==128 and detail['blocked']['size']==72
    assert not any(g['losses'] for g in detail.values())
    assert min(detail['clear']['minimum'])>0
    return dict(room=ref['room'],crossfire=ref['crossfire'],centres=detail,angleViews=angle_views(root,out),
                masks=full,poses=472,sites=152,ticks=ref['ticks'],**ledgers)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Enable Python assertions')
    if argv[1]=='--views':
        angle_views(Path(argv[2]),Path(argv[3]))
    elif argv[1]=='--angles':
        angles(Path(argv[2]),Path(argv[3]))
    else:
        root,before,after,out=map(Path,argv[1:])
        report=paired(root,before,after,{'montreal'})
        report['angles']=angles(root,out)
        report['workshop']=compare(root,out,report)
        write(out/'regression.json',report)
