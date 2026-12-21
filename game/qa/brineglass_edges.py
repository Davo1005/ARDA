"""Brineglass. Private Parallax radio case with a centre web and recessed returns."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from collections import Counter
from starboard_sight_parts import probe, FILTER
from daypost_edges import cost, sync_playwright, serve, cameras, summary, crest
from daypost_edges import mask_pair, check
import json

import daypost_edges as d
from tiller_views import read, store, digest

HISTORY=d.OUT
OUT=d.OUT=d.crest.ROOT/'brineglass/edges'
WORK=d.W=d.crest.WORK=d.W.parent/'brineglass-edges'
d.PRIVATE=WORK/'private'
d.SCRIPT=Path(__file__).with_suffix('.js')
d.PORT=7284
d.NAMES.update(centre='west-strap/0/c1/SS',returning='west/-180/c1/SC',
               head='east/-180/a2/CC',large='east/-180/c1/CS')
load=d.load


def capture(pub):
    d.prepare(pub)
    d.sections(pub)
    for stage in ('before','after'):
        folder=WORK/stage
        data=load(folder/'section.json')
        print(stage,'axis',sum(p['empty']for p in data['profiles'].values()),
              'oblique',sum(p['unmarked']for p in data['oblique']),flush=True)
    d.masks()
    d.photos(pub)
    d.pack()
    fragments(pub)
    camera_lines(pub)
    check_undersides()
    store(OUT/'parts.json.gz',read(WORK/'parts.json.gz'))


FILTER.update(arms='/Arm|forearm|hand/.test(part.id)',
              nonArm='!/Arm|forearm|hand/.test(part.id)',
              upper='part.id.startsWith("upperArm")',
              lower='part.id.startsWith("forearm")',
              glove='part.id.startsWith("hand") && !f.material.startsWith("equipment-")',
              trunk='/root|torso/.test(part.id)',
              legs='/thigh|foot|shin/.test(part.id)')


def fragments(pub):
    original=d.check.load_pass('after','equipped')['masks']
    current=read(WORK/'after/equipped.json.gz')['masks']
    focus={m:sorted(k for k,r in rows.items()if r['body']and not current[m][k]['body'])for m,rows in original.items()}
    room=load(WORK/'before/room.json')
    f=d.crest.prior.tw.f
    with d.serve(pub,WORK,7282) as url,d.sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        records={}
        for part in ('arms','nonArm','upper','lower','glove','head','legs','trunk','hat'):
            page=browser.new_page()
            page.route('**/loadout-model.js*',lambda route:probe(route,part))
            page.goto(url+'/health')
            page.evaluate(d.court.OPEN)
            assert page.evaluate(d.court.LOAD_800,'observatory')==room['mapRevision']
            page.evaluate("async()=>{window.boardingEyeHeight=(await import('/movement-stance.js')).eyeHeight}")
            poses=d.crest.cases(page,room)
            rows=records[part]={}
            for mode,label in d.crest.prior.tw.MODES.items():
                f.prepare(page,label if mode!='canvas' else '800-off')
                if mode=='canvas':
                    page.evaluate('src=>{view.depot=null;window.readBody=(0,eval)(src)}',f.SOFTWARE)
                keys=focus[mode]
                tests={k:poses[k] for k in keys}
                rows[mode]={k:{field:v[field]for field in ('body','bodyHash','onBody')}
                            for k,v in f.distinct(page,tests).items()}
            page.close()
            print(part,{m:[r['body']for r in row.values()]for m,row in rows.items()},flush=True)
            store(WORK/'parts.json.gz',records)



# A real camera sits 120 mm above the torso. Test the line to the rival's
# torso separately from the server-authoritative fire line.
OPTICAL="""const result={};
for(const {low,targetLow,side,mm,shooter,observer:p,rival:q} of data.rays){
  const key=[side,mm,shooter,(low?'C':'S')+(targetLow?'C':'S')].join('/');
  const eye=[p.x,low?.95:1.33,p.z];
  const torso=[q.x,q.torsoY,q.z];
  result[key]=cast(eye,torso)[0]??null;
}
writeFileSync(dest,JSON.stringify(result));"""


def camera_lines(pub):
    import subprocess
    result={}
    for stage,folder in (('before',pub),('after',d.PRIVATE)):
        path=WORK/stage
        text=(path/'case.mjs').read_text()
        (path/'eyes.mjs').write_bytes((text[:text.index('const position=a=>')]+OPTICAL).encode())
        subprocess.run(['node',path/'eyes.mjs',folder,path/'room.json',path/'eyes.json'],check=True)
        result[stage]=load(path/'eyes.json')
    store(OUT/'sight.json.gz',result)


def check_camera(groups):
    stats={}
    for stage,rows in read(OUT/'sight.json.gz').items():
        assert len(rows)==432
        assert all(rows[k]is None for k in groups['clear'])
        stats[stage]={name:sorted(k for k in groups[name]if rows[k]is None)for name in ('repaired','prior')}
    return stats


def timing(pub):
    runs={}
    with serve(pub,WORK,d.PORT+1) as original,serve(d.PRIVATE,WORK,d.PORT) as study,sync_playwright() as pw:
        with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            for mode in ('narrow','canvas'):
                w,h=cost.MODES[mode]
                source=cost.LOAD.replace('view.art.skyline','view.art?.skyline').replace(
                    '640px;height:360px',f'{w}px;height:{h}px')
                pages={}
                rows=[]
                for arm in cost.ORDERS[0 if mode=='canvas' else -1]:
                    page=pages[arm]=browser.new_page()
                    changed=arm=='after'
                    page.goto((study if changed else original)+'/health')
                    page.evaluate(cost.OPEN)
                    rev=page.evaluate(source,'observatory')
                    assert rev==load(WORK/('after' if changed else 'before')/'room.json')['mapRevision']
                    assert page.evaluate('view.scene.meshes.find(m=>m.id==="frontline-salvage").faces.length')==(712 if changed else 616)
                for camera in ('front','rear'):
                    for zoom in (1,2):
                        params=dict(width=w,height=h,canvas=mode=='canvas',pose=cameras()[camera],zoom=zoom,tier=1)
                        for page in pages.values():
                            page.evaluate(cost.RENDER,dict(params,first=-6))
                        for i in range(6):
                            order=cost.ORDERS[(i+zoom+int(camera=='rear'))%6]
                            row=dict(view=camera,order=order,zoom=zoom,first=i*6)
                            for arm in order:
                                row[arm]=pages[arm].evaluate(cost.RENDER,dict(params,first=row['first']))
                            rows.append(row)
                for page in pages.values():
                    page.close()
                runs[mode]=rows
                print(mode,cost.summarize(rows),flush=True)
    store(OUT/'timing.json.gz',runs)


def physical():
    basic=read(crest.OUT/'before.json.gz')['room']
    baseline=read(crest.OUT/'after.json.gz')['art']
    builds={}
    rooms=[]
    profiles={}
    angles={}
    for stage in ('before','after'):
        sample=read(OUT/f'{stage}.json.gz')
        art=sample['art']
        if stage=='before':
            assert art==digest(baseline)
            art=baseline
        book=dict(basic,server=sample['server'],mapRevision=sample['revision'])
        assert digest(book)==sample['room']
        rooms.append(book)
        builds[stage]=dict(server=sample['server'],revision=sample['revision'],room=sample['room'],
                           mesh=art['mesh'],faces=art['faces'],points=art['points'],sceneTriangles=art['count'],
                           aperture=art['source'],bounds=[art['lo'],art['hi']])
        profiles[stage]=sample['section']['profiles']
        sweep=sample['section']['oblique']
        assert len(sweep)==32 and all(not row['misses'] for row in sweep)
        angles[stage]=dict(lines=sum(row['inside'] for row in sweep),empty=sum(row['unmarked']for row in sweep),
                           deepestMm=max(row['deepest'] for row in sweep))
        assert sum(data['cells']for data in profiles[stage].values())==6100
        for data in profiles[stage].values():
            assert data['empty']==sum(b-a for a,b in data['intervals'])
    assert builds['before']['server']==builds['after']['server']
    assert builds['before']['revision']==load(crest.OUT/'comparison.json')['builds']['after']['revision']
    assert builds['after']['revision']=='6368542e71cac9227c36a4c2cadd5ec5fe8129a437cacae5174dafb92f0b6b74'
    assert [sum(v['empty']for v in row.values())for row in profiles.values()]==[475,0]
    assert [(r['lines'],r['empty'])for r in angles.values()]==[(63624,6182),(63624,0)]
    check.OUT=OUT
    movement=check.movement(*rooms)
    book=rooms[-1]
    assert art['steps']==baseline['steps']==628
    assert art['count']==baseline['count']+192 and art['faces']==712 and art['points']==1870
    assert art['lo']==[6.95,.004624999999999991,-6.975] and art['hi']==[9.05,1.84815,-6.025]
    assert len(book['visits'])==48 and all(not v['contacts']for v in book['visits'])
    assert sum(v['ticks']for v in book['visits'])==10902
    clearance=[]
    for run in book['runs']:
        assert len({f['actor']['wallContactSequence']for f in run['frames']})==1
        for f in run['frames']:
            p=f['actor']
            assert p['grounded'] and f['sight'] and p['crouching']==run['low']
            clearance.append(1000*((p['z']+6.5)*run['side']-.475-.45))
    assert len(clearance)==628 and min(clearance)>18
    groups={k:[]for k in ('clear','blocked','repaired','prior','patch')}
    repaired={}
    shifts=[]
    for r,a,b in zip(book['rays'],baseline['shot'],art['shot'],strict=True):
        key=crest.ray_key(r)
        opened=r['mm']>0
        assert r['sight']==r['reaches']==opened
        assert r['recipient']==(r['target']if opened else None)
        if opened:
            groups['clear'].append(key)
            assert a is b is r['hit'] is None
        else:
            groups['blocked'].append(key)
            assert b and b[0]=='frontline-salvage'
            assert abs(r['hit']-r['entry'])<1e-6
            if r['side']=='patch':
                assert a[2:]==b[2:]
                groups['patch'].append(key)
            if a:
                groups['prior'].append(key)
                if a[2:]!=b[2:]:
                    shifts.append(round(1000*(a[3]-b[3]),3))
            else:
                groups['repaired'].append(key)
                repaired[key]=round(1000*(b[3]-r['entry']),3)
    assert list(map(len,groups.values()))==[192,240,54,186,8]
    assert len(shifts)==82
    visits=dict(legs=48,ticks=10902,contacts=0,passes=8,closeTicks=628,clearanceMm=round(min(clearance),4),
                shots=432,hits=192,blocked=240,closed=54,unmarked=0,repairedDepthMm=repaired,
                nearer=len(shifts),nearerRangeMm=[min(shifts),max(shifts)])
    return dict(builds=builds,movement=movement,visits=visits,profiles=profiles,oblique=angles),groups


def compare_masks(report,groups):
    measurements={}
    for part in crest.PARTS:
        first,last=mask_pair(part)
        for stage,raw in zip(('before','after'),(first,last)):
            build=report['builds'][stage]
            assert raw['revision']==build['revision']
            build[part]=digest(raw)
        assert len(first['masks'])==len(last['masks'])==4
        for mode,rows in last['masks'].items():
            old=first['masks'][mode]
            sets=dict(groups)
            assert len(rows)==832
            for label in ('current','shown'):
                sets[label]=[k for k in rows if k.startswith('pass/') and k.endswith('/'+label)]
                assert len(sets[label])==200
            sets['all']=list(rows)
            data=measurements[part+'-'+mode]={name:summary(rows,old,keys)for name,keys in sets.items()}
            for name in ('clear','current','shown','repaired'):
                assert data[name]['visible']==data[name]['samples']
            assert all(data[name]['changedFootprints']==0 for name in ('current','shown','patch'))
            assert set(data['all']['hidden'])==set(data['prior']['hidden'])
    coverage={}
    for name in next(iter(measurements.values())):
        rows=[v[name]for v in measurements.values()]
        group=coverage[name]={k:sum(row[k]for row in rows) for k in ('samples','visible','beforeVisible',
            'changedReadings','changedFootprints','changedPixelCounts','colourOnly')}
        group['hidden']=sum(len(row['hidden'])for row in rows)
        group['minimum']=min(row['minimum']for row in rows)
        if 'coverageWorst'in rows[0]:
            group['leastCoveragePercent']=min(row['coverageWorst']['retainedPercent']for row in rows)
    assert coverage['all']['samples']==6656 and coverage['all']['hidden']==152
    assert coverage['clear']['samples']==1536 and coverage['repaired']['samples']==432
    report.update(chrome=first['chrome'],coverage=coverage,masks=measurements)




def check_undersides():
    import subprocess
    folder=WORK/'after'
    module=(folder/'case.mjs').read_text()
    inspect="""
const bottoms=[];
for (const {material,indices} of model.faces){
  if(!['apShadow','flSteel'].includes(material))continue;
  const vs=indices.map(i=>points[i]);
  if(vs.every(([,y])=>Math.abs(y-.723)<.000001)){
    bottoms.push({material,points:vs});
  }
}
writeFileSync(dest,JSON.stringify(bottoms));"""
    (folder/'bottom.mjs').write_bytes((module[:module.index('const {cast,count}')]+inspect).encode())
    subprocess.run(['node',folder/'bottom.mjs',d.PRIVATE,folder/'room.json',OUT/'underside.json'],check=True)


def undersides():
    faces=load(OUT/'underside.json')
    assert len(faces)==8
    def span(face,axis):
        values=[p[axis]for p in face['points']]
        return min(values),max(values)
    overlaps=[]
    for a in faces:
        if a['material']!='flSteel':
            continue
        for b in faces:
            if b['material']!='apShadow':
                continue
            lengths=[]
            for axis in (0,2):
                u,v=span(a,axis),span(b,axis)
                lengths.append(round(1000*(min(u[1],v[1])-max(u[0],v[0])),4))
            if min(lengths)>0:
                overlaps.append(lengths)
    assert overlaps==[[9,86]]*4
    return dict(heightMm=723,overlapMm=overlaps)


def diagnose(report):
    old=load(HISTORY/'comparison.json')
    split=read(OUT/'parts.json.gz')
    counts={'original':Counter(),'additional':Counter()}
    detail={}
    for p in crest.PARTS:
        source,trial=mask_pair(p)
        for mode,rows in source['masks'].items():
            label=p+'-'+mode
            current=report['masks'][label]['all']['hidden']
            previous=old['masks'][label]['all']['hidden']
            assert set(previous)<=set(current)
            assert len(current)==19 and set(current)==set(split['arms'][mode])
            for key in current:
                assert trial['masks'][mode][key]['body']==0
                initial=rows[key]
                parts={kind:r[mode][key] for kind,r in split.items()}
                phase='original'if key in previous else 'additional'
                visible=lambda name:parts[name]['body']>0
                same=lambda name:parts[name]['bodyHash']==initial['bodyHash']
                if same('arms'):
                    cause='arms'
                elif same('head'):
                    cause='head'
                else:
                    cause='combined'
                if phase=='original':
                    assert cause!='combined'
                    if cause=='arms':
                        assert not visible('nonArm') and not visible('glove')
                    else:
                        assert key=='east/-180/a2/CC' and mode=='narrow'
                        assert initial['body']==19 and parts['hat']['body']==11
                counts[phase][cause]+=1
                if p=='equipped':
                    detail[mode+'/'+key]=dict(coverage=initial['body'],phase=phase,cause=cause,
                                             components={k:r['body']for k,r in parts.items()})
    assert counts['original']==dict(arms=58,head=2)
    assert sum(counts['additional'].values())==92
    return dict(counts={k:dict(v)for k,v in counts.items()},equipped=detail)


def verify(write=False,partial=False):
    report,groups=physical()
    compare_masks(report,groups)
    report.update(private=True,studySource=sha256(d.SCRIPT.read_bytes()).hexdigest(),photos=d.photo_report(),
                  underside=undersides(),fragments=diagnose(report),camera=check_camera(groups),cameraSha256=sha256((OUT/'sight.json.gz').read_bytes()).hexdigest(),partsSha256=sha256((OUT/'parts.json.gz').read_bytes()).hexdigest())
    if partial:
        print(report['coverage'],report['fragments']['counts'],report['visits']['nearerRangeMm'])
        return
    report.update(timing=d.timings(),timingSha256=sha256((OUT/'timing.json.gz').read_bytes()).hexdigest())
    dest=OUT/'comparison.json'
    if write:
        dest.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    else:
        assert load(dest)==report
    print('Verified the private returns, 69,724 cross sections, 432 shots, 6,656 paired masks and 152 fragment checks.')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=('capture','measure','verify'))
    parser.add_argument('--publication',type=Path,default=WORK.parent/'daypost-live')
    args=parser.parse_args()
    pub=args.publication.resolve()
    if args.task=='capture':
        capture(pub)
        verify(partial=True)
    elif args.task=='measure':
        timing(pub)
        verify(write=True)
    else:
        verify()
