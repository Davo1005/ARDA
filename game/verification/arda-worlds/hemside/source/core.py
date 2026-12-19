"""Test every positive raster sample against independently closed authored locker solids."""
from common import *
def main():
    url,archive,folder,mode=sys.argv[1:];w=Path(folder);d=json.loads((w/(mode+'.json')).read_bytes());inputs,alias,meta=framesets(json.loads(read_file(Path(archive))));positive=[k for k,r in d['measured'].items()if r[0]];assert len(d['measured'])==len(inputs)
    width,height,smooth=MODES[mode];src=Path(__file__).parent;changes={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(url+'/health');rev=p.evaluate(LOAD);assert rev==d['revision']
        p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth));p.evaluate((src/'solid.js').read_text('utf-8-sig'));p.evaluate("()=>switchSolid('core')")
        for i in range(0,len(positive),15):
            keys=positive[i:i+15]
            for k,v in zip(keys,p.evaluate('qs=>qs.map(q=>sampleBody(q))',[inputs[k]for k in keys])):
                old=d['bodySamples'][k];new=dict(divmod(x,256)for x in v);lost=[n for n in old if n%256>new.get(n//256,0)]
                if lost:changes[k]=dict(reduced=len(lost),missing=sum(n//256 not in new for n in lost),alphaLoss=sum(n%256-new.get(n//256,0)for n in lost),first=lost[:8])
    write(w/(mode+'-core.json'),dict(revision=rev,positiveUnique=len(positive),changes=changes))
if __name__=='__main__':main()
