"""Seal the west-aisle visibility timelines, independent physical controls and native frames."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
from PIL import Image
MODES=('360-off','360-on','800-off');EDS=('before','after')
def read(p):return json.loads(gzip.decompress(p.read_bytes())if p.suffix=='.gz'else p.read_bytes())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def series(vals):
    runs=[];start=None
    for i, v in enumerate([*vals,0]):
        if v and start is None:start=i
        if not v and start is not None:runs.append([start,i-1]);start=None
    return dict(runs=runs,first=runs[0][0]if runs else None,firstThree=next((a for a,b in runs if b-a>=2),None),visibleTicks=sum(b-a+1 for a,b in runs))
def gzcopy(p,to):
    if p.suffix=='.gz':shutil.copyfile(p,to)
    else:to.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('archive',type=Path);ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);a=ap.parse_args();w=a.workspace;s=w/'sealed';s.mkdir(exist_ok=True)
    for sub in ('source','inputs','photos'):(s/sub).mkdir(exist_ok=True)
    scripts=['common.py','matrix.py','probe.js','parts.js','solid.js','study.py','dense.py','core.py','photos.py','report.py','run.py']
    for name in scripts:shutil.copyfile(w/name,s/'source'/name)
    gzcopy(a.archive,s/'inputs'/'signed-frames.json.gz');frames={}
    for e,p in zip(EDS,(a.before,a.after)):gzcopy(p,s/'inputs'/(e+'-west380.json.gz'));frames[e]=read(p)['frames']
    db={};focus={};timeline={};windows={};short={};control={};geometry={};matrix={};dense={};conditions={};revised={};changes=[];fchanges=[];auxChanges=[];atlas={};photos=[]
    for e in EDS:
        db[e]={};focus[e]={};timeline[e]={};windows[e]={};short[e]={};control[e]={};geometry[e]={};matrix[e]={};conditions[e]={}
        dense[e]=read(w/e/'dense.json')['grids']
        for m in MODES:
            q=read(w/e/(m+'.json'));f=read(w/e/(m+'-focus.json'));c=read(w/e/(m+'-core.json'));fields=q['fields'];revised[e]=q['revision']
            assert len(q['alias'])==2080 and len(q['measured'])==2016 and f['revision']==q['revision']==c['revision']
            real=db[e][m]={k:q['measured'][ref]for k,ref in q['alias'].items()};matrix[e][m]={};focus[e][m]=f;timeline[e][m]={};windows[e][m]={}
            for key,r in real.items():
                matrix[e][m][key]=atlas.setdefault(tuple(r),len(atlas))
                if e=='after' and r!=db['before'][m][key]:
                    b=db['before'][m][key];changes.append(dict(mode=m,key=key,fields=[fields[i]for i in range(len(r))if r[i]!=b[i]],lostColour=bool(b[4]and not r[4]),gainedColour=bool(r[4]and not b[4])))
            for fix in ('duel','occupied'):
                rows=f['groups'][fix];timeline[e][m][fix]=[];seq=[]
                for native in frames[e]:
                    i=native['tick'];entry=rows[str(i)];r=entry['r'];shot=native['shots'][fix]
                    timeline[e][m][fix].append(dict(tick=i,x=native['camera']['x'],yaw=native['camera']['yaw'],alphaPixels=r[0],alphaSum=r[1],onBodyRGB=r[4],recipient=shot['recipient'],firstSolidM=shot['firstSolidM'],alpha=entry['alpha'],rgb=entry['rgb']))
                    seq.append(r[4])
                    if e=='after'and r!=focus['before'][m]['groups'][fix][str(i)]['r']:
                        fchanges.append(dict(mode=m,fixture=fix,tick=i,before=focus['before'][m]['groups'][fix][str(i)]['r'],after=r))
                windows[e][m][fix]=series(seq)
            short[e][m]={}
            for pose in ('CC/16','CC/99','CC/104','SC/102'):
                short[e][m][pose]={fix:[real[f'moving/a8>c8/{pose}/west/{fix}/{t}'][4]for t in range(16)]for fix in ('duel','occupied')}
            control[e][m]=dict(static={k:r[4]for k,r in real.items()if k.startswith('control/')},stationary410duel=real['moving/a8>c8/SC/102/west/duel/0'][:8],stationary410occupied=real['moving/a8>c8/SC/102/west/occupied/0'][:8],positiveCoreTests=c['positiveUnique'],authoredCoreLoss=c['changes'])
            geometry[e][m]={name:{k:dict(values=v['r'][:8],alpha=v['alpha'],onBodyRGB=v['rgb'])for k,v in by.items()}for name,by in f['groups'].items()if name not in ('duel','occupied')}
            if e=='after':
                for treatment,table in geometry[e][m].items():
                    for k,rec in table.items():
                        if rec!=geometry['before'][m][treatment][k]:auxChanges.append([m,treatment,k])
    write(s/'coil-edge-frames.json',dict(fields=fields,atlas=list(atlas),samples=matrix,method='Key: moving/aim/stance/heading index/side/fixture/tick. Tick-zero cases for the two movement directions are labelled independently but share one exact rendered pose.'))
    write(s/'coil-edge-profile.json',dict(diagnostic=geometry,denserGrid=dense,coreEvidence=control,method='core fills the iron shell, rubber foot, cap and six trim boxes with independent closed primitives, inset 0.00002 local units per face. full fills the entire mapped collision cuboid. omitFoot removes only the six rubber foot faces; omitWestGuard removes just frontline-screen-6. Phase offsets are signed eighths of a destination pixel. Position-yaw fixes clock and roster at t13 and uses the indexed position and yaw. All treatments keep native camera positions except explicit controlled perturbations. Positive alpha and RGB data pack 256 times destination pixel index plus alpha/channel maximum.'))
    for m in MODES:
        for pose,fix,ticks in [('CC/99','duel',(13,14,15,16,17)),('CC/99','occupied',(13,14,15)),('CC/16','duel',(12,13,14,15)),('CC/104','duel',(12,13,14,15)),('SC/102','duel',(0,))]:
            for t in ticks:
                name=m+'-'+pose.replace('/','-')+'-'+fix+'-t'+str(t);rec=dict(mode=m,pose=pose,tick=t,fixture=fix,files={},crop={},cropBox={},measurements={})
                for e in EDS:
                    basename=(m+'-'+fix+'-t'+str(t))if pose=='CC/99'else(m+'-'+pose.replace('/','-')+'-t'+str(t))
                    path=w/e/'photos'/(basename+'.png')
                    if pose=='CC/99': rr=focus[e][m]['groups'][fix][str(t)]['r']
                    else:rr=db[e][m][f'moving/a8>c8/{pose}/west/{fix}/{t}']
                    rec['measurements'][e]=dict(alphaPixels=rr[0],alphaSum=rr[1],onBodyRGB=rr[4])
                    with Image.open(path)as im:
                        x,y=im.width//2,im.height//2;rad=round(im.height*.086);box=(x-rad,y-rad,x+rad,y+rad);rec['cropBox'][e]=box
                        shortname=e+'-'+name+'-crop.png';im.crop(box).save(s/'photos'/shortname,optimize=True);rec['crop'][e]='photos/'+shortname
                    if (pose=='CC/99'and fix=='duel'and t<=16 and m.startswith('360'))or(pose=='SC/102'and m=='360-on'):
                        full=e+'-'+name+'.png';shutil.copyfile(path,s/'photos'/full);rec['files'][e]='photos/'+full
                photos.append(rec)
    write(s/'coil-edge-photos.json',dict(images=photos,method='Unmarked natural-colour screenshots. Every crop is from the original native destination size with no upscaling; cropBox is left, top, right, bottom. The main west-duel t13–16 photographs also have a full-frame PNG for both 360-wide configurations.'))
    interpretation=dict(focus='SS/SC/CS/CC denotes shooter then target. +380 mm is CC/99, +432 mm CC/16, +430 mm CC/104 and the independent +410 mm spawn control SC/102. The target body alpha is independently depth tested. The full-colour comparison disables only the target body and retains all boot shadows. onBodyRGB requires a changed natural RGB pixel with positive body alpha at the same destination pixel.',profile='The stock smoothed t14 signal is present in the fully closed authored profile. A geometrically fatter solid cuboid can hide it. Removing the rubber foot restores additional body samples; removing the west guard alone also exposes the t15 phone sample. A dense fixed-frustum grid detects a limb on all three ticks. The stock 360-wide surface undersamples a small real outline as the camera moves.',intervals='FirstThree is the first of three consecutive measured positive frames. runs contains inclusive contiguous tick ranges through tick 45. Independently reset server shots can be blocked before the last renderable limb leaves view.')
    write(s/'coil-edge.json',dict(revisions=revised,comparedFrames=6240,comparedWest380=276,uniqueShortRendersPerMode=2016,frameHz=60,range=[0,45],changes=changes,changedCount=len(changes),lostBodyColour=sum(v['lostColour']for v in changes),gainedBodyColour=sum(v['gainedColour']for v in changes),longChanges=fchanges,diagnosticChanges=auxChanges,timeline=timeline,visibility=windows,shortWindows=short,controls=control,interpretation=interpretation,frames='coil-edge-frames.json',geometry='coil-edge-profile.json',photos='coil-edge-photos.json',files={p.relative_to(s).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size)for p in sorted(s.rglob('*'))if p.is_file()and p.name!='coil-edge.json'}))
    print('SEALED',len(changes),'short differences,',len(fchanges),'focus differences,',len(auxChanges),'diagnostic differences,',len(photos),'photo pairs',flush=True)
if __name__=='__main__':main()
