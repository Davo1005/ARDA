"""Compare Skythread and Gillmark, keeping Coil Market firing poses and 16 courier circuits."""
from collections import Counter
from pathlib import Path
import sys
import json

from frontline_render_check import write
from goldspoke_checks import paired
from pinwing_checks import workshop, compare_masks
from inkflight_checks import walk
from goldfold_checks_local import PAIRS
from shutterfin_checks_side import PROBES
from inkferry_checks import outcomes
from moonwake_regression import digest,fields
from rimshift_checks import summarise as pursuits
from wheeltrack_checks import manifest,summarise
sys.path.insert(0,str(Path(__file__).resolve().parent/'ParallaxArrivals'))
from coil_navigation import publication


from shutterfin_checks import offset_views, local
from gatefoil_checks_rays import source


from reedtip_checks import landmarks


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
        assert all(not u or v for u,v in zip(a,b,strict=True)),key
        summary=groups.setdefault(group,Counter())
        summary['poses']+=1
        summary['nativeHits']+=int(received)
        summary['visibleGainsOnHits' if received else 'visibleGainsOnStops']+=int(not any(a) and min(b)>0)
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
    assert groups['direct']['poses']==400 and groups['gapOffset']['poses']==108
    assert matched==set(aims['samples']) and len(matched)==108
    assert not first['contacts'] and not last['contacts']
    door={}
    for key,old in first['door'].items():
        new=last['door'][key]
        for row in (first,last):
            assert row['door'][key]['visible']==row['body'][key]
        equipped=last['full'][key]
        previous=first['full'][key]
        before=old['visible']+previous['visible']
        after=new['visible']+equipped['visible']
        assert all(x<=y for x,y in zip(before,after,strict=True)),key
        assert min(before)>0,key
        door[key]=dict(beforeBody=old['visible'],beforeEquipped=previous['visible'],
                       body=new['visible'],equipped=equipped['visible'],
                       bodyHit=new['body'],equippedHit=equipped['body'],sight=equipped['crosshair'],
                       lateralMetres=fields(new,'min','max'))
    assert len(door)==38
    assert all(min(r['body']+r['equipped'])>0 for r in door.values())
    assert sum(bool(r['bodyHit']) for r in door.values())==26
    assert len(first['intersections'])==len(last['intersections'])==546
    intersections={group:[sum(bool(v) for k,v in r['intersections'].items() if traces[k]['group']==group)
                           for r in (first,last)] for group in ('direct','gapOffset','doorOffset')}
    gained={k:dict(before=v,after=last['body'][k],accepted=traces[k]['native']['recipient']==traces[k]['native']['target'])
            for k,v in first['body'].items() if not any(v) and min(last['body'][k])>0}
    assert intersections==dict(direct=[400,400],gapOffset=[78,78],doorOffset=[26,26])
    stopped={}
    for k,r in traces.items():
        if r['native']['recipient']==r['native']['target']:
            continue
        group=stopped.setdefault(r['group'],Counter())
        group['poses']+=1
        for side,tape in [('before',first),('after',last)]:
            v=tape['body'][k]
            group[side+'Both']+=int(min(v)>0)
            group[side+'Either']+=int(any(v))
    one_mode={k:dict(before=first['body'][k],after=v,
                     accepted=traces[k]['native']['recipient']==traces[k]['native']['target'])
              for k,v in last['body'].items() if any(v) and not min(v)}
    return dict(stopped=stopped,oneRenderer=one_mode,firstGlimpses=gained,doorway=door,bodyIntersections=intersections,checkedRays=546,archiveSha256=first['archive'],groups=groups,
                beforeCount=len(first['contacts']),afterCount=len(last['contacts']),
                beforeBodySha256=digest(first['body']),afterBodySha256=digest(last['body']),
                changedBody={k:[v,last['body'][k]] for k,v in first['body'].items() if v!=last['body'][k]})


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=paired(root,before,after,{'tokyo'})
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    assert changes and all(k.startswith('assets/worlds/tokyo/') for k in changes),changes
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['tokyo']
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    runs=[]
    result=[]
    assert read("sides")==json.loads(json.dumps(PROBES))
    for side,label,folder,revision in zip(['before','after'],['Skythread','Gillmark'],[before,after],revisions,strict=True):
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
    # A partial MSAA edge can change even with identical visible-pixel counts.
    differences={}
    for key,old_rows in result[0].items():
        for mode in ('webgl','canvas'):
            for i,(old_row,new_row) in enumerate(zip(old_rows[mode],result[1][key][mode],strict=True)):
                if old_row!=new_row:
                    differences[f'{key}/{mode}/{i}']=dict(before=old_row,after=new_row)
    coil['equippedDifferences']=differences
    coil['retargeted']=offset_views(read('before-aim'),read('after-aim'),sideShots)
    assert not coil['retargeted']['lost']
    assert all(x<=y for a,b in coil['retargeted']['samples'].values() for x,y in zip(a,b,strict=True))
    assert not coil['comparison']['disappeared'] and not coil['comparison']['reduced']
    coil['trim']=trim(read('before-rays'),read('after-rays'),revisions,shots['local']|added,coil['retargeted'])
    coil['workshop']=workshop(read,revisions,runs)
    report['marketWalk']=walk(root)
    report['landmarks']=landmarks(read,revisions)
    progress=read('progress')
    assert progress['total']==98 and len(progress['checkpoints'])==22
    report['walkProgress']=dict(total=progress['total'],keys=len(progress['checkpoints']),
        tokyo=progress['checkpoints']['tokyo'],sha256=digest(progress))
    archive=Path(__file__).resolve().parents[1]/'verification/arda-worlds'
    sky=json.loads((archive/'skythread/checks/regression.json').read_bytes())
    reed=json.loads((archive/'reedtip/checks/regression.json').read_bytes())
    assert sky['client']['after']==digest(old)
    assert sky['files']['after']['serverSha256']==report['files']['before']['serverSha256']
    assert sky['stations']['viewHashes'][1]==digest(read('before-views'))
    assert sky['routesSha256']==report['routesSha256']
    assert sky['motion']==report['motion'] and sky['chase']==report['chase']
    assert reed['stations']['revisions']['tokyo'][1]==revisions[0]
    for name in ('comparison','trim','workshop'):
        ref,now=reed['coil'][name],coil[name]
        if name=='workshop':
            ref,now=ref['masks'],now['masks']
        if name=='trim':
            assert now['beforeBodySha256']==ref['afterBodySha256']
        else:
            assert now['beforeSha256']==ref['afterSha256']
    report['baseline']=dict(rosevault=sky['stations']['revisions']['yerevan'][1],
        market=revisions[0],priorClient=sky['client']['after'])
    if (root/'pilot-rays.json').is_file():
        pilot=read('pilot-rays')
        final=read('after-rays')
        assert pilot['revision'].startswith('5c9aa64c852c')
        keys=('archive','contacts','body','door','full','intersections')
        assert fields(pilot,*keys)==fields(final,*keys)
        report['pilotCheck']=dict(revision=pilot['revision'],measures=list(keys),
            fingerprint=digest(fields(pilot,*keys)),match=True)
    report['coil']=coil
    return report


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    root,before,after=(Path(s).resolve() for s in sys.argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['coil']['masks']['groups'])
