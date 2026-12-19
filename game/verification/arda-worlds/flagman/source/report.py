"""Produce matched event photographs and compare all recorded ticks."""
import argparse,gzip,hashlib,json,shutil
from pathlib import Path
MODES=('360-on','800-off')
EDS=('before','after')
def rd(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def wr(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n','utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def interval(vals):
    seen=[i for i,v in enumerate(vals) if v]
    return dict(first=seen[0] if seen else None,firstThree=next((i for i in seen if i+3<=len(vals) and all(vals[i:i+3])),None),sustainedToEnd=next((i for i in seen if all(vals[i:])),None),hiddenTicks=[i for i,v in enumerate(vals)if not v])
def markers(rows,angle):
    sight=interval([r[4] for r in rows]);first=sight['first'];stable=sight['sustainedToEnd'];marks={}
    def mark(t,msg):
        if t is not None:marks.setdefault(t,[]).append(msg)
    if first:mark(first-1,'last hidden before first sight')
    mark(first,'first on-body colour')
    if stable!=first:
        if stable:mark(stable-1,'last hidden before sustained sight')
        mark(stable,'first sustained sight')
    if first==0 and stable==0:mark(15,'visible throughout, endpoint')
    if first is None:mark(0,'hidden at start');mark(15,'hidden throughout, endpoint')
    if abs(int(angle))==360:mark(0,'blocked pulse');mark(1,'first east step and pulse')
    return marks
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('before',type=Path);ap.add_argument('after',type=Path);ap.add_argument('action',choices=['plans','seal']);a=ap.parse_args()
    w=a.workspace;s=w/'sealed';s.mkdir(exist_ok=True)
    ins=dict(zip(EDS,[a.before,a.after]));raw={e:rd(path)for e,path in ins.items()}
    data={e:{m:rd(w/e/(m+'.json'))for m in MODES}for e in EDS};shots={e:{}for e in EDS}
    for e in EDS:
        for f in raw[e]['frames']:
            g=f"{f['sh']}/{f['posture']}/{f['offsetMm']}"
            shots[e].setdefault(g,[]).append(f)
    records=[];plans={}
    for m in MODES:
        plan={}
        for g in sorted(data['before'][m]['groups']):
            sh,stance,angle=g.split('/')
            if stance!='SS':continue
            marks={e:markers(data[e][m]['groups'][g],angle)for e in EDS}
            for t in sorted(set(marks['before'])|set(marks['after'])):
                name=f'{m}-{sh}-{angle}-t{t:02}';plan[name]=f'{g}/{t}'
                rec=dict(mode=m,sh=sh,aim=shots['before'][g][0]['aim'],posture=stance,offsetMm=int(angle),tick=t,images={},labels={})
                for e in EDS:
                    rec['labels'][e]=marks[e].get(t,[]);rec['images'][e]='photos/'+e+'-'+name+'.png'
                    r=data[e][m]['groups'][g][t];rec[e]=dict(bodyPixels=r[0],summedAlpha=r[1],onBodyRgbPixels=r[4],recipient=shots[e][g][t]['hit'])
                records.append(rec)
        plans[m]=plan;wr(w/(m+'-plan.json'),plan)
    if a.action=='plans':return
    for sub in ('source','inputs','photos'):(s/sub).mkdir(exist_ok=True)
    for name in ('capture.py','probe.js','repeat.py','report.py','run.py'):shutil.copyfile(w/name,s/'source'/name)
    for e in EDS:
        path=ins[e];out=s/'inputs'/(e+'-frames.json.gz')
        if path.suffix=='.gz':shutil.copyfile(path,out)
        else:out.write_bytes(gzip.compress(path.read_bytes(),mtime=0))
        for plan in plans.values():
            for name in plan:shutil.copyfile(w/e/'photos'/(name+'.png'),s/'photos'/(e+'-'+name+'.png'))
    wr(s/'switchyard-photos.json',dict(images=records,method='Unmarked 1x destination-size PNGs. If the body is already visible at the start, its standing group includes the first tick and the tick-15 endpoint.'))
    summary={};native={};raw_only={};changes=[];compared=0
    for e in EDS:
        summary[e]={};native[e]={};raw_only[e]={}
        for m in MODES:
            d=data[e][m];assert d['revision']==raw[e]['revision'] and len(d['groups'])==18
            summary[e][m]={};raw_only[e][m]=[]
            for g,rows in d['groups'].items():
                fs=shots[e][g];assert len(rows)==len(fs)==16
                native[e][g]=dict(offsetMm=fs[0]['offsetMm'],heading='asin chord' if fs[0]['chord']else 'atan2 tangent',target=fs[0]['aim'],recipients=[f['hit'] for f in fs],x=[f['camera']['x']for f in fs],yaw=[f['camera']['yaw']for f in fs])
                summary[e][m][g]=dict(body=interval([r[0]for r in rows]),onBodyRgb=interval([r[4]for r in rows]),nativeShot=interval([f['hit']for f in fs]))
                for t,r in enumerate(rows):
                    if not r[0] and r[3]:raw_only[e][m].append([g,t,r[3],r[5]])
                    if e=='after':
                        compared+=1;b=data['before'][m]['groups'][g][t]
                        if r!=b:changes.append(dict(mode=m,group=g,tick=t,fields=[d['fields'][i]for i in range(len(r))if r[i]!=b[i]],before=b,after=r))
    wr(s/'switchyard-frames.json',dict(fields=data['before'][MODES[0]]['fields'],rows={e:{m:data[e][m]['groups']for m in MODES}for e in EDS},native=native))
    wr(s/'switchyard-controls.json',dict(positiveRawRgbWhenBodyCompletelyHidden=raw_only,independentRepeat360={e:rd(w/e/'repeat-360.json')for e in EDS},method='Three repeated samples per pose at signed 432 mm, standing, ticks zero through three. Raw differences outside a nonzero target alpha sample are excluded from sight.'))
    wr(s/'switchyard-step.json',dict(revisions={e:raw[e]['revision']for e in EDS},serverSha256={e:raw[e]['serverSha256']for e in EDS},modes=list(MODES),samplesPerBuild=compared,ticks=[0,15],rateHz=60,method='C5 and A5 strafe east. The camera uses the 60 Hz shooter position and signed yaw. Fifteen remote actors use the published RivalMotion presentation from 20 Hz snapshots. High detail, no HUD. Independent body alpha preserves all other depth, excluding shadows. Natural target-on/off passes retain all boot shadows. RGB-on-body requires alpha > 0 and a natural colour difference at the same destination pixel. A separate canvas reads the game colour. Stances are shooter then target. Phone uses vertical doubled sampling, desktop native sampling.',definitions='First is earliest positive tick, firstThree requires three successive positives, sustainedToEnd requires positive samples on every remaining tick through 15.',summary=summary,changes=changes,changedRows=len(changes),changedBodyMasks=sum('bodyAlphaSha256'in r['fields']for r in changes),changedOnBodyRGBcounts=sum('onBodyRGBPixels'in r['fields']for r in changes),changedOnBodyRGBdeltas=sum('onBodyRgbDeltaSha256'in r['fields']for r in changes),photos='switchyard-photos.json',frames='switchyard-frames.json',controls='switchyard-controls.json',files={p.relative_to(s).as_posix():dict(sha256=sha(p),bytes=p.stat().st_size)for p in sorted(s.rglob('*'))if p.is_file()and p.name!='switchyard-step.json'}))
    print('Sealed',compared,'comparisons',len(changes),'changed',len(records),'photo pairs',flush=True)
if __name__=='__main__':main()
