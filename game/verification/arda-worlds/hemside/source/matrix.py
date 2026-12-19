from common import *
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('out',type=Path);ap.add_argument('mode',choices=MODES);ap.add_argument('action',choices=['actual','solid','photos']);ap.add_argument('--plan',type=Path);a=ap.parse_args()
    raw=read_file(a.frames);native=json.loads(raw);inputs,alias,meta=framesets(native);out=a.out;out.mkdir(parents=True,exist_ok=True)
    m=a.mode;width,height,smooth=MODES[m];path=out/(m+'.json');rev=json.loads((out/(m+'-focus.json')).read_bytes())['revision']
    d=dict(revision=rev,sourceRevision=native['revision'],mode=m,inputSha256=hashlib.sha256(raw).hexdigest(),fields=FIELDS,alias=alias,measured={},solid={},bodySamples={})
    if path.exists():
        saved=json.loads(path.read_bytes())
        if d['inputSha256']==saved['inputSha256'] and saved['revision']==rev:d=saved
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(a.url.rstrip('/')+'/health');assert p.evaluate(LOAD)==rev
        p.evaluate(Path(__file__).with_name('probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        locker=p.evaluate(Path(__file__).with_name('solid.js').read_text('utf-8-sig'));d['locker']=locker
        if a.action=='photos':
            folder=out/'photos';folder.mkdir(exist_ok=True)
            for name,k in json.loads(a.plan.read_bytes()).items():
                png=base64.b64decode(p.evaluate('q=>stepPhoto(q)',inputs[alias[k]]));(folder/(name+'.png')).write_bytes(png)
            return
        if a.action=='solid':
            assert len(d['measured'])==len(inputs)
            p.evaluate('()=>switchSolid(true)')
            todo=[k for k in inputs if k not in d['solid'] and d['measured'][k][0]]
            for i in range(0,len(todo),12):
                keys=todo[i:i+12]
                for k,solid in zip(keys,p.evaluate('qs=>qs.map(q=>sampleBody(q))',[inputs[k]for k in keys])):
                    real=d['bodySamples'][k];s=dict(divmod(v,256)for v in solid);removed=[v for v in real if v//256 not in s]
                    reduced=[v for v in real if v%256>s.get(v//256,0)]
                    d['solid'][k]=[len(solid),packed(solid),len(removed),len(reduced),sum(v%256-s.get(v//256,0)for v in reduced),removed[:5]]
                if i%60==0 or i+12>=len(todo):write(path,d)
            d['solidComplete']=True;write(path,d);print('solid',m,len(todo),flush=True);return
        def priority(k):
            gr,who,stance,idx,side,fix,t=k.split('/')
            return gr!='control',stance!='CC',int(idx) not in (16,99,104),int(t),fix,side,int(idx)
        todo=sorted((k for k in inputs if k not in d['measured']),key=priority)
        for i in range(0,len(todo),10):
            keys=todo[i:i+10]
            for k,r in zip(keys,p.evaluate('qs=>qs.map(q=>stepSample(q))',[inputs[k] for k in keys])):
                assert r['c']
                covered={v//256 for v in r['v']};overlap=[v for v in r['rgb']if v//256 in covered];assert len(overlap)==r['onBody']
                d['measured'][k]=[len(r['v']),r['alpha'],r['peak'],r['colorPixels'],r['onBody'],r['peakRGB'],r['totalRGB'],r['c'],packed(r['v']),packed(r['rgb']),packed(overlap)]
                d['bodySamples'][k]=r['v']
            if i%30==0 or i+10>=len(todo):write(path,d)
        print('actual',m,len(inputs),len(alias),flush=True)
if __name__=='__main__':main()
