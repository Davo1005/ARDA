"""Produce the Foldline timeline, matched native-colour photographs and solid checks."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
MODES=('360-on','800-off'); EDS=('before','after')
def read(p):return json.loads(gzip.decompress(p.read_bytes())if p.suffix=='.gz'else p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def window(values):
    ticks=[i for i,v in enumerate(values)if v]
    return dict(first=ticks[0]if ticks else None,firstThree=next((t for t in ticks if t+3<=len(values)and all(values[t:t+3])),None),sustained=next((t for t in ticks if all(values[t:])),None),visibleTicks=len(ticks))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);ap.add_argument('action',choices=['prior-plans','plans','seal']);a=ap.parse_args()
    eds=('before',)if a.action=='prior-plans'else EDS;w=a.workspace;out=w/'sealed';out.mkdir(exist_ok=True);paths=dict(zip(eds,(a.before,a.after)))
    d={e:{m:read(w/e/(m+'.json'))for m in MODES}for e in eds}
    native={e:read(p)for e,p in paths.items()};summary={};series={};controls={};photos={};infos={}
    for e in eds:
        summary[e]={};series[e]={};controls[e]={};meta=infos[e]={}
        for field,g in [('frames','moving'),('controls','control')]:
            for f in native[e][field]:
                for fix in (('occupied','duel')if f['sh']=='a8'else('occupied',)):
                    key=f"{g}/{f['pose']}/{f['side']}/{fix}";shot=f['shots'][fix]
                    meta.setdefault(key,[]).append(dict(x=f['camera']['x'],z=f['camera']['z'],yaw=f['camera']['yaw'],offsetMm=f['offsetMm'],sweep=f['sweep'],tick=f['tick'],recipient=shot['recipient'],damage=shot['damage'],direct=shot['direct'],entryM=shot['targetEntryM'],firstSolidM=shot['firstSolidM']))
        for mode in MODES:
            q=d[e][mode];assert q['revision']==native[e]['revision'] and len(q['measured'])==len(set(q['alias'].values()))
            summary[e][mode]={};series[e][mode]={};controls[e][mode]={}
            for group,fs in meta.items():
                gr,actors,stance,idx,side,fix=group.split('/'); pose='/'.join((actors,stance,idx))
                keys=[group+'/'+str(f['tick'])for f in fs]
                vals=[q['measured'][q['alias'][key]]for key in keys];series[e][mode].update(zip(keys,vals))
                if gr=='control':
                    controls[e][mode][pose]=dict(body=vals[0][0],onBodyRGB=vals[0][4],shot=fs[0]['recipient'])
                else:
                    v=window([r[4]for r in vals]); summary[e][mode][group]=dict(body=window([r[0]for r in vals]),onBodyRgb=v,actualDamage=window([r['recipient']==actors.split('>')[1]for r in fs]))
                if pose not in ('a8>c8/SS/16','a8>c8/CC/102','a8>c8/SC/102','a1>c8/SS/16','a2>c2/SS/105'):continue
                marks={}
                def mark(t,n):
                    if t is not None:marks.setdefault(t,[]).append(n)
                if gr=='control':mark(0,'static witness')
                elif fix=='duel' or pose=='a8>c8/SS/16':
                    first=v['first'];steady=v['sustained']
                    if first is None:mark(0,'hidden start');mark(len(fs)-1,'hidden endpoint')
                    else:
                        mark(first,'first body colour')
                        if first:mark(first-1,'preceding first sight')
                        if steady!=first:
                            mark(steady,'first sustained')
                            if steady:mark(steady-1,'preceding sustained sight')
                        if steady is None and first is not None:mark(len(fs)-1,'hidden endpoint')
                for t,flags in marks.items():photos.setdefault((mode,keys[t]),{})[e]=flags
    plans={e:{m:{}for m in MODES}for e in eds};pictures=[]
    for (mode,key),labels in sorted(photos.items()):
        g=key.rsplit('/',1)[0];t=int(key.rsplit('/',1)[1]);rec=dict(mode=mode,key=key,tick=t,labels=labels,files={},measurements={})
        for e in eds:
            canonical=d[e][mode]['alias'][key];name=mode+'-'+canonical.replace('/','-').replace('>','-to-')
            plans[e][mode][name]=canonical;rec['files'][e]='photos/'+e+'-'+name+'.png';r=series[e][mode][key];rec['measurements'][e]=dict(bodyPixels=r[0],summedAlpha=r[1],onBodyRgbPixels=r[4],recipient=infos[e][g][t]['recipient'])
        pictures.append(rec)
    for e in eds:
        for m in MODES:write(w/(e+'-'+m+'-plan.json'),plans[e][m])
    if a.action!='seal':return
    for sub in ('photos','inputs','source'):(out/sub).mkdir(exist_ok=True)
    for name in ('capture.py','probe.js','solid.js','fittings.py','report.py','east.py','run.py'):shutil.copyfile(w/name,out/'source'/name)
    for e in eds:
        p=paths[e];z=out/'inputs'/(e+'-frames.json.gz')
        if p.suffix=='.gz':shutil.copyfile(p,z)
        else:z.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
        for mode in MODES:
            for name in plans[e][mode]:shutil.copyfile(w/e/'photos'/(name+'.png'),out/'photos'/(e+'-'+name+'.png'))
    write(out/'coil-photos.json',dict(images=pictures,method='Unannotated game-colour PNGs, paired by tick, shooter, aim, roster and heading. Equally posed east/west starts share an image.'))
    atlas={};indices={};dif=[];paired=0;solids={};aggregate={};compared=0
    for e in eds:
        indices[e]={};solids[e]={};aggregate[e]={}
        for mode in MODES:
            q=d[e][mode];assert q['solidComplete']; indices[e][mode]={}; fitting=read(w/e/(mode+'-fittings.json'))
            assert fitting['revision']==native[e]['revision'];solids[e][mode]=dict(locker=q['locker'],positiveUnique=len(q['solid']),actualProfile=fitting,fullEnvelope=q['solid'],renderAliases=q['alias'])
            for k,r in series[e][mode].items():
                indices[e][mode][k]=atlas.setdefault(tuple(r),len(atlas))
                if e=='after':
                    paired+=1;b=series['before'][mode][k]
                    if r!=b:dif.append(dict(mode=mode,pose=k,beforeIndex=atlas[tuple(b)],afterIndex=atlas[tuple(r)],fields=[q['fields'][i]for i,value in enumerate(r)if value!=b[i]]))
            counts={}
            for side in ('west','east'):
                for fix in ('occupied','duel'):
                    cases=[v for k,v in summary[e][mode].items()if k.endswith('/'+side+'/'+fix)and '/SC/102/'not in k]
                    assert len(cases)==31
                    ticks=[val['onBodyRgb']['first'] for val in cases if val['onBodyRgb']['first']is not None]
                    counts[side+'/'+fix]=dict(cases=31,seen=len(ticks),firstTickRange=[min(ticks),max(ticks)]if ticks else None,sustained=sum(v['onBodyRgb']['sustained']is not None for v in cases))
            a1=[r for k,r in controls[e][mode].items()if k.startswith('a1>')];a2=[r for k,r in controls[e][mode].items()if k.startswith('a2>')]
            assert len(a1)==28 and len(a2)==4
            counts['static']=dict(a1Cases=28,a1Body=sum(r['body']>0 for r in a1),a1Colour=sum(r['onBodyRGB']>0 for r in a1),a2Cases=4,a2Body=sum(r['body']>0 for r in a2),a2Colour=sum(r['onBodyRGB']>0 for r in a2))
            counts['solid']=dict(positiveOriginalFrames=len(q['solid']),uniqueWithAnyFullEnvelopePixelLoss=sum(v[2]>0 for v in q['solid'].values()),uniqueWithFullEnvelopeColourLoss=len(fitting['fullEnvelopeLostColour']),uniqueWithAnyAuthoredProfileReduction=len(fitting['addedAuthoredCoreDifferences']))
            aggregate[e][mode]=counts
    write(out/'coil-frames.json',dict(fields=d['before'][MODES[0]]['fields'],atlas=list(atlas),samples=indices,native=infos))
    write(out/'coil-solid.json',dict(method='For every unique nonzero body-alpha pose, render original scene plus (i) an unbroken 0.9 × 1.85 × 0.65 m command envelope and (ii) closed independent primitives for its actual authored solid volumes. The latter reconstructs the iron shell, full rubber foot, top cap and both sets of three side trims, inset 0.00002 local per face. This distinguishes sight around a physically recessed edge from sight through rendered material. For each nonzero sample the shader, camera, depth, all other scene geometry and roster are unchanged. The full cuboid loss is tested with on-body RGB after removing the diagnostic, explicitly matched by destination pixel. FirstSolidM in the native timeline applies only to the signed aim ray and is independent of actor silhouette width.',fullEnvelopeFields=['remainingBodyPixels','remainingBodyMaskSha256','wholePixelsLost','anyReducedPixels','summedAlphaLost','exampleOriginalPixels_packed256'],results=solids))
    write(out/'coil-step.json',dict(revisions={e:native[e]['revision'] for e in eds},serverHashes={e:native[e]['serverSha256']for e in eds},modes=list(MODES),ticks=[0,15],rateHz=60,mainSignedAngles=31,supplementaryMovingAngle='a8>c8/SC/102, +410 mm',staticControls=32,pairedSamples=paired,actualUnique={e:{m:len(d[e][m]['measured'])for m in MODES}for e in eds},method='Every signed +offset uses the archived chord or tangent formula with a native per-tick local camera. Remote actors use the published interpolation and Wayfinder model. Full room and isolated duel, 4500 ms + tick/60 s. Alpha excludes boot shadows and preserves depth of other actors and scene. Natural RGB counts only target-on/off colour changes overlapping the nonzero alpha mask at the same pixel, with retained boot shadows. Smoothed 360×204 and native 800×450, High. First and sustained run from tick 0, sustained requires every remaining tick through 15. Scene changes are matched by key. Native victim and magnitude are independent of RGB.',summary=aggregate,groups=summary,static=controls,changes=dif,changedFrames=len(dif),changedBodyMasks=sum('bodyAlphaSha256'in row['fields']for row in dif),changedOnBodyRgbCounts=sum('onBodyRGBPixels'in row['fields']for row in dif),changedOnBodyRgbHashes=sum('onBodyRgbDeltaSha256'in row['fields']for row in dif),timelines='coil-frames.json',photos='coil-photos.json',solids='coil-solid.json',longEast='coil-east.json',files={p.relative_to(out).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size)for p in sorted(out.rglob('*'))if p.is_file()and p.name!='coil-step.json'}))
    print('SEALED',paired,'labelled comparisons;',len(dif),'changed;',len(pictures),'photo pairs',flush=True)
if __name__=='__main__':main()
