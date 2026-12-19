"""Build Lastpost's portable trajectories, paired crossing photographs and checksums."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
MODES=('360-on','800-off')
EDS=('before','after')
POLICIES={'ideal':'renderActors','delayed':'delayedActors','dropped':'omittedActors'}
STANCES=('SS','SC','CS','CC')
SIDES=('left','right')
def read(p):return json.loads(gzip.decompress(p.read_bytes())if p.suffix=='.gz'else p.read_bytes())
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interval(values):
    seen=[i for i,v in enumerate(values) if v]
    return dict(first=seen[0]if seen else None,firstThree=next((i for i in seen if i+3<=len(values)and all(values[i:i+3])),None),sustainedToEnd=next((i for i in seen if all(values[i:])),None),visibleTicks=len(seen))
def events(info,annotations):
    first,stable=info['first'],info['sustainedToEnd'];marks={}
    def add(t,s):
        if t is not None:marks.setdefault(t,[]).append(s)
    if first is not None:
        if first>0:add(first-1,'preceding first sight')
        add(first,'first sight')
    if stable is not None and stable!=first:
        if stable>0:add(stable-1,'preceding sustained sight')
        add(stable,'sustained sight')
    return marks
def sortkey(s):
    side,stance,policy,t=s.split('/')
    return (side,stance,policy,int(t))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);ap.add_argument('action',choices=['prior-plans','plans','seal']);a=ap.parse_args();eds=('before',) if a.action=='prior-plans'else EDS
    w=a.workspace;s=w/'sealed';s.mkdir(exist_ok=True);native={e:read(p)for e,p in zip(eds,(a.before,a.after))}
    positions={};inputs=dict(zip(eds,(a.before,a.after)))
    for e in eds:
        positions[e]={}
        for f in native[e]['frames']:
            group=f"{f['side']}/{f['posture']}";c1={}
            for name,field in [('native','actors'),*POLICIES.items()]:
                a1=next(v for v in f[field] if v['id']=='c1')
                c1[name]=[a1[k]for k in ('x','y','z','yaw','walkPhase','walkAmount')]
            positions[e].setdefault(group,[]).append(dict(tick=f['tick'],timeMs=f['timeMs'],actualRecipient=f['hit'],damage=f['shot']['damage'],c1=c1,c1Schedule=f['c1Schedule']))
    cap={e:{m:read(w/e/(m+'.json'))for m in MODES}for e in eds}
    fields=cap['before'][MODES[0]]['fields'];summary={};rows={};decisions={}
    for e in eds:
        summary[e]={};rows[e]={}
        for m in MODES:
            q=cap[e][m];assert q['revision']==native[e]['revision'] and len(q['measured'])==q['unique'] and q['fields']==fields
            rows[e][m]={k:q['measured'][ref]for k,ref in q['alias'].items()};summary[e][m]={}
            for side in SIDES:
                for stance in STANCES:
                    g=f'{side}/{stance}';by=summary[e][m][g]={};pos=positions[e][g];first_hit=next(f['tick']for f in pos if f['actualRecipient']=='a3')
                    for policy in POLICIES:
                        table=[rows[e][m][f"{g}/{policy}/{t}"]for t in range(len(pos))]
                        windows=by[policy]=dict(body=interval([r[0]for r in table]),onBodyRgb=interval([r[4]for r in table]),firstNativeHit=first_hit)
                        windows['firstRgbAfterHitTicks']=windows['onBodyRgb']['first']-first_hit
                        windows['sustainedRgbAfterHitTicks']=windows['onBodyRgb']['sustainedToEnd']-first_hit
                        windows['deltaFirstVsIdeal']=windows['onBodyRgb']['first']-by['ideal']['onBodyRgb']['first']
                        windows['deltaSustainedVsIdeal']=windows['onBodyRgb']['sustainedToEnd']-by['ideal']['onBodyRgb']['sustainedToEnd']
                        # Photograph standing and crouched C5. Keep A7 standing in all
                        # comparison photographs; all four postures remain in the atlas.
                        if stance in ('SS','CS'):
                            for t,labels in events(windows['onBodyRgb'],None).items():
                                decisions.setdefault((m,f'{g}/{policy}/{t}'),{}).setdefault(e,[]).extend(labels)
    plans={e:{m:{}for m in MODES}for e in eds};images=[]
    for (m,key),labels in sorted(decisions.items()):
        side,stance,policy,t=key.split('/');rec=dict(mode=m,side=side,posture=stance,delivery=policy,tick=int(t),labels=labels,files={},measurements={})
        for e in eds:
            # The canonical key identifies an exactly equal roster, camera and clock.
            alias=cap[e][m]['alias'][key];name=m+'-'+alias.replace('/','-');plans[e][m][name]=alias
            rec['files'][e]='photos/'+e+'-'+name+'.png'
            r=rows[e][m][key];rec['measurements'][e]=dict(bodyPixels=r[0],summedAlpha=r[1],onBodyRgbPixels=r[4],actualRecipient=positions[e][side+'/'+stance][int(t)]['actualRecipient'])
        images.append(rec)
    for e in eds:
        for m in MODES:wr(w/(e+'-'+m+'-plan.json'),plans[e][m])
    if a.action!='seal':return
    for sub in ('source','inputs','photos'):(s/sub).mkdir(exist_ok=True)
    for name in ('capture.py','probe.js','report.py','run.py'):shutil.copyfile(w/name,s/'source'/name)
    for e,p in inputs.items():
        output=s/'inputs'/(e+'-frames.json.gz')
        if p.suffix=='.gz':shutil.copyfile(p,output)
        else:output.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
        for m in MODES:
            for name in plans[e][m]:shutil.copyfile(w/e/'photos'/(name+'.png'),s/'photos'/(e+'-'+name+'.png'))
    wr(s/'rosevault-photos.json',dict(images=images,subjects='Natural 1x screenshots from C5, with A7 standing. The photos cover standing/crouched shooters at the first and sustained onsets including the preceding hidden frames. Truly identical rendered poses share one original PNG. SS, SC, CS, CC in frame measurements refer to C5 and A7; A3 and C1 stand.'))
    atlas={};indices={};changes=[];count=0;raw_only={}
    for e in eds:
        indices[e]={};raw_only[e]={}
        for m in MODES:
            indices[e][m]={};raw_only[e][m]=[]
            for key in sorted(rows[e][m],key=sortkey):
                row=rows[e][m][key];indices[e][m][key]=atlas.setdefault(tuple(row),len(atlas))
                if row[0]==0 and row[3]>0:raw_only[e][m].append([key,row[3],row[5]])
                if e=='after':
                    count+=1;b=rows['before'][m][key]
                    if row!=b:changes.append(dict(mode=m,pose=key,changedFields=[fields[i]for i in range(len(row))if row[i]!=b[i]],beforeIndex=atlas[tuple(b)],afterIndex=atlas[tuple(row)]))
    wr(s/'rosevault-frames.json',dict(fields=fields,atlas=list(atlas),samples=indices,trajectory=positions,actorFields=['x','y','z','yaw','walkPhase','walkAmount'],observation='15 remote players, an exact local shooter camera, destination-pixel alpha and natural colour. C1 is present in all three network schedules: dropped means that one C1 snapshot was skipped.'))
    wr(s/'rosevault-rgb-controls.json',dict(rawRgbWhenBodyFullyHidden=raw_only,method='Destination natural RGB is compared with the A3 body present/absent while retaining every shadow in both passes. First sight counts changed natural pixels that overlap nonzero body alpha. The original game canvas is copied to a separate CPU readback surface.'))
    wr(s/'rosevault-step.json',dict(revisions={e:native[e]['revision']for e in eds},serverSha256={e:native[e]['serverSha256']for e in eds},world='yerevan',rateHz=60,range=[0,30],presentation=['360×204 smoothed','800×450 native'],labelsCompared=count,uniqueRenders={e:{m:cap[e][m]['unique'] for m in MODES}for e in eds},snapshotDelivery=native['before']['c1Delivery'],method='C5 stays at its spawn, sights A7 and hits A3. C1 strafes left or right. Use the native shooter camera and 15 client-interpolated anonymized Wayfinders. High detail at native destination resolution; 360 uses doubled vertical raster samples. Full-colour passes preserve shadows and use a separate readback canvas. Masks keep scenery and bystander depth and remove shadows. Only completely equal clocks, cameras and renderer-relevant roster inputs share a render within one release and display mode.',definitions='First is earliest positive sample; firstThree requires three consecutive measured frames; sustainedToEnd requires all remaining ticks through 30. One tick = 16.67 ms. Native hits were probed independently on every tick, not fired repeatedly through cooldown.',summary=summary,changedFrames=len(changes),changedBodyMasks=sum('bodyAlphaSha256'in r['changedFields']for r in changes),changedOnBodyRgbPixels=sum('onBodyRGBPixels'in r['changedFields']for r in changes),changedOnBodyRgbHash=sum('onBodyRgbDeltaSha256'in r['changedFields']for r in changes),changes=changes,frames='rosevault-frames.json',photos='rosevault-photos.json',rgbControls='rosevault-rgb-controls.json',files={p.relative_to(s).as_posix():dict(sha256=sha(p),bytes=p.stat().st_size)for p in sorted(s.rglob('*'))if p.is_file()and p.name!='rosevault-step.json'}))
    print('SEALED',count,'paired cases,',len(changes),'changed,',len(images),'photo keys',flush=True)
if __name__=='__main__':main()
