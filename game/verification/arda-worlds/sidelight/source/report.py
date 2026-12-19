"""Summarize per-tick body and RGB changes and select natural-colour photographs."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
MODES=('360-off','360-on','800-off')
SIDES=('left','right')
POSES=('SS','SC','CS','CC')
KINDS=('live','native','held-c1','omit-c1')
def content(p):return gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes()
def rd(p):return json.loads(content(p))
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interval(seq,i):
    ticks=[t for t,r in enumerate(seq)if r[i]>0]
    sustained=next((t for t in ticks if all(r[i]>0 for r in seq[t:])),None)
    three=next((t for t in ticks if len(seq[t:t+3])==3 and all(r[i]>0 for r in seq[t:t+3])),None)
    return dict(first=ticks[0] if ticks else None,firstThreeConsecutive=three,sustainedToEnd=sustained,visibleTicks=len(ticks),last=ticks[-1]if ticks else None,lastTickValue=seq[-1][i])
def series(rows,side,stance,kind,end):
    return [rows[f'{side}/{stance}/{kind}/{i}']for i in range(end+1)]
def plans(report,mode,end):
    out={};events={}
    for side in SIDES:
        s=series(report['rows'],side,'SS','live',end);first=interval(s,4)['first']
        if first is None:raise ValueError('No full-colour onset in standing series')
        if first<1:raise ValueError('Unexpected tick-zero visibility')
        for label,t,kind in [('last-hidden',first-1,'live'),('first-colour',first,'live'),('clear',end,'live'),('held-at-clear',end,'held-c1'),('omitted-at-first',first,'omit-c1')]:
            name=f'{mode}-{side}-{label}';out[name]=f'{side}/SS/{kind}/{t}';events[name]={'side':side,'label':label,'tick':t,'kind':kind,'stance':'SS','mode':mode}
    for side in SIDES:
        s=series(report['rows'],side,'CS','live',end);first=interval(s,4)['first']
        if first is None or first<1:raise ValueError('Missing crouched onset')
        for label,t in [('last-hidden',first-1),('first-colour',first)]:
            name=f'{mode}-{side}-crouched-{label}';out[name]=f'{side}/CS/live/{t}';events[name]=dict(side=side,label=label,tick=t,kind='live',stance='CS',mode=mode)
    return out,events
def main():
    a=argparse.ArgumentParser();a.add_argument('workspace',type=Path);a.add_argument('posesBefore',type=Path);a.add_argument('posesAfter',type=Path);a.add_argument('action',choices=('plans','seal'));args=a.parse_args()
    w=args.workspace;out=w/'sealed';out.mkdir(exist_ok=True);eds=('before','after');poses={e:rd(p)for e,p in zip(eds,[args.posesBefore,args.posesAfter])};end=poses['before']['lastTick']
    revision={e:p['revision']for e,p in poses.items()};assert end==poses['after']['lastTick']
    if args.action=='plans':
        for mode in ('360-on','800-off'):
            # Use baseline tick labels for both builds so interactive pairs are exactly aligned.
            plan,_=plans(rd(w/'before'/(mode+'.json')),mode,end);wr(w/(mode+'-plan.json'),plan)
        return
    registry={};phaseTables={};beforeRows={};changes=[];summ={};screens=[];crouchedPhotos=[];stillMoving={};caseCount=0
    for e in eds:
        summ[e]={};phaseTables[e]={}
        for mode in MODES:
            m=rd(w/e/(mode+'.json'));assert m['revision']==revision[e];data=m['rows'];phaseTables[e][mode]={};q=summ[e][mode]={}
            for side in SIDES:
                q[side]={}
                for stance in POSES:
                    group=q[side][stance]={}
                    for kind in KINDS:
                        seq=series(data,side,stance,kind,end)
                        group[kind]=dict(body=interval(seq,0),naturalRgb=interval(seq,3),rgbOnBody=interval(seq,4),maximumRgbPixelsOffBody=max(r[3]-r[4] for r in seq))
                        for tick,row in enumerate(seq):
                            k=f'{side}/{stance}/{kind}/{tick}';v=tuple(row)
                            phaseTables[e][mode][k]=registry.setdefault(v,len(registry))
                            if e=='before':beforeRows[mode,k]=row
                            elif row!=beforeRows[mode,k]:
                                changes.append(dict(mode=mode,pose=k,before=beforeRows[mode,k],after=row))
                        if e=='after':caseCount+=len(seq)
    cols=m['fields'];frames={}
    for e,d in poses.items():
        frames[e]=[]
        for f in d['frames']:
            live=next(x for x in f['renderActors']if x['id']=='c1');native=next(x for x in f['actors']if x['id']=='c1')
            frames[e].append(dict(side=f['side'],posture=f['posture'],tick=f['tick'],timeMs=f['timeMs'],camera=f['camera'],
                nativeC1={k:native[k]for k in ('x','y','z','yaw','walkPhase','walkAmount')},renderC1={k:live[k]for k in ('x','y','z','yaw','walkPhase','walkAmount')},
                shot=f['shot'],controls=f['controls']))
    wr(out/'rosevault-frames.json',dict(revisions=revision,frameRateHz=poses['before']['frameRateHz'],inputDigests=dict(zip(eds,[hashlib.sha256(content(p)).hexdigest()for p in (args.posesBefore,args.posesAfter)])),method='Each canonical row denotes side/posture/fixture/tick. Table IDs index the metric atlas below. RGB is max absolute channel difference per pixel with A3 body drawable versus body suppressed; all boot shadows, yaw, light, clock and bystanders are identical within each pair. Nonzero body alpha is separately measured with every boot shadow suppressed.',atlasFields=cols,atlas=list(registry),rowIds=phaseTables,poseFrames=frames))
    from PIL import ImageFont
    def font(size):
        for n in ('DejaVuSans.ttf','segoeui.ttf'):
            try:return ImageFont.truetype(n,size)
            except OSError:pass
        return ImageFont.load_default(size=size)
    fhead,fsmall=font(17),font(13);photos=out/'photos';photos.mkdir(exist_ok=True)
    for mode in ('800-off','360-on'):
        _,events=plans(rd(w/'before'/(mode+'.json')),mode,end)
        meta={e:rd(w/e/(mode+'-photos.json'))for e in eds}
        for side in SIDES:
            labels=['last-hidden','first-colour','clear','held-at-clear','omitted-at-first'];sheet=Image.new('RGB',(1000,len(labels)*205+43),'#16252e');sdraw=ImageDraw.Draw(sheet)
            sdraw.text((10,9),f'Rosevault   |   C1 {side} from C5   |   standing C5 and A7   |   {mode}',font=fhead,fill='#f1f1e1')
            for i,label in enumerate(labels):
                name=f'{mode}-{side}-{label}';event=events[name];rec=dict(event);files={}
                for j,e in enumerate(eds):
                    name2=f'{e}-{name}.png';source=w/e/(name+'.png');shutil.copy2(source,photos/name2);files[e]='photos/'+name2
                    im=Image.open(source).convert('RGB');m=meta[e][name];l,t,bw,bh=m['box'];crop=im.crop((l-3,t-3,l+bw+3,t+bh+3));cb=ImageDraw.Draw(im);cb.rectangle((l-3,t-3,l+bw+2,t+bh+2),outline='#eab654',width=1)
                    x=j*500;y=43+i*205;sdraw.text((x+4,y),('Turnback'if e=='before'else'Sidelight')+f"   |   tick {event['tick']}   |   "+label,font=fsmall,fill='#edf1e5')
                    im.thumbnail((310,174),Image.Resampling.LANCZOS);sheet.paste(im,(x+4,y+23));crop.thumbnail((155,115),Image.Resampling.NEAREST)
                    # Enlarge actual destination pixels using nearest-neighbour sampling.
                    z=max(1,min(4,148//crop.width,110//crop.height));sheet.paste(crop.resize((crop.width*z,crop.height*z),Image.Resampling.NEAREST),(x+325,y+24))
                    sdraw.text((x+325,y+143),str(len(m['alpha']))+' body px',font=fsmall,fill='#ddf3e3');sdraw.text((x+325,y+163),str(len(m['rgb']))+' RGB px',font=fsmall,fill='#ddf3e3')
                rec['files']=files;rec['measurements']={e:dict(bodyPixels=len(meta[e][name]['alpha']),naturalRgbPixels=len(meta[e][name]['rgb']),roi=meta[e][name]['box']) for e in eds};screens.append(rec)
            sheet.save(out/f'rosevault-{side}-{mode}.jpg',quality=92,optimize=True)
        for name,event in events.items():
            if event['stance']!='CS' or any(name not in meta[e] for e in eds):continue
            entry=dict(event);entry['files']={};entry['measurements']={}
            for e in eds:
                source=w/e/(name+'.png');filename=f'{e}-{name}.png';shutil.copy2(source,photos/filename)
                item=meta[e][name];entry['files'][e]='photos/'+filename
                entry['measurements'][e]=dict(bodyPixels=len(item['alpha']),naturalRgbPixels=len(item['rgb']),roi=item['box'])
            crouchedPhotos.append(entry)
    wr(out/'rosevault-crouched-photos.json',dict(revisions=revision,images=crouchedPhotos))
    wr(out/'rosevault-photos.json',dict(revisions=revision,labels=['before = Turnback','after = Sidelight'],subjects='Unmarked natural-colour PNGs, normal 1x. The optional JPEG sheets add only an external locator, crop and text.',images=screens))
    srcdir=out/'source';srcdir.mkdir(exist_ok=True)
    for f in ('probe.js','capture.py','report.py','run.py'):
        shutil.copyfile(w/f,srcdir/f)
    inputs=out/'inputs';inputs.mkdir(exist_ok=True)
    for e,p in zip(eds,(args.posesBefore,args.posesAfter)):(inputs/(e+'-frames.json.gz')).write_bytes(gzip.compress(content(p),mtime=0))
    noise=[];packed=list(registry)
    for e in eds:
        for mode,rs in phaseTables[e].items():
            for k,aid in rs.items():
                row=packed[aid]
                if row[0]==0 and row[3]>0:noise.append(dict(edition=e,mode=mode,pose=k,rawRGB=row[3],onBodyRGB=row[4],peakChannelChange=row[5],bodyPixels=row[0]))
    repeat=rd(w/'rgb-repeat.json') if (w/'rgb-repeat.json').exists() else []
    wr(out/'rosevault-rgb-controls.json',dict(rawRgbWithoutAnyBodyCoverage=noise,independentHeldTickRepeats=repeat,method='Repeated standing, held-C1 left profiles at ticks 16 through 18 in a fresh browser three times per build. Left and right held stances share exactly the same pose/time. RGB-on-body requires both a changed natural colour and a nonzero independently captured body sample at the same pixel.'))
    wr(out/'rosevault-step.json',dict(revisions=revision,ticks=[0,end],rateHz=60,drivenTicks=poses['before']['drivenTicks'],definition='First is the earliest strictly positive destination sample. firstThreeConsecutive requires three successive visible frames from that tick; sustainedToEnd requires every subsequent frame through the last observed tick to remain visible. All ticks are measured from the start, not a dwell-duration extrapolation.',method='C5 keeps native yaw aimed at A7 while stationary A3 intercepts. Stance order is C5 then A7; A3 and moving C1 stand. Live uses published client interpolation on native 20 Hz snapshots, with animation evaluated at 4500 + tick*1000/60 ms. Native uses 60 Hz physics feet with distance-derived gait. Held-C1 restores its start pose at every tick; omit-C1 removes only that teammate. All tests use the High WebGL renderer.',comparedRows=caseCount,changedRows=len(changes),changes=changes,summary=summ,data='rosevault-frames.json',photos='rosevault-photos.json',records={p.relative_to(out).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size)for p in sorted(out.rglob('*'))if p.is_file()and p.name!='rosevault-step.json'}))
    print('SEALED',revision,len(changes),caseCount,flush=True)
if __name__=='__main__':main()
