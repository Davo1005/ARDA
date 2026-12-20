"""Check Skythread against Reedtip in active rooms, Rosevault and the 24-world tour."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from sys import argv
import json

from brassline_checks_platform import EXTRA
from brassline_checks import platform_results
from nutfall_checks import delta
from pinion_tour import verify as verify_bird
from claywing_checks import world_checks, fields, native, outcomes, PAIRS, write, local
from claywing_checks import summarise, pursuit, digest, manifest



def tours(root,read):
    progress=read('progress')
    checks=progress['checkpoints']
    assert len(checks)==22 and progress['total']==sum(len(r['states']) for r in checks.values())==98
    assert all(r['states'][-1]['verb']=='Repeat' for r in checks.values())
    result=dict(progress=dict(worlds=len(checks),states=progress['total'],sha256=digest(checks),
                              rosevault=checks['yerevan']))
    for stage in ('before','after'):
        walks=[]
        for sub,control in (('','keyboard'),('portrait/','touch')):
            walk=read(stage+'-walk/'+sub+'walk')
            assert walk['world']=='yerevan' and walk['input']==control and len(walk['stops'])==3
            assert not walk['browserErrors'] and all(walk[k] for k in (
                'hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed'))
            assert walk['scenicDetours'][0]['turnedOnReturn']
            walks.append(walk)
        links=read(stage+'-waymark/waymark')
        assert len(links)==2 and all(run['edges']==20 and not run['errors'] for run in links)
        assert {run['touchEmulation'] for run in links}=={True,False}
        verify_bird(root/(stage+'-pinion'))
        birds=read(stage+'-pinion/tour')
        paths=dict(station=[fields(w,'input','stops','finishClue') for w in walks],
                   thread=[[fields(v,'step','text','camera','choices') for v in r['visits']] for r in links],
                   bird=[[fields(v,'tag','camera') for v in r['visits']] for r in birds],
                   cards=[fields(c,'world','caption','pose') for r in birds for c in r['cards']])
        assert len(paths['cards'])==6
        if stage=='before':
            reference=paths
        else:
            assert paths==reference
        result[stage]=dict(walk=walks,waymark=[fields(r,'width','touchEmulation','edges') for r in links],
            bird=[dict(**fields(r,'width','mode','motion'),visits=len(r['visits']),cards=r['cards']) for r in birds],
            pathSha256=digest(paths))
    return result

def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=world_checks(root,before,after,read)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    photos={f'assets/sector-atlas/24-{view}-now.webp' for view in ('front','crew','machine')}
    assert changes and all(k.startswith('assets/worlds/yerevan/') or k in photos for k in changes), changes
    reference=Path(__file__).resolve().parents[1]/'verification/arda-worlds/reedtip/checks/regression.json'
    prior=json.loads(reference.read_bytes())
    assert digest(old)==prior['client']['after']
    assert report['files']['before']['serverSha256']==prior['files']['after']['serverSha256']
    assert report['routesSha256']==prior['routesSha256'] and all(
        digest(row['visits'])==prior['visitHashByWorld'][row['world']] for row in read('before-nav')['results'])
    assert all(rev[0]==prior['stations']['revisions'][key][1]
               for key,rev in report['stations']['revisions'].items())
    report['baselineReportSha256']=sha256(reference.read_bytes()).hexdigest()
    report['client']=dict(changes=changes,before=digest(old),after=digest(new),changedPhotos=sorted(set(changes)&photos))
    report['tours']=tours(root,read)
    revisions=report['stations']['revisions']['yerevan']
    assert read('pairs')==json.loads(json.dumps(PAIRS|EXTRA))
    rooms={}
    actors=[]
    for side,label,revision in zip(['before','after'],['Reedtip','Skythread'],revisions,strict=True):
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
    assert len(masks['floor'])==102 and len(masks['results'])==528
    report['comparison']=delta(*actors)
    report['comparison']['floorChecks']=len(masks['floor'])+len(platform['floor'])
    assert report['comparison']['counts']['webgl']==4608 and report['comparison']['counts']['canvas']==1536
    report['platform']=platform_results(platform,shots['local'])
    assert all(r.get('arrived',True) for r in motion['visits']+chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuit(chase['runs'])
    assert report['motion']==prior['motion'] and report['chase']==prior['chase']
    assert report['stations']['viewHashes'][0]==prior['stations']['afterSha256']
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
    assert len(samples)==120 and off['counts']['webglBefore']==288 and off['counts']['canvasBefore']==96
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
    trials={k:read(k+'-sky') for k in ('before','after')}
    for stage,rows in trials.items():
        width=1911 if stage=='before' else 1975
        assert set(rows)=={'bitmap','unavailable','rejected'}
        for mode,row in rows.items():
            source='ImageBitmap' if mode=='bitmap' else 'HTMLCanvasElement'
            assert row['sources']==[f'{source}/{width}/724'],row['sources']
            samples=row['hashes']
            assert row['requests']==2 and row['ridges']>0 and row['preparedRidges']==0
            assert samples[2]==samples[4] and samples[0]==samples[5]
    report['sky']=dict(yawDegrees=[0,90,180,-90,-180,360],trials=trials,
        changedIndices={mode:[i for i,(a,b) in enumerate(zip(trials['before'][mode]['hashes'],
            trials['after'][mode]['hashes'],strict=True)) if a!=b] for mode in trials['before']})
    # A retained optional first pass makes the portrait adjustment auditable.
    if (root/'pilot/regression.json').is_file():
        report=json.loads(json.dumps(report))
        pilot=read('pilot/regression')
        assert pilot['stations']['revisions']['yerevan'][1].startswith('6ebb4283891a')
        assert pilot['files']['after']['serverSha256']==report['files']['after']['serverSha256']
        assert pilot['stations']['rosevault'][1]==report['stations']['rosevault'][1]
        assert pilot['tours']['after']['pathSha256']==report['tours']['after']['pathSha256']
        assert pilot['sky']==report['sky']
        shared=('motion','chase','visitsSha256','routesSha256','comparison','platform')
        assert all(pilot[k]==report[k] for k in shared), [k for k in shared if pilot[k]!=report[k]]
        for k in ('shots','masks','offCentre','floorHash'):
            assert pilot['rosevault'][k]==report['rosevault'][k]
        report['pilot']=dict(revision=pilot['stations']['revisions']['yerevan'][1],
            sha256=sha256((root/'pilot/regression.json').read_bytes()).hexdigest(),
            client=pilot['client']['after'],sameChecks=[*shared,'sky','stationViews',
                'storyPoses','shots','masks','offCentre','floorHash'])
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['rosevault']['masks']['groups'])
