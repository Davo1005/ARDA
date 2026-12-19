"""Capture actor joints, server-footprint diagnostics and unaltered photographs."""
from common import *
import math
from io import BytesIO
from PIL import Image,ImageDraw
def bmp(q,mode,key,imgs):
    d=q['diagram']; positive=lambda a:{n>>8 for n in a};b,dk,c=(positive(d[k])for k in ('body','disk','column'))
    raw=base64.b64decode(q['photo']);im=Image.open(BytesIO(raw)).convert('RGB');width,height=im.size
    x,y,dx,dy=q['base']['box'];cx,cy=d['ray']['entryScreen']; xx=[int(cx),x,x+dx]; yy=[int(cy),y,y+dy]
    for n in b|dk|c:xx.append(n%width);yy.append(n//width)
    box=[max(0,min(xx)-4),max(0,min(yy)-4),min(width,max(xx)+5),min(height,max(yy)+5)]
    a=im.crop(tuple(box)); overlay=a.convert('RGB');pix=overlay.load()
    for n in b|c|dk:
        px=n%width-box[0];py=n//width-box[1]
        # Navy baseline remains visible outside the two measured shapes.
        pix[px,py]=(255,230,90)if n in dk else (246,246,240)if n in b and n in c else (247,100,191)if n in b else (36,183,215)
    name=mode+'-'+key.replace('/','_');imgs.mkdir(exist_ok=True)
    a.save(imgs/(name+'.png'),optimize=True);overlay.save(imgs/(name+'-overlay.png'),optimize=True)
    if mode=='360-on'and '/SS/'in key and key.split('/')[2] in ('432','-432')and key.endswith(('/0','/3')):
        im.save(imgs/(name+'-full.png'),optimize=True)
    return dict(crop=name+'.png',overlay=name+'-overlay.png',full=name+'-full.png'if(imgs/(name+'-full.png')).exists()else None,box=box)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('url');ap.add_argument('frames',type=Path);ap.add_argument('out',type=Path);ap.add_argument('mode',choices=MODES);a=ap.parse_args();src=Path(__file__).parent
    data=json.loads(read_file(a.frames));inputs,meta=inputs_from(data);w=a.out;w.mkdir(exist_ok=True,parents=True);mode=a.mode;ww,h,sm=MODES[mode]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding'])as br:
        p=br.new_page(viewport=dict(width=ww,height=h));p.goto(a.url.rstrip('/')+'/health');rev=p.evaluate(LOAD);assert rev==data['revision']
        p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=ww,height=h,smooth=sm))
        p.evaluate((src/'profile.js').read_text('utf-8-sig'),dict(width=ww,height=h,smooth=sm))
        scene=p.evaluate("()=>view.scene.instances.filter(i=>i.mesh==='reader-splice')");assert len(scene)==1
        res=dict(revision=rev,splice=scene[0],mode=mode,signed=run_samples(p,inputs),samples={},geometry={})
        print('signed',mode,len(res['signed']),flush=True)
        def priority(k):
            sh,st,mm,t=k.split('/');return st!='SS',abs(int(mm))!=432,int(t),sh,st
        for key in sorted((k for k in inputs if int(k.split('/')[-1])<=3),key=priority):
            inp=inputs[key];s=p.evaluate('q=>({diagram:spindleProfile(q),base:stepSample(q),photo:stepPhoto(q)})',inp);d=s['diagram'];o=s['base'];assert d['body']==o['v'],(key,mode,len(d['body']),len(o['v']))
            photo=bmp(s,mode,key,w/'photos');b,dk,c=({v>>8 for v in d[k]}for k in ('body','disk','column'))
            sig=json.dumps(d['geom'],sort_keys=True,separators=(',',':'));ref=hashlib.sha256(sig.encode()).hexdigest()[:16];res['geometry'][ref]=d['geom']
            r=res['samples'][key]=dict(body=len(b),disk=len(dk),column=len(c),overlap=len(b&c),columnOnly=len(c-b),bodyOnly=len(b-c),diskOnBody=len(dk&b),columnNoBodyRows=sorted({i//ww for i in c-b}),alphaHashes={k:packed(d[k])for k in ('body','disk','column')},onBodyRGB=o['onBody'],parts=d['parts'],geom=ref,height=d['height'],ray=d['ray'],native=meta[key],image=photo)
            if len(res['samples'])%12==0:write(w/(mode+'.json'),res)
        print('done',mode,len(res['samples']),flush=True)
if __name__=='__main__': main()
