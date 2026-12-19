"""Replay the signed crouched A8 west walk and independently vary the camera and locker."""
import math,sys
from common import *
def render(page,vals):
    encoded={};references={}
    for key,q in vals.items():
        sig=json.dumps(q,separators=(',',':'));encoded.setdefault(sig,(key,q));references[key]=encoded[sig][0]
    body={};items=list(encoded.values())
    for i in range(0,len(items),10):
        batch=items[i:i+10]
        for (key,_),r in zip(batch,page.evaluate('qs=>qs.map(q=>stepSample(q))',[q for k,q in batch])):
            v=r['v']; rgb=r['rgb'];ids={n//256 for n in v};overlap=[n for n in rgb if n//256 in ids]
            assert len(overlap)==r['onBody'] and r['c']>0
            body[key]=dict(r=[len(v),r['alpha'],r['peak'],r['colorPixels'],len(overlap),r['peakRGB'],r['totalRGB'],r['c'],packed(v),packed(rgb),packed(overlap)],alpha=v,rgb=overlap,roi=r['box'])
    return {k:body[a]for k,a in references.items()}
def main():
    url,frames,out,mode=sys.argv[1:];w=Path(out);w.mkdir(exist_ok=True,parents=True);src=Path(__file__).parent
    raw=json.loads(read_file(Path(frames))); inputs,alias,meta=framesets(raw)
    q={fix:{t:inputs[alias[f'moving/a8>c8/CC/99/west/{fix}/{t}']]for t in range(46)}for fix in ('duel','occupied')}
    ww,h,sm=MODES[mode];foc=min(ww*.77,h*1.25)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding'])as br:
        p=br.new_page(viewport=dict(width=ww,height=h));p.goto(url+'/health');rev=p.evaluate(LOAD)
        p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=ww,height=h,smooth=sm));env=p.evaluate((src/'solid.js').read_text('utf-8-sig'));parts=p.evaluate((src/'parts.js').read_text('utf-8-sig'))
        out=dict(revision=rev,sourceRevision=raw['revision'],mode=mode,fields=FIELDS,environment=env,parts=parts,groups={})
        for fix in q:
            out['groups'][fix]=render(p,{str(t):v for t,v in q[fix].items()})
        write(w/(mode+'-focus.json'),out)
        baseline=q['duel'][13];trace=q['duel']; kframes=(13,14,15)
        tests={}
        for t in kframes:
            v=trace[t]
            tests['actors-time/'+str(t)]={**v,'camera':baseline['camera']}
            for j in kframes:
                cam={**baseline['camera'],'x':v['camera']['x'],'z':v['camera']['z'],'yaw':trace[j]['camera']['yaw']}
                tests[f'position-yaw/{t}/{j}']={**baseline,'camera':cam}
            for eighths in (-4,-2,-1,0,1,2,4):
                cam={**v['camera'],'yaw':v['camera']['yaw']+math.atan(eighths/(8*foc))}
                tests[f'phase/{t}/{eighths}']={**v,'camera':cam}
        out['groups']['camera']=render(p,tests)
        for part in ('omitFoot','omitWestGuard','core','full','omitRear'):
            p.evaluate('x=>treatment(x)',part);out['groups'][part]=render(p,{str(t):trace[t]for t in (*kframes,16,17,18,19,20)})
        p.evaluate("()=>treatment('actual')")
        print(mode,rev[:8],{g:[out['groups'][g][str(t)]['r'][4]for t in kframes]for g in ('duel','occupied','omitFoot','omitWestGuard','core','full','omitRear')},flush=True)
        photos=w/'photos';photos.mkdir(exist_ok=True)
        for t in (13,14,15,16,17,18,19,20,21,22):
            for fix in ('duel','occupied'):
                if fix=='occupied'and t not in kframes:continue
                img=p.evaluate('q=>stepPhoto(q)',q[fix][t]);(photos/(mode+'-'+fix+'-t'+str(t)+'.png')).write_bytes(base64.b64decode(img))
        write(w/(mode+'-focus.json'),out)
if __name__=='__main__':main()
