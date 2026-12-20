"""Compare two Coalclay publications using the same player, control and room traces."""
import hashlib
import json
from collections import Counter
from pathlib import Path
from sys import argv

from PIL import Image, ImageChops

from frontline_render_check import write
from goldspoke_checks import paired
from moonwake_regression import digest, fields
from rimshift_checks import summarise as pursuit
from sunplume_checks import routes
from sunplume_tour import verify as verify_glaze
from wheeltrack_checks import manifest, summarise


def controls(root, read, info):
    pairs=[]
    for stage in info:
        fire=read(stage+'-fire/fire')
        assert fire['revision']==info[stage]['revision'] and len(fire['samples'])==8
        assert all(row['changed']>=20 for row in fire['samples'])
        pairs.append(fire)
    a,b=pairs
    assert a['geometry']==b['geometry']
    photos={}
    for x,y in zip(a['samples'],b['samples'],strict=True):
        assert fields(x,'camera','zoom','mode','files')==fields(y,'camera','zoom','mode','files')
        for name in y['files']:
            paths=[root/(stage+'-fire')/name for stage in info]
            first,last=(Image.open(p).convert('RGB') for p in paths)
            assert first.size==last.size
            delta=ImageChops.difference(first,last)
            count=delta.width*delta.height-ImageChops.lighter(
                ImageChops.lighter(*delta.split()[:2]),delta.split()[2]).histogram()[0]
            photos[name]=dict(changedPixels=count,bounds=delta.getbbox(),
                              sha256=[hashlib.sha256(p.read_bytes()).hexdigest() for p in paths])
    assert len(photos)==16
    tours=[]
    for x,y in zip(*(read(s+'-story/rekindle') for s in info),strict=True):
        assert x['width']==y['width'] and not x['errors'] and not y['errors']
        visits=[]
        for u,v in zip(x['visits'],y['visits'],strict=True):
            assert fields(u,'step','stage','camera','text')==fields(v,'step','stage','camera','text')
            visits.append(fields(v,'step','stage','camera','text'))
        assert len(visits)==27
        tours.append(dict(width=x['width'],visits=len(visits),steps=[r['step'] for r in visits],
                          cameraAndTextSha256=digest(visits)))
    assert len(tours)==2
    glaze=[]
    for stage in info:
        verify_glaze(root/(stage+'-glaze'))
    for x,y in zip(*(read(s+'-glaze/tour') for s in info),strict=True):
        assert fields(x,'width','motion','mode')==fields(y,'width','motion','mode')
        steps=[fields(row,'tag','camera') for row in y['visits']]
        assert steps==[fields(row,'tag','camera') for row in x['visits']]
        assert steps[-1]['tag']=='restored'
        cards=[]
        for u,v in zip(x['cards'],y['cards'],strict=True):
            assert fields(u,'world','pose','exactFrame','caption')==fields(v,'world','pose','exactFrame','caption')
            assert u['exactFrame'] and v['exactFrame']
            cards.append(dict(caption=v['caption'],sha256=[u['sha256'],v['sha256']]))
        glaze.append(dict(**fields(x,'width','motion','mode'),camerasSha256=digest(steps),
                          steps=[v['tag'] for v in steps],cards=cards))
    assert len(glaze)==6 and sum(len(q['cards']) for q in glaze)==3
    walks={}
    for stage,publication in info.items():
        for file,device in (('walk','keyboard'),('portrait/walk','touch')):
            row=read(f'{stage}-walk/{file}')
            assert row['world']=='gyumri' and row['input']==device and not row['browserErrors']
            keys=('hiddenAndReopened','resumedFromFirstStop','restoredLegacyYerevanCheckpoint','reloadedCompleted','replayed')
            assert len(row['stops'])==3 and all(row[k] for k in keys)
            transcript=fields(row,'input','stops','finishClue',*keys)
            assert walks.setdefault(device,transcript)==transcript
        for scene in ('drying-yard','cold-kilns'):
            panels=read(stage+'-panels/'+scene)
            assert {v['width'] for v in panels}=={320,1120} and len(panels)==2
            assert all(v['revision']==publication['revision'] and v['muted'] and v['scenicReturn']
                       and v['directOutpostReturn'] and v['directTourExit'] and not v['pageErrors'] for v in panels)
    return dict(rekindle=tours,fire=pairs,images=photos,glaze=glaze,walks=walks,returns=['drying-yard','cold-kilns'])


def actor_masks(read,info):
    gate,deck=[[read(s+'-'+name) for s in info] for name in ('gate','deck')]
    for samples in gate,deck:
        assert [x['revision'] for x in samples]==[r['revision'] for r in info.values()]
    a,b=gate
    assert fields(a,'anchors','signs','results')==fields(b,'anchors','signs','results')
    assert {m['id'] for m in b['signs']}=={'thread-yard','thread-ramp'}
    masks=[m for r in b['results'] for m in r['masks']]
    assert len(masks)==720 and all(m['visibleHash'] and m['fullHash'] for m in masks)
    hidden=sum(m['visible']==0 for m in masks)
    full=sum(m['visible']==m['silhouette'] for m in masks)
    rows=deck[1]['rows']
    assert rows==deck[0]['rows'] and len(rows)==84
    stats={}
    poses={}
    for key,row in rows.items():
        group='cover' if key.startswith('cover/') else key.split('/')[2]
        counts=stats.setdefault(group,Counter())
        poses[key]=row['pose']['camera']
        for mode,n in [('webgl',6),('canvas',2)]:
            assert len(row[mode])==n
            for m in row[mode]:
                assert (m['visible']>0)==(group!='cover'),key
                counts[mode]+=1
                counts[mode+'Visible']+=int(m['visible']>0)
    return dict(gate=dict(anchors=b['anchors'],signs=b['signs'],masks=len(masks),hidden=hidden,
                          full=full,partial=len(masks)-hidden-full,sha256=digest(b['results'])),
                deck=dict(groups=stats,observers=poses,sha256=digest(rows)))


def compare(root,before,after):
    def read(name):
        return json.loads((root/(name+'.json')).read_bytes())
    report=paired(root,before,after,{'gyumri'})
    old,new=manifest(before),manifest(after)
    changes=sorted(k for k in old.keys()|new.keys() if old.get(k)!=new.get(k))
    scripts={'assets/worlds/gyumri/'+name+'.js' for name in ('drying-yard','rekindle','quillfire')}
    assert scripts <= set(changes) <= {js+ext for js in scripts for ext in ('','.br','.gz')},changes
    report['client']=dict(changes=changes,before=digest(old),after=digest(new))
    revisions=report['stations']['revisions']['gyumri']
    info={}
    for i,stage in enumerate(('before','after')):
        info[stage]=dict(serverSha256=report['files'][stage]['serverSha256'],revision=revisions[i])
        motion=read(stage+'-motion')
        chase=read(stage+'-chase')
        assert motion['assembly']==chase['assembly']==info[stage]['serverSha256']
        if i==0:
            prior=motion['visits'],chase['runs']
        else:
            assert prior==(motion['visits'],chase['runs'])
    report['motion']=summarise(motion['visits'])
    report['chase']=pursuit(chase['runs'])
    progress=read('progress')
    assert progress['total']==98 and len(progress['checkpoints'])==22
    report['walkProgress']=dict(states=98,keys=22,gyumri=progress['checkpoints']['gyumri'],sha256=digest(progress))
    sight=read('sight')
    assert [sight['priorRevision'],sight['revision']]==revisions
    assert sight['samples']==92160 and sight['serverSha256']==info['after']['serverSha256']
    assert not any(sight[k] for k in ('screened','exposed','positionChanges','relocatedSamples'))
    report['coalclay']=dict(native=routes(root,read,info),sight=sight,actors=actor_masks(read,info),
                             controls=controls(root,read,info))
    return report


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run with Python assertions enabled.')
    work,old,new=(Path(arg).resolve() for arg in argv[1:])
    result=compare(work,old,new)
    out=work/'verified'
    out.mkdir(exist_ok=True,parents=True)
    write(out/'regression.json',result)
    print('Passed 24 worlds, the gate, east incline, kiln and tile replay.')
