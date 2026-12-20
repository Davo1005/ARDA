"""Pair the two Rosevault releases and inspect occupied shots at two Coil Market doors."""
from collections import Counter
from pathlib import Path
from sys import argv
import json

from brassline_checks_platform import EXTRA
from brassline_checks import platform_results
from nutfall_checks_coil import seal
from claywing_checks import world_checks, fields, native, outcomes, PAIRS, write, local
from claywing_checks import summarise, pursuit, digest, manifest



def delta(old,new):
    groups={}
    changes={}
    totals=Counter()
    assert old.keys()==new.keys()
    for key,a in old.items():
        b=new[key]
        assert a.get('config')==b.get('config') and a.get('camera')==b.get('camera')
        counts=groups.setdefault(key.split('/')[0],Counter())
        for mode in ('webgl','canvas'):
            for i,(x,y) in enumerate(zip(a[mode],b[mode],strict=True)):
                assert x.get('fullHash')==y.get('fullHash')
                flags=[mode]
                p,q=x['visible'],y['visible']
                if p:flags.append(mode+'Before')
                if q:flags.append(mode+'After')
                if x!=y:
                    changes.setdefault(key,{})[mode+str(i)]=[p,q]
                    flags.append(mode+'Change')
                    if p>q: flags.append(mode+'Reduced')
                    if p==0<q: flags.append(mode+'Revealed')
                    if q==0<p: flags.append(mode+'Lost')
                counts.update(flags)
                totals.update(flags)
    return dict(beforeSha256=digest(old),afterSha256=digest(new),counts=totals,groups=groups,changes=changes)


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=world_checks(root,before,after,read)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    changed={f'assets/worlds/yerevan/{name}.js{suffix}' for suffix in ('','.br','.gz')
             for name in ('clockmakers-room','clockwork-plans','karas-yard')}
    assert set(changes)==changed,changes
    assert report['files']['before']['plateManifestSha256']==report['files']['after']['plateManifestSha256']
    assert len(set(report['stations']['revisions']['tokyo']))==1
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['yerevan']
    assert read('pairs')==json.loads(json.dumps(PAIRS|EXTRA))
    rooms={}
    actors=[]
    for side,label,revision in zip(['before','after'],['Shutterfin','Nutfall'],revisions,strict=True):
        shots,masks,battles,motion,chase=[read(side+'-'+suffix) for suffix in ('damage','local','rooms','motion','chase')]
        assert shots['mapRevision']==masks['revision']==revision
        assert shots['serverSha256']==battles['serverSha256']==motion['assembly']==chase['assembly']==report['files'][side]['serverSha256']
        assert len(battles['observations'])==4
        rooms[side]=[]
        for row in battles['observations']:
            assert row['MapRevision']==revision and row['deviceUsers']==3 and row['botToBotImpacts']>0
            assert row['elapsedSeconds']>=90 and row['snapshots']>0
            rooms[side].append(fields(row,'mode','sample','elapsedSeconds','snapshots','deviceUsers','botToBotImpacts','firstObservedSeconds'))
        platform=read(side+'-platform')
        assert platform['revision']==revision
        case=native(root,side,label,shots['serverSha256'],revision)
        actors.append(masks['results']|platform['results'])
        data=(case,fields(shots,'local','spawn','offsets'),masks['floor'],motion['visits'],chase['runs'],fields(platform,'floor','results'))
        if side=='before':
            reference=data
        else:
            assert reference==data
    report['coil']=seal(root,before,report['files'])
    assert report['coil']['revision']==report['stations']['revisions']['tokyo'][0]
    assert len(masks['floor'])==102 and len(masks['results'])==528
    report['comparison']=delta(*actors)
    report['comparison']['floorChecks']=len(masks['floor'])+len(platform['floor'])
    assert report['comparison']['counts']['webgl']==4608 and report['comparison']['counts']['canvas']==1536
    report['platform']=platform_results(platform,shots['local'])
    assert all(r.get('arrived',True) for r in motion['visits']+chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuit(chase['runs'])
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==shots['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert len(shots['offsets'])==109 and shots['offsets'][8]==0
    assert len(shots['local'])==116*8*3 and len(shots['spawn'])==1536
    assert all(len(seq)==109 for group in ('local','spawn') for seq in shots[group].values())
    assert Counter(v[8] for v in shots['spawn'].values())=={'.':1512,'3':24}
    assert all(v[8]=='*' for k,v in shots['local'].items() if '/walk/' in k)
    assert Counter(v[8] for v in shots['local'].values())=={'*':1872,'.':912}
    for k,v in shots['local'].items():
        assert shots['local']['wayfinder/'+k.split('/',1)[1]]==v
    case.update(activeRooms=rooms,movingSight=sight,pairs=PAIRS,floorPoints=len(masks['floor']),floorHash=digest(masks['floor']),
                masks=local(masks['results'],shots['local']))
    case['shots']=dict(sha256=digest(data[1]))
    for group in ('local','spawn'):
        rows=shots[group]
        case['shots'][group]=dict(centre=outcomes(v[8] for v in rows.values()),
            all=outcomes(''.join(rows.values())),
            recipientsByPair=Counter({pair:sum(v.count('*') for k,v in rows.items() if '/'.join(k.split('/')[1:3])==pair)
                       for pair in sorted({'/'.join(k.split('/')[1:3]) for k,v in rows.items() if '*' in v})}))
    edges=[read(stage+'-edges') for stage in ('before','after')]
    assert [e['revision'] for e in edges]==revisions
    off=delta(*[e['rows'] for e in edges])
    samples=edges[1]['rows']
    assert len(samples)==120 and off['counts']['webglBefore']==0 and off['counts']['canvasBefore']==1
    angles={}
    for key,row in samples.items():
        name,num,team,stance,idx=key.split('/')
        assert shots['local'][f'wayfinder/{name}/{num}/{team[0]}/{stance}'][int(idx)]=='*'
        assert len(row['webgl'])==3 and len(row['canvas'])==1
        angles[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
    blocked={}
    for key in angles:
        site,num,team,stance,idx=key.split('/')
        pose=f'{site}/{num}'
        source,dest=PAIRS[pose][::1 if team=='amber' else -1]
        indices=[i for i,v in enumerate(shots['local'][f'wayfinder/{pose}/{team[0]}/{stance}']) if v=='*']
        block=dict(observer=source,target=dest,accepted=indices)
        assert blocked.setdefault(pose+'/'+team,block)==block
    assert len(blocked)==10
    case['offCentre']=dict(comparison=off,samples=len(samples), angles=angles, sha256=digest(samples),
        offsets=shots['offsets'],originalBlindDirections=blocked,
        webglVisible=sum(bool(v[0]) for v in angles.values()),softwareVisible=sum(bool(v[1]) for v in angles.values()))
    spawnKeys={k for k,v in shots['spawn'].items() if v[8]!='.'}
    assert {k.split('/')[1] for k in spawnKeys}=={'c1','c5'} and all('/a7/' in k for k in spawnKeys)
    for k,s in shots['local'].items():
        if k.startswith('wayfinder/') and '/'.join(k.split('/')[1:3]) in PAIRS and '7' in s:
            assert k.startswith('wayfinder/walk/approach/a/')
    case['shots']['approach']=outcomes(shots['local']['wayfinder/walk/approach/a/SS'])
    for view in [report['comparison'],off]:
        assert not any(view['counts'][mode+'Reduced'] for mode in ('webgl','canvas'))
    assert case['offCentre']['webglVisible']==case['offCentre']['softwareVisible']==96
    assert all(bool(web)==bool(canvas) for web,canvas in angles.values())
    report['rosevault']=case
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['rosevault']['masks']['groups'])
