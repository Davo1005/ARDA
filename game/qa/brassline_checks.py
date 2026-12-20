"""Compare published platform decoration against the Claywing release."""
from collections import Counter
from pathlib import Path
from sys import argv
import json

from brassline_checks_platform import EXTRA, ORIGINAL, INLAY, FLOOR
from claywing_checks import world_checks, fields, native, outcomes, PAIRS, write, local
from claywing_checks import summarise, pursuit, digest, manifest


def platform_results(platform,hits):
    sections={}
    lines={}
    rows=platform['results']
    assert len(rows)==4*(len(EXTRA)+len(INLAY)+len(ORIGINAL))
    assert len(platform['floor'])==501
    for key,item in rows.items():
        zone,idx,team,stance=key.split('/')
        name=f'{zone}/{idx}'
        totals=sections.setdefault(zone,Counter())
        assert len(item['webgl'])==6 and len(item['canvas'])==2
        for mode in ('webgl','canvas'):
            totals[mode]+=len(item[mode])
            totals[mode+'Visible']+=sum(v['visible']>0 for v in item[mode])
        if name not in EXTRA:
            continue
        for i,low in enumerate('SC'):
            native=hits[f'wayfinder/{name}/{team[0]}/{stance}{low}']
            result=native[8]
            totals['direct' if result=='*' else 'blocked']+=1
            web=[r['visible'] for r in item['webgl'][3*i:3*i+3]]
            cpu=item['canvas'][i]['visible']
            if '*' in native:
                assert min(web)>0 and cpu>0,key
            assert result in ('*','.')
            if zone=='lane' and int(idx) in (8,9):
                assert result==('*' if idx=='8' else '.')
            lines[f'{key}{low}']=dict(centre=result,acceptedHits=native.count('*'),webgl=web[0],software=cpu)
    sampled=[v for k,v in hits.items() if '/'.join(k.split('/')[1:3]) in EXTRA]
    assert len(sampled)==32*8*3
    return dict(groups=sections,locations=EXTRA|ORIGINAL|INLAY,pairedDepthSha256=digest(rows),
                floorCount=len(platform['floor']),inlayGridPoints=len(FLOOR),floorSha256=digest(platform['floor']),
                firstHit=outcomes(r[8] for r in sampled),allAngles=outcomes(''.join(sampled)),lines=lines)


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=world_checks(root,before,after,read)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    modules={f'assets/worlds/yerevan/{name}.js{suffix}' for suffix in ('','.br','.gz')
             for name in ('platform-inlay','waymark')}
    assert set(changes)==modules,changes
    assert report['files']['before']['plateManifestSha256']==report['files']['after']['plateManifestSha256']
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['yerevan']
    assert read('pairs')==json.loads(json.dumps(PAIRS|EXTRA))
    rooms={}
    for side,label,revision in zip(['before','after'],['Claywing','Brassline'],revisions,strict=True):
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
        data=(case,fields(shots,'local','spawn','offsets'),fields(masks,'results','floor'),motion['visits'],chase['runs'],fields(platform,'floor','results'))
        if side=='before':
            reference=data
        else:
            assert reference==data
    assert read('contact-rows')=={}
    assert len(masks['floor'])==102 and len(masks['results'])==528
    report['comparison']=dict(webgl=sum(len(v['webgl']) for table in (masks,platform) for v in table['results'].values()),
        software=sum(len(v['canvas']) for table in (masks,platform) for v in table['results'].values()),
        floorChecks=len(masks['floor'])+len(platform['floor']), maskChanges=0)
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
    samples=edges[0]['rows']
    assert samples==edges[1]['rows'] and len(samples)==120
    angles={}
    for key,row in samples.items():
        name,num,team,stance,idx=key.split('/')
        assert shots['local'][f'wayfinder/{name}/{num}/{team[0]}/{stance}'][int(idx)]=='*'
        assert len(row['webgl'])==3 and len(row['canvas'])==1
        angles[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
    assert sum(v[0] for v in angles.values())==0 and sum(v[1] for v in angles.values())==1
    blocked={}
    for key in angles:
        site,num,team,stance,idx=key.split('/')
        pose=f'{site}/{num}'
        source,dest=PAIRS[pose][::1 if team=='amber' else -1]
        indices=[i for i,v in enumerate(shots['local'][f'wayfinder/{pose}/{team[0]}/{stance}']) if v=='*']
        block=dict(observer=source,target=dest,accepted=indices)
        assert blocked.setdefault(pose+'/'+team,block)==block
    assert len(blocked)==10
    case['offCentre']=dict(samples=len(samples), angles=angles, sha256=digest(samples),
        offsets=shots['offsets'],blindDirections=blocked,
        webglVisible=sum(bool(v[0]) for v in angles.values()),softwareVisible=sum(bool(v[1]) for v in angles.values()))
    spawnKeys={k for k,v in shots['spawn'].items() if v[8]!='.'}
    assert {k.split('/')[1] for k in spawnKeys}=={'c1','c5'} and all('/a7/' in k for k in spawnKeys)
    for k,s in shots['local'].items():
        if k.startswith('wayfinder/') and '/'.join(k.split('/')[1:3]) in PAIRS and '7' in s:
            assert k.startswith('wayfinder/walk/approach/a/')
    case['shots']['approach']=outcomes(shots['local']['wayfinder/walk/approach/a/SS'])
    report['rosevault']=case
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['rosevault']['masks']['groups'])
