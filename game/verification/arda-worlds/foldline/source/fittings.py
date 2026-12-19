"""Independently add the authored physical volumes; inspect any sample lost to a full cuboid."""
import sys
from capture import *
def main():
    url,frames,folder,mode=sys.argv[1:];w=Path(folder);raw=json.loads(read_file(Path(frames)));inputs,alias,meta=framesets(raw);d=json.loads((w/(mode+'.json')).read_bytes());assert d['solidComplete']
    width,h,smooth=MODES[mode];src=Path(__file__).parent
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        p=br.new_page(viewport=dict(width=width,height=h));p.goto(url+'/health');assert p.evaluate(LOAD)==d['revision'];p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=h,smooth=smooth));p.evaluate((src/'solid.js').read_text('utf-8-sig'))
        positive=[k for k,r in d['measured'].items()if r[0]]
        p.evaluate("()=>switchSolid('core')");core={}
        for i in range(0,len(positive),14):
            names=positive[i:i+14]
            for k,m in zip(names,p.evaluate('qs=>qs.map(q=>sampleBody(q))',[inputs[k]for k in names])):
                orig=d['bodySamples'][k];ss=dict(divmod(v,256)for v in m)
                absent=[v for v in orig if v//256 not in ss]; reduced=[v for v in orig if v%256>ss.get(v//256,0)]
                if reduced:core[k]=[len(absent),len(reduced),sum(v%256-ss.get(v//256,0)for v in reduced),reduced[:8]]
        interesting=[k for k,r in d['solid'].items()if r[2]];p.evaluate('()=>switchSolid(true)');box={}
        for i in range(0,len(interesting),12):
            keys=interesting[i:i+12]
            for k,m in zip(keys,p.evaluate('qs=>qs.map(q=>sampleBody(q))',[inputs[k]for k in keys])):
                box[k]={v//256 for v in m}
        p.evaluate('()=>switchSolid(false)');rgb={}
        for i in range(0,len(interesting),10):
            keys=interesting[i:i+10]
            for k,r in zip(keys,p.evaluate('qs=>qs.map(q=>stepSample(q))',[inputs[k]for k in keys])):
                if d['bodySamples'][k]!=r['v']:raise ValueError('Unstable original mask '+k)
                masked={v//256 for v in r['v']}-box[k];pixels=[v for v in r['rgb'] if v//256 in masked]
                if pixels:rgb[k]=dict(pixels=len(pixels),peak=max(v%256 for v in pixels),witnesses=[[v//256%width,v//256//width,v%256]for v in pixels[:8]])
        write(w/(mode+'-fittings.json'),dict(revision=d['revision'],positiveRendered=len(positive),addedAuthoredCoreDifferences=core,fullEnvelopeLostColour=rgb))
if __name__=='__main__':main()
