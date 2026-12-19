"""Compile the paired Switchyard comparisons, verify native coordinates and preserve lossless crops."""
import argparse,gzip,hashlib,json,math,shutil
from pathlib import Path
from PIL import Image,ImageDraw
from io import BytesIO
MODES=['360-off','360-on','800-off'];ED=['before','after']
def load(p):
    v=p.read_bytes();return json.loads(gzip.decompress(v)if p.suffix=='.gz'else v)
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def sha(v):return hashlib.sha256(v).hexdigest()
def key(v):return '/'.join(str(v[k])for k in ('sh','posture','offsetMm','tick'))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('work',type=Path);ap.add_argument('inputs',type=Path);a=ap.parse_args();w=a.work;inputs=a.inputs;s=w/'sealed';s.mkdir(exist_ok=True);pics=s/'photos';pics.mkdir(exist_ok=True)
    src=s/'source';src.mkdir(exist_ok=True);replay=s/'inputs';replay.mkdir(exist_ok=True)
    for n in ('common.py','probe.js','profile.js','capture.py','control.py','report.py','run.py'):
        shutil.copyfile(w/n,src/n)
    for p in inputs.iterdir():
        if p.is_file()and p.parent.resolve()!=replay.resolve():shutil.copyfile(p,replay/p.name)
    ref=load(inputs/'twinfare.json.gz');index=dict(schema=1,world='depot',editions={},displays=MODES,samples={},parts='switchyard-joints.json',signed='switchyard-signed.json',summary={},legend=dict(cyan='Depth-visible footprint extrusion only',white='Model and extrusion share this destination pixel',magenta='Model only',yellow='Depth-visible torso-plane disk',red='Margin ticks mark the projected signed entry column and row; their intersection may be occluded'),methods=['The native test accepts a radius of 0.45 m in the horizontal plane. It has no top/bottom cap. The authoritative shot goes between torso heights; the renderer sees from the true eyes 8 cm higher. A projected entry location is never evidence of unobstructed body colour.','The diagnostic disk follows the signed ray pitch across the target torso. Its thin face near eye level can be smaller than a display sample. The illustrative column is a 128-sided extrusion of the footprint spanning the actual rendered minimum/maximum vertex heights of the whole equipped pose (maximum radial tessellation error 0.136 mm). Neither end cap participates in native targeting. Both proxies inherit original world and the 14 other remote actors in the occupied room with the target omitted, as does the model-only mask.','bodyOnly, columnOnly and overlap use support at final output pixels (alpha > 0). Per-joint depth-tested support can overlap on partially covered pixels. onBodyRGB is natural colour change on positive actor alpha when hiding the target body but retaining boot shadows. Native crops are unscaled. The diagrams contain no evoked geometry in the original photographs.','Per-triangle inspection uses the joints, equipped meshes and per-frame matrices of the actual published Wayfinder draw. torsoPlane records each original joint’s signed lateral range where it crosses the tilted shot plane (metres from target centre, positive screen-right); the signed ray itself passes at ray.side. modelEntry evaluates ray-to-triangle contact irrespective of world cover. maxRadius is a ground-plane distance from the player centre, which can increase along the view as well as across it.'])
    atlas={};samples={};geom={};statuses={};comparison=[];archiveComparison=[];bodyCompare=[];nativeErr=0;newPhoto={};allobs={}
    def photo(p,style,entry=None,box=None):
        payload=p.read_bytes()
        if entry is not None:
            with Image.open(BytesIO(payload))as im:
                im=im.convert('RGB');pen=ImageDraw.Draw(im);x,y=math.floor(entry[0])-box[0],math.floor(entry[1])-box[1]
                pen.line((x,0,x,1),fill=(230,64,52));pen.line((0,y,1,y),fill=(230,64,52));out=BytesIO();im.save(out,format='PNG',optimize=True);payload=out.getvalue()
        k=pics/(style+'-'+sha(payload)[:18]+'.png')
        if not k.exists():k.write_bytes(payload)
        return 'photos/'+k.name
    for e in ED:
        n=load(inputs/(e+'-first-hit.json'));nr={key(f):f for f in n['rows']};assert len(nr)==96
        index['editions'][e]=dict(name='Postbell'if e=='before'else'Signalcord',revision=n['revision'],serverSha256=n['serverSha256'],native='inputs/'+e+'-first-hit.json')
        samples[e]={};index['samples'][e]={};index['summary'][e]={};allobs[e]={}
        for m in MODES:
            q=load(w/e/(m+'.json'));assert q['revision']==n['revision']and len(q['signed'])==384 and len(q['samples'])==96
            signed=samples[e][m]={};rows=index['samples'][e][m]={};allobs[e][m]={}
            for k,r in q['signed'].items():
                signed[k]=atlas.setdefault(tuple(r),len(atlas))
                if r!=ref['atlas'][ref['samples']['after'][m][k]]:archiveComparison.append([e,m,k])
                if e=='after'and signed[k]!=samples['before'][m][k]:comparison.append([m,k])
            for k,r in q['samples'].items():
                f=nr[k];err=max(abs(x-f['diskEntry'][y])for x,y in zip(r['ray']['entryP'],('x','y','z')));nativeErr=max(nativeErr,err);assert err<1e-9 and r['native']['recipient']==f['shot']['recipient']
                image=r['image'];pt=w/e/'photos';box=image['box'];positions=r['ray']['entryScreen'];native=photo(pt/image['crop'],'natural');overlay=photo(pt/image['overlay'],'overlay',positions,box);full=photo(pt/image['full'],'full')if image['full']else None
                data={k:v for k,v in r.items()if k not in ('image','columnNoBodyRows','native')}
                data.update(recipient=f['shot']['recipient'],damage=f['shot']['damage'],guardClearanceMm=f['guardEastClearanceMm'],guardBlocked=f['firstBlocker']is not None,diskClearFraction=n['apertures'][f['apertureKey']]['horizontalDiskAreaFractionEastOfGuard'],
                            image=dict(natural=native,overlay=overlay,full=full,box=box))
                rows[k]=data;geom[data['geom']]=q['geometry'][data['geom']]
                obs={k:v for k,v in data.items()if k!='image'};allobs[e][m][k]=obs
                if e=='after'and obs!=allobs['before'][m][k]:bodyCompare.append([m,k])
            summary=index['summary'][e][m]=dict(diagnostic=len(rows),allTraces=len(signed),registeredHits=sum(v['damage']>0 for v in rows.values()),damageWithoutBodyRGB=sum(v['damage']>0 and not v['onBodyRGB'] for v in rows.values()),meshRayIntersections=sum(v['ray']['modelEntry']is not None for v in rows.values()),pixelSupportOutsideColumn=sum(v['bodyOnly']>0 for v in rows.values()),steel=q['splice'])
    write(s/'switchyard-signed.json',dict(fields=ref['fields'],atlas=list(atlas),samples=samples,archiveDifferences=archiveComparison,releaseDifferences=comparison))
    write(s/'switchyard-joints.json',dict(units='metres',poses=geom))
    index['comparison']=dict(archiveTracesPerBuild=1152,archiveDifferences=archiveComparison,pairedSignedCount=1152,pairedSignedDifferences=comparison,pairedProfileCount=288,pairedProfileDifferences=bodyCompare,maxDiskEntryNativeErrorM=nativeErr)
    rollback={};mat={};refdiff=[];nativeDiff=[];missing=[];stored={}
    for e in ED:
        rollback[e]={};mat[e]={}
        for m in MODES:
            v=load(w/e/(m+'-control.json'));assert v['revision']==index['editions'][e]['revision']
            counts=rollback[e][m]={};source=ref['withoutReaderSplice'][m]
            for k,r in v['rollback'].items():
                counts[k]=stored.setdefault(tuple(r),len(stored))
                if r!=ref['atlas'][source[k]]:refdiff.append([e,m,k])
                if e=='after' and counts[k]!=rollback['before'][m][k]:nativeDiff.append([m,k])
            if m=='800-off':
                mat[e]=v['materialCoverage'];assert len(mat[e])==16
                for k,parts in mat[e].items():index['samples'][e][m][k]['visibleMaterials']=parts
    index['spliceRollback']=dict(countPerBuild=1152,differencesFromTwinfare=refdiff,differencesBetweenBuilds=nativeDiff,receipt='switchyard-rollback.json')
    index['materials']=dict(display='800-off',scenariosPerBuild=16,method='SS and CC, both directions, 432 mm magnitude, ticks 0 through 3. Each authored material is drawn separately with the original animation and depth for every body joint and the surrounding scene. Partial-coverage support can be shared between materials or joints.',changes=[k for k in mat['before'] if mat['after'][k]!=mat['before'][k]])
    write(s/'switchyard-rollback.json',dict(fields=ref['fields'],atlas=list(stored),samples=rollback,readerSpliceOnly=True))
    final=index['samples']['after']['800-off']
    wider=[r for k,r in final.items()if abs(int(k.split('/')[2])) in (378,432)]
    index['findings']={'widerPoses':len(wider),'widerDamage':sum(r['damage']>0 for r in wider),'widerModelIntersections':sum(r['ray']['modelEntry'] is not None for r in wider),'positive360ModelIntersections':sum(r['ray']['modelEntry'] is not None for k,r in final.items() if int(k.split('/')[2])==360),'negative360ModelIntersections':sum(r['ray']['modelEntry'] is not None for k,r in final.items() if int(k.split('/')[2])==-360),'c5View':'At +432, desktop tick 2 first shows map and metal on the standing target’s torso joint. The right forearm is on the other side of this ray; its range is recorded independently from which body face becomes visible.','a5View':'At −432, desktop tick 0 shows coat on the right upper arm and seam on the right forearm, adjacent to the signed line that passes outside both joints.','beyondFootprint':'The equipped right hand extends past the 0.45 m disk radius in world space (standing up to about 0.65 m, crouched about 0.70 m). Those vertices project inside the depth-visible column in these views. No surviving body pixel lies outside the column in the 288 measured display/pose cases.','photos':'Each edition was captured separately. Matching photographs are stored once by content hash and referenced from both records.'}
    write(s/'switchyard-first-hit-sight.json',index)
    print(json.dumps(index['comparison']),flush=True)
if __name__=='__main__':main()
