"""Pair Inkferry with Goldfold, keeping Coil Market firing poses and 16 courier circuits."""
from collections import Counter
from pathlib import Path
import sys
import json

from frontline_render_check import write
from goldspoke_checks import paired
from goldfold_checks_local import PAIRS,TICKS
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
    for side,label,folder,revision in zip(['before','after'],['Inkferry','Goldfold'],[before,after],revisions,strict=True):
        build,coil=publication(root/'native/sealed',side,label,folder)
        shots,masks,shelter,motion,chase=[read(side+'-'+suffix) for suffix in ('damage','local','shelter','motion','chase')]
        assert shots['mapRevision']==masks['revision']==shelter['revision']==revision==build['revision']
        assert shots['serverSha256']==shelter['serverSha256']==motion['assembly']==chase['assembly']==build['serverSha256']==report['files'][side]['serverSha256']
        runs.append(build)
        data=(coil,fields(shots,'local','spawn','offsets'),fields(masks,'results','floor'),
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
    report['coil']=coil
    return report


if __name__=='__main__':
    root,before,after=(Path(s).resolve() for s in sys.argv[1:4])
    report=verify(root,before,after)
    out=root/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',report)
    print(report['coil']['masks']['groups'])
