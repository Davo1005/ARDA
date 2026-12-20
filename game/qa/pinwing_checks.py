"""Pair Inkflight with Pinwing, keeping Coil Market firing poses and 16 courier circuits."""
from collections import Counter
from pathlib import Path
import sys
import json

from frontline_render_check import write
from hashlib import sha256
from imprint_checks import active_rooms
from punchmark_checks import modules
import sunplume_checks as prior
from inkflight_checks import walk
from goldfold_checks_local import PAIRS
from inkflight_checks_workshop import PAIRS as WORKSHOP
from shutterfin_checks_side import PROBES
from inkferry_checks import outcomes
from moonwake_regression import digest,fields
from rimshift_checks import summarise as pursuits
from wheeltrack_checks import manifest,summarise
sys.path.insert(0,str(Path(__file__).resolve().parent/'ParallaxArrivals'))
from coil_navigation import publication


from shutterfin_checks import offset_views, local
from gatefoil_checks_rays import source


def stations(read,nav,changed):
    a,b=[read(e+'-views') for e in nav]
    assert set(a)==set(b)==set(nav['before'])==set(nav['after']) and len(a)==24
    assert {k for k in a if a[k]['revision']!=b[k]['revision']}==changed
    for world in a:
        for e,t in zip(nav,(a,b)):
            assert t[world]['revision']==nav[e][world]['geometryRevision']
        names=['crew','cover','machine','actor']
        if world!='tokyo': names.extend(('rigs','color'))
        assert fields(a[world],*names)==fields(b[world],*names),world
        row=b[world]
        for k in names[:3]:
            assert row[k]['clearance']>.45 and row[k]['moved']>=.75 and len(row[k]['hashes'])==2
        for rig,rival in zip(row['rigs'],prior.RIVALS,strict=True):
            assert (rig['team'],rig['model'],rig['slot'])==rival
            assert len(rig['samples'])==6 and all(s['visible']>0 for s in rig['samples'])
        assert set(row['color']['frames'])=={'WebGL','Canvas'}
        assert all(len(set(v))==2 for v in row['color']['frames'].values())
    base=a['tokyo']['rigs']
    rigs=[]
    for u,v in zip(base,b['tokyo']['rigs'],strict=True):
        assert fields(u,'team','model','slot')==fields(v,'team','model','slot')
        pairs=[[i['visible'],j['visible']] for i,j in zip(u['samples'],v['samples'],strict=True)]
        rigs.append(dict(**fields(v,'team','model','slot'),visible=pairs))
    assert any(i<j for r in rigs for i,j in r['visible'])
    assert all(i<=j for r in rigs for i,j in r['visible'])
    return dict(coilRigs=rigs,actorMasks=720,clearDepthMasks=720,staticRgba=144,colourPerRenderer=48,
                beforeSha256=digest(a),afterSha256=digest(b),
                revisions={w:[a[w]['revision'],b[w]['revision']] for w in a})


def paired(root, before, after):
    def read(key):
        return json.loads((root/(key+'.json')).read_bytes())

    nav, builds, stages, rooms = {}, {}, {}, {}
    for edition, folder in [('before', before), ('after', after)]:
        data=read(edition+'-nav')
        rows=nav[edition]={r['world']:r for r in data['results']}
        assert not data['errors'] and len(rows)==24 and set(rows)=={r['world'] for r in data['liveRooms']}
        assert all(r['reachableCover'] and r['deckTraces'] and all(v['arrived'] for v in r['visits']) for r in rows.values())
        assert all(r['stalledRouteReplans'] and r['alternateLaneCells'] and r['deckTraces']==4 for r in rows.values())
        assert len(data['pulseGeometry'])==22 and data['pulseGeometry']==read('before-nav')['pulseGeometry']
        rooms[edition]=active_rooms(data)
        builds[edition]=dict(
            serverSha256=sha256((folder/'PrismYard.Server.dll').read_bytes()).hexdigest(),
            rendererSha256=sha256((folder/'wwwroot/world-renderer.js').read_bytes()).hexdigest())
        stages[edition]=prior.package(folder, builds[edition])
        stages[edition]['serverSha256']=builds[edition]['serverSha256']
        for name in ('depot-renderer','world-renderer'):
            stages[edition][name]=sha256((folder/'wwwroot'/(name+'.js')).read_bytes()).hexdigest()
    assert stages['before']['layoutSha256']==stages['after']['layoutSha256']
    assert stages['before']['mapManifestSha256']==stages['after']['mapManifestSha256']
    assert all(stages['before'][key]!=stages['after'][key] for key in ('world-renderer','depot-renderer'))
    assert stages['before']['plateManifestSha256']==stages['after']['plateManifestSha256']
    assert [fields(r,'world','mode','botCount') for r in rooms['before']]==[
        fields(r,'world','mode','botCount') for r in rooms['after']]
    race={}
    revisions={e:{v['geometryRevision'] for v in table.values()} for e,table in nav.items()}
    for suite in prior.SUITES:
        paired = read('after-'+suite)
        assert paired['baseline']==read('before-'+suite)['baseline']
        for stage, side in zip(nav,['baseline','candidate']):
            assert paired[side]['serverSha256'] == builds[stage]['serverSha256']
        assert paired['candidateBotGameplay']['navReportSha256']==sha256((root/'after-nav.json').read_bytes()).hexdigest()
        for a,b in zip(paired['baseline']['sectors'],paired['candidate']['sectors'],strict=True):
            assert all(a[k]==b[k] for k in ('name','summary','sides','legs'))
            assert a['mapRevision'] in revisions['before'] and b['mapRevision'] in revisions['after']
            name=a['name']
            row=dict(**fields(a['summary'],'races','cyanFirstEntries','amberFirstEntries','tiedEntries',
                              'medianFirstContactSeconds','medianFirstDeckSeconds'),
                     outcomeSha256=digest(fields(a,'name','summary','sides','legs')))
            assert race.setdefault(name,row)==row
    assert len(race)==24 and sum(r['races'] for r in race.values())==3072
    def match(key):
        a,b = [read(e+'-'+key) for e in nav]
        assert a==b,key
        return b
    def both(label):
        return [read(e+'-'+label) for e in nav]
    visits = {k:r['visits'] for k,r in nav['after'].items()}
    assert visits == {k:r['visits'] for k,r in nav['before'].items()}
    assert sum(map(len,visits.values()))==2368
    assert set(v['team'] for rows in visits.values() for v in rows)=={'cyan','amber'}
    assert all(len({(r['team'],r['slot']) for r in rows})==16 for rows in visits.values())
    route = match('routes')
    assert all([t['spawnSlots'] for t in w['teams']]==[8,8] for w in route['worlds'])
    assert len(route['worlds'])==24 and sum(w['coverCount'] for w in route['worlds'])==150
    assert len(read('balance'))==24 and all(r['baseLines']==r['sectorLines'] for r in read('balance'))
    paths = read('paths')
    assert len(paths)==286 and sum(p['matchingFrames'] for p in paths)==196788
    for key in ('exit','walks'):
        assert (root/f'before-{key}.txt').read_bytes() == (root/f'after-{key}.txt').read_bytes()
    walks = (root/'after-walks.txt').read_bytes()
    assert '22 walks, 76 stops, 9002 matching camera frames' in walks.decode('utf-16' if walks.startswith(b'\\xff\\xfe') else 'utf-8-sig')
    assert len(match('direct'))==24
    audio = dict(zip(nav,both('audio')))
    for stage, v in audio.items():
        assert v['defaults']==dict(bed=False,steps=False) and v['persisted'] and v['mutedMixStops']
        assert v['stepsOnlyHasNoBedSources'] and not v['hiddenOnNavigation']['sources'] and not v['pageErrors']
        assert v['waitingRoom']['roomAfterClosingExplore']=='silent'
    fixed=read('static')['sectors']
    lights=read('lighting')['worlds']
    assert len(lights)==len(fixed)==24 and not any(r['differences'] for r in fixed)
    assert all(h['culledPixelDifferences']==h['cachedPixelDifferences']==0 for r in lights for h in r['headings'])
    return dict(worlds=24, starts=384, routesSha256=digest(route), cover=150, visits=2368,
                visitHashByWorld={k:digest(v) for k,v in visits.items()}, races=race,
                maximumOffsetM=max(v['missMetres'] for rows in visits.values() for v in rows),
                liveRooms=rooms, files=stages, audio=audio, staticFrames=sum(r['frames'] for r in fixed),
                floorChecks=sum(r['floorSamples'] for r in fixed), lightingHeadings=sum(len(r['headings']) for r in lights),
                guidedWalks=22, stops=76, guidedFrames=9002, directedPaths=286, pairedFrames=196788,
                storyExits=24, stations=stations(read,nav,set(nav['after'])),
                deckRays=sum(v['deckTraces'] for v in nav['after'].values()),
                coverChecks=read('after-nav')['pulseGeometry'], walkModulesSha256=modules(before,after))


def compare_masks(first,last,hits):
    """Record gains and losses separately for no centre hit and damaging angles."""
    assert first.keys()==last.keys()
    groups={}
    gained={}
    lost={}
    reduced={}
    for key,old in first.items():
        new=last[key]
        assert old['config']==new['config']
        site,i,team,pose=key.split('/')
        moving=site in ('contact','parked')
        stats=groups.setdefault(site,Counter())
        for j,low in enumerate('SC'):
            shot=None if moving else hits[f'wayfinder/{site}/{i}/{team[0]}/{pose}{low}']
            status='moving' if moving else 'direct' if shot[8]=='*' else 'offset' if '*' in shot else 'blocked'
            stats[status]+=1
            label=key+'/'+low
            oldCounts=[]
            newCounts=[]
            for mode,n in (('webgl',3),('canvas',1)):
                a=old[mode][j*n:(j+1)*n]
                b=new[mode][j*n:(j+1)*n]
                assert len(a)==len(b)==n
                for u,v in zip(a,b,strict=True):
                    x,y=u['visible'],v['visible']
                    oldCounts.append(x)
                    newCounts.append(y)
                    stats[mode]+=1
                    stats[mode+'Changed']+=int(u!=v)
                    stats[mode+'Gained']+=int(x==0<y)
                    stats[mode+'Lost']+=int(x>0==y)
                    stats[mode+'Reduced']+=int(x>y)
            rec=dict(status=status,before=oldCounts,after=newCounts)
            if any(a==0<b for a,b in zip(oldCounts,newCounts)): gained[label]=rec
            if any(a>0==b for a,b in zip(oldCounts,newCounts)): lost[label]=rec
            if any(a>b for a,b in zip(oldCounts,newCounts)): reduced[label]=rec
            if status=='direct':
                assert min(oldCounts+newCounts)>0,label
    return dict(groups=groups,appeared=gained,disappeared=lost,reduced=reduced,
                beforeSha256=digest(first),afterSha256=digest(last))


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
        assert not any(old['visible']+first['full'][key]['visible'])
        assert not old['body'] and not first['full'][key]['body']
        door[key]=dict(body=new['visible'],equipped=equipped['visible'],
                       bodyHit=new['body'],equippedHit=equipped['body'],sight=equipped['crosshair'],
                       lateralMetres=fields(new,'min','max'))
    assert len(door)==38
    assert all((min(r['body']+r['equipped'])>0)==k.startswith('return/') for k,r in door.items())
    assert sum(bool(r['bodyHit']) for r in door.values())==26
    assert len(first['intersections'])==len(last['intersections'])==546
    intersections={group:[sum(bool(v) for k,v in r['intersections'].items() if traces[k]['group']==group)
                           for r in (first,last)] for group in ('direct','gapOffset','doorOffset')}
    gained={k:dict(before=v,after=last['body'][k],accepted=traces[k]['native']['recipient']==traces[k]['native']['target'])
            for k,v in first['body'].items() if not any(v) and min(last['body'][k])>0}
    return dict(firstGlimpses=gained,doorway=door,bodyIntersections=intersections,checkedRays=546,archiveSha256=first['archive'],groups=groups,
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
    assert not masks['disappeared'] and not masks['reduced']
    rows=shots['local']
    assert len(rows)==24*24
    assert Counter(v[8] for v in rows.values())=={'*':432,'.':144}
    for key,r in results[1].items():
        group,i,team,stance=key.split('/')
        for j,low in enumerate('SC'):
            direct=rows[f'wayfinder/{group}/{i}/{team[0]}/{stance}{low}'][8]=='*'
            for mask in [*r['webgl'][3*j:3*j+3],r['canvas'][j]]:
                assert not direct or mask['visible']>0,key
    return dict(pairs=WORKSHOP,masks=masks,shotsSha256=digest(rows),floorCount=len(data[0]),
                floorSha256=digest(data[0]),centre=outcomes(v[8] for v in rows.values()),
                all=outcomes(''.join(rows.values())))


def verify(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=paired(root,before,after)
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    allowed={'assets/worlds/tokyo/pinwing.js','assets/worlds/tokyo/scene.js','depot-renderer.js','world-renderer.js'}
    assert allowed <= set(changes) <= {name+ext for name in allowed for ext in ('','.br','.gz')},changes
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['tokyo']
    assert read('pairs')==json.loads(json.dumps(PAIRS))
    runs=[]
    result=[]
    assert read("sides")==json.loads(json.dumps(PROBES))
    for side,label,folder,revision in zip(['before','after'],['Inkflight','Pinwing'],[before,after],revisions,strict=True):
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
    assert all(x<=y for a,b in coil['retargeted']['samples'].values() for x,y in zip(a,b,strict=True))
    assert not coil['comparison']['disappeared'] and not coil['comparison']['reduced']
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
