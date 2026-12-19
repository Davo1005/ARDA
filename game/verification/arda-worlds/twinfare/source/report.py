"""Seal the paired Switchyard study, retaining full comparison hashes and compact native photos."""
import argparse,hashlib,json,shutil,gzip
from pathlib import Path
from PIL import Image
MODES=('360-off','360-on','800-off');EDS=('before','after')
def read(p):return json.loads(p.read_bytes())
def wr(p,d):p.write_text(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n','utf8')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('input',type=Path);args=ap.parse_args();w=args.workspace;s=w/'sealed';s.mkdir(exist_ok=True)
    src=s/'source';pic=s/'photos';src.mkdir(exist_ok=True);pic.mkdir(exist_ok=True)
    for name in ('capture.py','probe.js','scene.js','envelope.js','envelope.py','single.py','dense.py','report.py','run.py'):shutil.copyfile(w/name,src/name)
    shutil.copyfile(args.input,s/'signed-frames.json.gz')
    archives=json.loads(gzip.decompress(args.input.read_bytes()))
    data={e:{m:read(w/e/(m+'.json'))for m in MODES}for e in EDS};changes=[];rollback=[];registry={};series={e:{}for e in EDS};undo={};revisions={e:data[e]['360-on']['revision']for e in EDS}
    masks={e:{}for e in EDS};diag={e:{}for e in EDS};photos=[];native=data['before']['360-on']['native'];names=data['before']['360-on']['fields']
    for e in EDS:
        for mode in MODES:
            d=data[e][mode];assert d['revision']==revisions[e] and len(d['signed'])==384 and d['native']==native
            series[e][mode]={k:registry.setdefault(tuple(v),len(registry))for k,v in d['signed'].items()}
            masks[e][mode]={}
            for family,records in d['families'].items():
                masks[e][mode][family]={k:dict(counts=v['row'][:8],alpha=v['alpha'],rgbOnBody=v['rgbOnBody'],roi=v['roi'])for k,v in records.items()}
            if e=='after':
                assert len(d['withoutSpliceSigned'])==384
                undo[mode]={k:registry.setdefault(tuple(v),len(registry))for k,v in d['withoutSpliceSigned'].items()}
                for k,after in d['signed'].items():
                    b=data['before'][mode]['signed'][k];u=d['withoutSpliceSigned'][k]
                    if b!=after:changes.append(dict(mode=mode,key=k,fields=[names[i]for i in range(len(b))if b[i]!=after[i]],before=series['before'][mode][k],after=series[e][mode][k]))
                    if b!=u:rollback.append(dict(mode=mode,key=k,fields=[names[i]for i in range(len(b))if b[i]!=u[i]],before=series['before'][mode][k],rollback=undo[mode][k]))
        controls={m:read(w/e/(m+'-envelope.json')) for m in ('360-on','360-off')}
        for mode,q in controls.items():
            diag[e][mode]=dict(extent=q['extent'],rows={family:{k:r['row']for k,r in rr.items()}for family,rr in q['groups'].items()})
        diag[e]['noMultisample']=read(w/e/'single-sample.json')['results'];diag[e]['denserGrids']=read(w/e/'dense.json')['grids']
    for m in MODES:
        for group in ('c5/SS/432','c5/SS/378','c5/SS/360','a5/SS/-432'):
            for t in (range(4)if group=='c5/SS/432'else(0,3)):
                key=group+'/'+str(t);name=m+'-'+group.replace('/','-')+'-t'+str(t);row=dict(mode=m,key=key,tick=t,files={},naturalCrop={},cropBox={},measurements={})
                for ed in EDS:
                    q=data[ed][m];dataPath=w/ed/'photos'/(name+'.png')
                    with Image.open(dataPath)as im:
                        # The target stands near the optical axis in every signed shot.
                        # Preserve the exact screen-space crop without enlargement.
                        x,y=im.width//2,im.height//2;extent=round(im.height*.15);box=(x-extent,y-extent,x+extent,y+extent);row['cropBox'][ed]=box
                        cropname=ed+'-'+name+'-crop.png';im.crop(box).save(pic/cropname,optimize=True);row['naturalCrop'][ed]='photos/'+cropname
                    if (m=='360-on'and (group=='c5/SS/432'or group=='a5/SS/-432'))or(m=='360-off'and group=='c5/SS/432'):
                        img=ed+'-'+name+'.png';shutil.copyfile(dataPath,pic/img);row['files'][ed]='photos/'+img
                    r=q['signed'][key];row['measurements'][ed]=dict(bodyPixels=r[0],alpha=r[1],onBodyRgbPixels=r[4],nativeRecipient=native[key]['recipient'])
                photos.append(row)
    wr(s/'switchyard-photos.json',dict(images=photos,method='Unaltered natural PNG crops retain native pixels. Selected records also have full-frame images. Crop coordinates are left, top, right, bottom.'))
    wr(s/'switchyard-frames.json',dict(fields=names,atlas=list(registry),samples=series,withoutReaderSplice=undo,nativeSignedInput=native,sourceRevision=archives['revision'],note='Native hit/position fields are from the signed Flagman inputs; the release-room acceptance probes are separate.'))
    wr(s/'switchyard-camera.json',dict(method='Matched-position/yaw grid fixes character poses and the clock at tick zero. Grid keys are position tick/yaw tick. Actors-and-time holds the camera at tick zero. Duel removes all bystanders. Sample-phase rotates an otherwise unchanged shot by atan((step/8)/focalLength); the second key is a signed eighth of a destination pixel. Occupied depth is preserved in the independent body-only alpha; game colour on/off is intersected with that mask, keeping all boot shadows. Alpha/RGB arrays pack 256×destination pixel index plus the positive channel value.',results=masks,controls=diag))
    summary={e:{m:{g:[data[e][m]['signed'][g+'/'+str(t)][4]for t in range(4)]for g in ('c5/SS/432','c5/SS/378','c5/SS/360','a5/SS/-432','a5/SS/-378','a5/SS/-360')}for m in MODES}for e in EDS}
    onBody={e:{m:{k:r[4]for k,r in data[e][m]['signed'].items()}for m in MODES}for e in EDS}
    onBody['withoutSplice']={m:{k:r[4]for k,r in data['after'][m]['withoutSpliceSigned'].items()}for m in MODES}
    glint={}
    for mode in MODES:
        width=800 if mode=='800-off'else 360;glint[mode]={}
        for label,e,phase in [('before','before','actual-trace'),('after','after','actual-trace'),('withoutSplice','after','without-splice')]:
            rec=data[e][mode]['families'][phase]['0']
            def unpack(vals):return [[n//256%width,n//256//width,n%256]for n in vals]
            glint[mode][label]=dict(alpha=unpack(rec['alpha']),rgb=unpack(rec['rgbOnBody']),bodyPixels=rec['row'][0],onBodyRGB=rec['row'][4])
    interpretation=dict(occludingMeshes=['bench-gantry','frontline-relay','frontline-screen-7'],testedMotion='Each isolated Foldline mesh removal restores body colour at ticks 1 and 2. All three are in the real scene. Keeping camera position and yaw fixed while advancing the roster and clock preserves tick zero. The duel reproduces the occupied result.',sampling='At the old tick-zero camera x=7, the transfer crane reinforcement sits against the east panel west face. The nominal east edge of its seven narrow ribs is x=6.9995 m and the guard face is x=7 m. The projected seam falls in the leftmost occupied screen column. The old flash disappears with WebGL multisampling disabled, with a one-eighth-pixel rotation either way, and in both denser same-frustum grids. On tick two the dense grids pick up a small edge that the standard phone settings miss. On tick three the ordinary right edge of the target emerges independently.',releaseCheck='The splice closes the phone tick-zero C5 flash in all four postures, while A5 remains visible from the opposite start. All 800-wide samples and every 360-wide later tick match baseline. Removing only reader-splice from the candidate restores every signed before measurement. These observations apply to the two compared revisions.')
    wr(s/'switchyard-flicker.json',dict(revisions=revisions,interpretation=interpretation,onBody=onBody,glint=glint,signedPoseCount=384,comparisons=1152,spliceOnlyRollbackComparisons=1152,summary=summary,bodyColourChanges=sum('onBodyRGBPixels'in r['fields']for r in changes),changedFrames=len(changes),changes=changes,rollbackDifferences=rollback,inputs='signed-frames.json.gz',frames='switchyard-frames.json',diagnostics='switchyard-camera.json',photos='switchyard-photos.json',files={p.relative_to(s).as_posix():dict(sha256=digest(p),bytes=p.stat().st_size)for p in sorted(s.rglob('*'))if p.is_file()and p.name!='switchyard-flicker.json'}))
    print('Sealed',len(changes),'changed signed cases;',len(rollback),'rollback differences;',len(photos),'photo pairs',flush=True)
if __name__=='__main__':main()
