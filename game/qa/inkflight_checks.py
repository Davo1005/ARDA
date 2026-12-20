"""Pair Leafpress with Inkflight, keeping Coil Market firing poses and 16 courier circuits."""
from collections import Counter
from pathlib import Path
import sys
import json

from frontline_render_check import write
from goldspoke_checks import paired
from goldfold_checks_local import PAIRS
from inkflight_checks_workshop import PAIRS as WORKSHOP
from shutterfin_checks_side import PROBES
from inkferry_checks import outcomes
from moonwake_regression import digest,fields
from rimshift_checks import summarise as pursuits
from wheeltrack_checks import manifest,summarise
sys.path.insert(0,str(Path(__file__).resolve().parent/'ParallaxArrivals'))
from coil_navigation import publication


from shutterfin_checks import compare_masks, offset_views, local
from gatefoil_checks_rays import source


def trim(first,last,revisions,hits,aims):
    control,traces=source()
    assert first['archive']==last['archive']==control['traceSha256']
    assert [first['revision'],last['revision']]==revisions
    assert first['body'].keys()==last['body'].keys()==traces.keys()
    groups={}
    matched=set()
    for key,row in traces.items():
        group=row['group']
        site,i,target,stance,tick,j=key.split('/')
        native=row['native']
        received=native['target']==native['recipient']
        if tick=='0':
            table=hits[f'wayfinder/{site}/{i}/{target[0]}/{stance}']
            assert (table[int(j)]=='*')==received,key
        a,b=first['body'][key],last['body'][key]
        assert a==b,key
        summary=groups.setdefault(group,Counter())
        summary['poses']+=1
        summary['nativeHits']+=int(received)
        for mode,u,v in zip(('webgl','software'),a,b,strict=True):
            summary[mode+'VisibleBefore']+=int(u>0)
            summary[mode+'VisibleAfter']+=int(v>0)
            summary[mode+'Changed']+=int(u!=v)
            summary[mode+'Gain']+=max(0,v-u)
            summary[mode+'Loss']+=max(0,u-v)
            summary[mode+'Disappeared']+=int(u>0==v)
        if group in ('direct','gapOffset'):
            assert received and min(a+b)>0,key
            if group=='gapOffset':
                matched.add('/'.join([site,i,target,stance,j]))
    assert len(traces)==860
    assert all(group[mode+'Loss']==0 for group in groups.values() for mode in ('webgl','software'))
    assert all(groups['direct'][mode+'Changed']==0 for mode in ('webgl','software'))
    assert groups['direct']['poses']==400 and groups['gapOffset']['poses']==108
    assert matched==set(aims['samples']) and len(matched)==108
    assert not first['contacts'] and not last['contacts']
    return dict(archiveSha256=first['archive'],groups=groups,
                beforeCount=len(first['contacts']),afterCount=len(last['contacts']),
                beforeBodySha256=digest(first['body']),afterBodySha256=digest(last['body']),
                changedBody={k:[v,last['body'][k]] for k,v in first['body'].items() if v!=last['body'][k]})


def workshop(read,revisions,runs):
    assert read('workshop')==json.loads(json.dumps(WORKSHOP))
    results=[]
    for index,stage in enumerate(('before','after')):
        shots=read(stage+'-print')
        scene=read(stage+'-workshop')
        assert shots['mapRevision']==scene['revision']==revisions[index]
        assert shots['serverSha256']==runs[index]['serverSha256']
        assert len(shots['local'])==len(WORKSHOP)*24 and len(scene['results'])==len(WORKSHOP)*4
        assert fields(shots,'spawn','offsets')==fields(read(stage+'-damage'),'spawn','offsets')
        assert all(len(v)==109 for v in shots['local'].values())
        results.append(scene['results'])
        data=scene['floor'],shots['local']
        if not index:
            prior=data
        else:
            assert prior==data
    masks=compare_masks(*results,shots['local'])
    assert masks['beforeSha256']==masks['afterSha256']
    rows=shots['local']
    assert len(rows)==24*24
    assert Counter(v[8] for v in rows.values())=={'*':432,'.':144}
    for key,r in results[1].items():
        group,i,team,stance=key.split('/')
        for j,low in enumerate('SC'):
            direct=rows[f'wayfinder/{group}/{i}/{team[0]}/{stance}{low}'][8]=='*'
            for mask in [*r['webgl'][3*j:3*j+3],r['canvas'][j]]:
                assert (mask['visible']>0)==direct,key
    return dict(pairs=WORKSHOP,masks=masks,shotsSha256=digest(rows),floorCount=len(data[0]),
                floorSha256=digest(data[0]),centre=outcomes(v[8] for v in rows.values()),
                all=outcomes(''.join(rows.values())))


def walk(root):
    walks={}
    feet={}
    mail=[]
    for stage in ('before','after'):
        feet[stage]={}
        tour=json.loads((root/f'{stage}-mail/waxwing.json').read_bytes())
        assert {row['touchEmulation'] for row in tour}=={True,False}
        assert all(len(row['visits'])==43 and not row['errors'] for row in tour)
        mail.append([dict(width=row['width'],height=row['height'],touch=row['touchEmulation'],
                          visits=[{k:v for k,v in visit.items() if k!='sceneHeight'} for visit in row['visits']])
                     for row in tour])
        for file,device in (('walk','keyboard'),('portrait/walk','touch')):
            row=json.loads((root/f'{stage}-walk/{file}.json').read_bytes())
            assert row['world']=='tokyo' and row['input']==device and not row['browserErrors']
            assert len(row['stops'])==3 and all(row[k] for k in (
                'hiddenAndReopened','resumedFromFirstStop','restoredLegacyYerevanCheckpoint','reloadedCompleted','replayed'))
            feet[stage][device]=row['feet']
            selection=fields(row,'input','stops','finishClue','hiddenAndReopened','resumedFromFirstStop',
                             'restoredLegacyYerevanCheckpoint','reloadedCompleted','replayed')
            assert walks.setdefault(device,selection)==selection
    assert mail[0]==mail[1]
    return dict(controls=walks,feet=feet,courier=[dict(width=r['width'],height=r['height'],touch=r['touch'],
                  steps=[v['step'] for v in r['visits']],sha256=digest(r['visits'])) for r in mail[1]])


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=paired(root,before,after,{'tokyo'})
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    allowed={'assets/worlds/tokyo/inkflight.js','assets/worlds/tokyo/market-district-art.js'}
    assert allowed <= set(changes) <= {name+ext for name in allowed for ext in ('','.br','.gz')},changes
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['tokyo']
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    runs=[]
    result=[]
    assert read("sides")==json.loads(json.dumps(PROBES))
    for side,label,folder,revision in zip(['before','after'],['Leafpress','Inkflight'],[before,after],revisions,strict=True):
        build,coil=publication(root/'native/sealed',side,label,folder)
        shots,masks,shelter,motion,chase=[read(side+'-'+suffix) for suffix in ('damage','local','shelter','motion','chase')]
        assert shots['mapRevision']==masks['revision']==shelter['revision']==revision==build['revision']
        assert shots['serverSha256']==shelter['serverSha256']==motion['assembly']==chase['assembly']==build['serverSha256']==report['files'][side]['serverSha256']
        runs.append(build)
        sideRows=read(side+'-side')
        sideShots=read(side+'-shots')
        assert len(sideRows['results'])==4*len(PROBES) and len(sideShots['local'])==24*len(PROBES)
        assert sideRows['revision']==sideShots['mapRevision']==revision
        assert sideShots['serverSha256']==build['serverSha256']
        assert fields(sideShots,'offsets','spawn')==fields(shots,'offsets','spawn')
        result.append(masks['results']|sideRows['results'])
        data=(coil,fields(shots,'local','spawn','offsets'),(masks['floor'],sideRows['floor'],sideShots['local']),
              fields(shelter,'motion','shelters'),motion['visits'],chase['runs'])
        if side=='before':
            reference=data
        else:
            assert reference==data
    assert all(r.get('arrived',True) for r in motion['visits']+chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuits(chase['runs'])
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions and sight['samples']==92160
    assert sight['serverSha256']==runs[1]['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    assert len(shots['offsets'])==109 and shots['offsets'][8]==0
    assert len(shots['local'])==68*8*3 and len(shots['spawn'])==1536
    assert all(len(seq)==109 for group in ('local','spawn') for seq in shots[group].values())
    assert all(v[8]=='.' for v in shots['spawn'].values())
    assert all(v=='.'*109 for k,v in shots['local'].items() if '/counter/' in k)
    for k,v in shots['local'].items():
        assert shots['local']['wayfinder/'+k.split('/',1)[1]]==v
    coil.update(publications=runs,movingSight=sight,approaches=digest(data[3]),
                motion=len(shelter['motion']),shelters=len(shelter['shelters']),
                pairs=PAIRS,floorPoints=len(masks['floor']),floorHash=digest(masks['floor']),
                masks=local(masks['results'],shots['local']))
    coil['shots']=dict(sha256=digest(data[1]))
    for group in ('local','spawn'):
        rows=shots[group]
        coil['shots'][group]=dict(centre=outcomes(v[8] for v in rows.values()),
            all=outcomes(''.join(rows.values())),
            recipientsByPair=Counter({pair:sum(v.count('*') for k,v in rows.items() if '/'.join(k.split('/')[1:3])==pair)
                       for pair in sorted({'/'.join(k.split('/')[1:3]) for k,v in rows.items() if '*' in v})}))
    added=sideShots['local']
    assert all(added['wayfinder/'+k.split('/',1)[1]]==s for k,s in added.items())
    assert all(len(s)==109 for s in added.values())
    coil['sideShots']=dict(all=outcomes(''.join(added.values())),centre=outcomes(v[8] for v in added.values()),
        floorCount=len(sideRows['floor']),floorHash=digest(sideRows['floor']),pairs=PROBES,offsets=shots['offsets'],
        wayfinder={k:v for k,v in added.items() if k.startswith('wayfinder/')},sha256=digest(added))
    coil['comparison']=compare_masks(*result,shots['local']|added)
    coil['retargeted']=offset_views(read('before-aim'),read('after-aim'),sideShots)
    assert not coil['retargeted']['lost']
    assert all(not row['liveLoss'] for row in coil['comparison']['groups'].values())
    coil['trim']=trim(read('before-rays'),read('after-rays'),revisions,shots['local']|added,coil['retargeted'])
    coil['workshop']=workshop(read,revisions,runs)
    report['marketWalk']=walk(root)
    progress=read('progress')
    assert progress['total']==98 and len(progress['checkpoints'])==22
    report['walkProgress']=dict(total=progress['total'],keys=len(progress['checkpoints']),
        tokyo=progress['checkpoints']['tokyo'],sha256=digest(progress))
    report['coil']=coil
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in sys.argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['coil']['masks']['groups'])
