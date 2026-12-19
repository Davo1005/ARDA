"""Seal A3 timelines and per-pixel C3 snapshot comparisons with matched natural photos."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
from PIL import Image
MODES=('360-on','800-off');EDS=('before','after');POLICIES=('ideal','c1-late','c1-drop','room-late','room-drop')
def read(p):return json.loads(gzip.decompress(p.read_bytes())if p.suffix=='.gz'else p.read_bytes())
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interval(values):
    seen=[i for i,v in enumerate(values)if v]
    return dict(first=seen[0]if seen else None,firstThree=next((i for i in seen if i+3<=len(values)and all(values[i:i+3])),None),sustained=next((i for i in seen if all(values[i:])),None),visible=len(seen))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);ap.add_argument('action',choices=('plans','prior','seal'));a=ap.parse_args()
    w=a.workspace;out=w/'sealed';out.mkdir(exist_ok=True);editions=('before',)if a.action=='prior'else EDS;inputs=dict(zip(editions,(a.before,a.after)));frames={e:read(p)for e,p in inputs.items()};captures={};second={};timeline={};summary={};atlas={};indices={};changed=[];secondDiff=[];events={};commonA3={};secondTimeline={};rawOnly={}
    for e in editions:
        captures[e]={};second[e]={};timeline[e]={};summary[e]={};indices[e]={};commonA3[e]={};secondTimeline[e]={};rawOnly[e]={}
        for m in MODES:
            c=read(w/e/(m+'.json'));assert len(c['measured'])==c['unique']and c['revision']==frames[e]['revision'];captures[e][m]=c;s=second[e][m]=read(w/e/(m+'-second.json'));assert s['revision']==c['revision']
            cs=secondTimeline[e][m]={};timeline[e][m]={};summary[e][m]={};groups=indices[e][m]={};commonA3[e][m]={};rawOnly[e][m]=[]
            for k,ref in c['alias'].items():
                row=c['measured'][ref];groups[k]=atlas.setdefault(tuple(row),len(atlas))
                if not row[0]and row[3]:rawOnly[e][m].append([k,row[3],row[5]])
                if e=='after'and groups[k]!=indices['before'][m][k]:changed.append([m,k,indices['before'][m][k],groups[k]])
            for side in ('left','right'):
                for stance in ('SS','SC','CS','CC'):
                    g=side+'/'+stance;sel=[f for f in frames[e]['frames']if f['side']==side and f['posture']==stance];data=timeline[e][m][g]={};sm=summary[e][m][g]={};cs[g]={};commonA3[e][m][g]={}
                    assert [f['tick']for f in sel]==list(range(len(sel)))
                    def event(t,policy,label):
                        if t is not None and 0<=t<len(sel):events.setdefault((m,g+'/'+policy+'/'+str(t)),set()).add(label)
                    for policy in POLICIES:
                        rr=[];vals=[]
                        for f in sel:
                            key=f"{g}/{policy}/{f['tick']}";row=c['measured'][c['alias'][key]]
                            vals.append(row[4]);rr.append(dict(tick=f['tick'],bodyPixels=row[0],alphaSum=row[1],onBodyRGB=row[4],recipient=f['shot']['recipient'],damage=f['shot']['damage']))
                        data[policy]=rr;win=interval(vals);sm[policy]=dict(onBodyRGB=win,body=interval([r['bodyPixels']for r in rr]),firstServerHit=next((f['tick']for f in sel if f['shot']['recipient']=='a3'),None))
                        if stance in ('SS','CS'):
                            for name,t in [('first',win['first']),('sustained',win['sustained'])]:
                                if t is not None:
                                    event(t,policy,'A3 '+name)
                                    if t>0:event(t-1,policy,'before A3 '+name)
                    for kind in ('late','drop'):
                        r2=[]
                        for f in sel:
                            t=f['tick'];ck=f'{g}/{kind}/{t}'
                            if ck not in s['comparisons']:continue
                            row=s['comparisons'][ck];obs=s['measurements'][row['measurement']]
                            r2.append(dict(tick=t,**{k:v for k,v in row.items()if k!='measurement'},**obs))
                            if e=='after':
                                base=second['before'][m];ref=base['comparisons'][ck]['measurement']
                                if base['measurements'][ref]!=obs:secondDiff.append([m,ck])
                        cs[g][kind]=r2
                        commonA3[e][m][g][kind]=[t for t in range(len(sel))if c['measured'][c['alias'][f'{g}/c1-{kind}/{t}']]!=c['measured'][c['alias'][f'{g}/room-{kind}/{t}']]]
                        if r2 and ((g=='left/SS' and kind=='late')or(g=='right/CS'and kind=='drop')):
                            peak=max(r2,key=lambda v:v['bodyRgbContributionChanged']);t=peak['tick']
                            if peak['bodyRgbContributionChanged']:
                                for policy in ['ideal','c1-'+kind,'room-'+kind]:event(t,policy,'C3 '+kind+' peak')
    plans={e:{m:{}for m in MODES}for e in editions};pics=[]
    for (m,key),labels in sorted(events.items()):
        side,stance,policy,t=key.split('/');t=int(t);rec=dict(mode=m,side=side,posture=stance,delivery=policy,tick=t,labels=sorted(labels),files={},crop={},cropBox={},c3Crop={},c3Box={})
        for e in editions:
            c=captures[e][m];alias=c['alias'][key];name=m+'-'+alias.replace('/','-');plans[e][m][name]=alias;rec.setdefault('sourceNames',{})[e]=name
        pics.append(rec)
    for e in editions:
        for m in MODES:write(w/(e+'-'+m+'-plan.json'),plans[e][m])
    if a.action!='seal':return
    src=out/'source';src.mkdir(exist_ok=True);pictures=out/'photos';pictures.mkdir(exist_ok=True);z=out/'inputs';z.mkdir(exist_ok=True)
    for name in ('capture.py','probe.js','report.py','run.py'):shutil.copyfile(w/name,src/name)
    for e,p in inputs.items():
        target=z/(e+'-frames.json.gz')
        if p.suffix=='.gz':shutil.copyfile(p,target)
        else:target.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
    saved=set()
    for pic in pics:
        m=pic['mode'];side=pic['side'];stance=pic['posture'];policy=pic['delivery'];t=pic['tick'];g=side+'/'+stance;key=f'{g}/{policy}/{t}'
        for e in editions:
            name=pic['sourceNames'][e];original=w/e/'photos'/(name+'.png');ref=captures[e][m]['alias'][key];rect=captures[e][m]['roi'][ref];base=e+'-'+name
            full=(m=='360-on' and g=='left/SS')or (m=='800-off'and g=='right/CS'and policy in ('ideal','room-late','room-drop')) or any('C3'in s for s in pic['labels'])
            with Image.open(original)as im:
                x,y,dx,dy=rect;roi=(max(0,x-6),max(0,y-6),min(im.width,x+dx+6),min(im.height,y+dy+6));p=pictures/(base+'-a3.png')
                if p not in saved:im.crop(roi).save(p,optimize=True);saved.add(p)
                pic['crop'][e]='photos/'+p.name;pic['cropBox'][e]=list(roi)
                if full:
                    p=pictures/(base+'.png')
                    if p not in saved:
                        opaque=im.mode=='RGBA' and im.getchannel('A').getextrema()==(255,255)
                        (im.convert('RGB') if opaque else im).save(p,format='PNG',optimize=True);saved.add(p)
                    pic['files'][e]='photos/'+p.name
                for kind in ['late','drop']:
                    if 'C3 '+kind+' peak'not in pic['labels']:continue
                    sm=next(v for v in secondTimeline[e][m][g][kind]if v['tick']==t);bounds=sm['box']
                    if bounds:
                        l,top,r,bottom=bounds;roo=(max(0,l-3),max(0,top-3),min(im.width,r+3),min(im.height,bottom+3));p=pictures/(base+'-c3-'+kind+'.png')
                        if p not in saved:im.crop(roo).save(p,optimize=True);saved.add(p)
                        pic['c3Crop'][e]='photos/'+p.name;pic['c3Box'][e]=list(roo)
        pic.pop('sourceNames')
    write(out/'rosevault-photos.json',dict(images=pics,method='Each native, unscaled A3 crop uses the positive-control bounds plus a six-pixel margin. C3 crops span the actual altered body-colour area at the labelled evidence frame. Unmarked full PNGs are supplied for selected standing/crouched transitions and C3 evidence. Identical case inputs share one render.'))
    names=captures['before'][MODES[0]]['fields'];write(out/'rosevault-frames.json',dict(fields=names,atlas=list(atlas),samples=indices,rawPositiveWhileBodyHidden=rawOnly))
    write(out/'rosevault-c3.json',dict(timeline=secondTimeline,changedAcrossEditions=secondDiff,method='Each entry compares an isolated C1 delivery with the complete-room delivery of the same type at the same tick. A3, C1 and all other visible actors have identical rendering fields between the matched controls except C3. Split RGB body contribution is the channel difference between natural photographs with C3 present and with its body suppressed, keeping all actors’ original boot shadows in both. Subtract those signed contributions across the two histories. bodyRgbContributionChanged counts screen pixels with any changed contribution; box is in exclusive right/bottom coordinates, and example reports x,y,peak component difference.'))
    peaks={};details={}
    for e in editions:
        peaks[e]={};details[e]={}
        for m in MODES:
            p=peaks[e][m]={}
            for side in ('left','right'):
                for st in ('SS','SC','CS','CC'):
                    g=f'{side}/{st}';p[g]={}
                    for kind in ('late','drop'):
                        rows=secondTimeline[e][m][g][kind]
                        v=max(rows,key=lambda x:x['bodyRgbContributionChanged'])
                        p[g][kind]=dict(peakTick=v['tick'],peakChangedBodyRgbPixels=v['bodyRgbContributionChanged'],firstBodyChange=next((r['tick']for r in rows if r['bodyRgbContributionChanged']),None),lastBodyChange=next((r['tick']for r in reversed(rows)if r['bodyRgbContributionChanged']),None),positiveMeasuredTicks=sum(r['bodyRgbContributionChanged']>0 for r in rows))
            details[e][m]=dict(labels=len(indices[e][m]),distinctInputs=captures[e][m]['unique'],secondComparisons=len(second[e][m]['comparisons']),secondDistinctInputs=len(second[e][m]['measurements']))
    write(out/'rosevault-snapshot.json',dict(revisions={e:frames[e]['revision']for e in editions},serverHashes={e:frames[e].get('serverSha256')for e in editions},frameRateHz=60,labelsCompared=sum(len(v)for v in indices['after'].values()),changedRows=len(changed),changes=changed,secondChanges=len(secondDiff),sampling=details,timeline=timeline,visibility=summary,secondMoverId='c3',secondMoverPeak=peaks,isolatedVsRoomDifferencesForA3=commonA3,definition='A3 is the native damage recipient when C5 aims at A7. SS/SC/CS/CC identify C5 and intended A7 postures. First is earliest strictly positive on-body RGB tick. firstThree requires three successive positive ticks; sustained requires positive samples through tick 30. The target A3 and other actors retain their boot shadows in natural negative controls. Rendering uses the published local scope and ideal 20 Hz packet simulation, using each supplied delivery history in turn. C1 is always present, including when a snapshot is skipped.',frames='rosevault-frames.json',secondMover='rosevault-c3.json',photos='rosevault-photos.json',files={p.relative_to(out).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size)for p in sorted(out.rglob('*'))if p.is_file()and p.name!='rosevault-snapshot.json'}))
    print('SEALED',len(changed),'changed A3 records',len(secondDiff),'changed C3 records',len(pics),'paired photos',flush=True)
if __name__=='__main__':main()
