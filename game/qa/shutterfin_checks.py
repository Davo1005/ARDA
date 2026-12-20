"""Pair Brassline with Shutterfin, keeping Coil Market firing poses and 16 courier circuits."""
from collections import Counter
from pathlib import Path
import sys
import json

from frontline_render_check import write
from goldspoke_checks import paired
from goldfold_checks_local import PAIRS,TICKS
from shutterfin_checks_side import PROBES
from inkferry_checks import outcomes
from moonwake_regression import digest,fields
from rimshift_checks import summarise as pursuits
from wheeltrack_checks import manifest,summarise
sys.path.insert(0,str(Path(__file__).resolve().parent/'ParallaxArrivals'))
from coil_navigation import publication


def local(rows,hits):
    assert len(rows)==len(PAIRS)*4+8*len(TICKS)
    stats,controls={},{}
    for key,row in rows.items():
        site,which,team,stance=key.split('/')
        bucket=stats.setdefault(site,Counter())
        assert len(row['webgl'])==6 and len(row['canvas'])==2
        for mode in ('webgl','canvas'):
            bucket[mode]+=len(row[mode])
            bucket[mode+'Visible']+=sum(x['visible']>0 for x in row[mode])
        if site in ('contact','parked'):
            controls[key]=[row['webgl'][0]['visible'],row['canvas'][0]['visible']]
            continue
        for j,low in enumerate('SC'):
            hit=hits[f'wayfinder/{site}/{which}/{team[0]}/{stance}{low}'][8]
            bucket['direct' if hit=='*' else 'blocked']+=1
            if hit=='*':
                assert all(p['visible'] for p in row['webgl'][j*3:j*3+3]) and row['canvas'][j]['visible'],key
    counter={k:[v['webgl'][0]['visible'],v['canvas'][0]['visible']]
             for k,v in rows.items() if k.startswith('counter/') and k.endswith('/S')}
    return dict(groups=stats,standingCourier=controls,standingCounter=counter,sha256=digest(rows))



def compare_masks(first,last,hits):
    groups,details={},{}
    assert first.keys()==last.keys()
    for key,old in first.items():
        new=last[key]
        assert old['config']==new['config']
        site,i,team,pose=key.split('/')
        summary=groups.setdefault(site,Counter())
        assert [p['fullHash'] for p in new['webgl']]==[p['fullHash'] for p in old['webgl']]
        for mode in ['webgl','canvas']:
            for a,b in zip(old[mode],new[mode],strict=True):
                summary[mode]+=1
                summary[mode+'Changed']+=int(a!=b)
                summary[mode+'Before']+=int(a['visible']>0)
                summary[mode+'After']+=int(b['visible']>0)
                summary[mode+'Lost']+=int(a['visible']>0==b['visible'])
        if site in {'contact','parked'}:
            assert old==new
            continue
        for j,low in enumerate('SC'):
            row=hits[f'wayfinder/{site}/{i}/{team[0]}/{pose}{low}']
            oldMask=[old['webgl'][3*j]['visible'],old['canvas'][j]['visible']]
            newMask=[new['webgl'][3*j]['visible'],new['canvas'][j]['visible']]
            if '*' in row:
                summary['live']+=1
                summary['liveLoss']+=int(any(a and not b for a,b in zip(oldMask,newMask)))
                if row[8]=='*':
                    assert min(newMask)>0,key
                    summary['direct']+=1
            if site in {'counter','gap','east','west','parallel'} or oldMask!=newMask:
                details[key+low]=dict(centre=row[8],angles=row.count('*'),before=oldMask,after=newMask)
    return dict(groups=groups,poses=details,beforeSha256=digest(first),afterSha256=digest(last))


def offset_views(before,after,shots):
    assert before['revision']!=after['revision']==shots['mapRevision']
    old=before['results']
    new=after['results']
    assert old.keys()==new.keys()
    samples={}
    for key,first in old.items():
        target=new[key]
        site,n,team,stances,heading=key.split('/')
        seq=shots['local'][f'wayfinder/{site}/{n}/{team[0]}/{stances}']
        assert seq[int(heading)]=='*' and first['yaw']==target['yaw']
        def values(row):
            return [s['visible'] for s in row['webgl']]+[row['software']['visible']]
        samples[key]=[values(first),values(target)]
    lost=[k for k,(a,b) in samples.items() if any(x and not y for x,y in zip(a,b))]
    return dict(headings=len(samples),beforeSha256=digest(old),afterSha256=digest(new),lost=lost,samples=samples)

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
    for side,label,folder,revision in zip(['before','after'],['Brassline','Shutterfin'],[before,after],revisions,strict=True):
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
    report['coil']=coil
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in sys.argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['coil']['masks']['groups'])
