"""Estimate subpixel coverage on a denser grid while retaining the same frustum."""
import sys,math
from capture import *
def main():
    url,frames,out=sys.argv[1:4];src=Path(__file__).parent;w=Path(out);data,_=inputs_from(json.loads(read_file(Path(frames))))
    trace={str(t):data[f'c5/SS/432/{t}']for t in range(4)};meta={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        for scale in (2,4):
            width=360*scale;height=204*scale;p=br.new_page(viewport={'width':width,'height':height})
            p.goto(url+'/health');rev=p.evaluate(LOAD);p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=False));rows=run_samples(p,trace,True)
            values={}
            for tick,r in rows.items():
                bins={}
                for n in r['alpha']:
                    i,alpha=divmod(n,256);x,y=i%width,i//width
                    key=f'{x//scale},{y//scale}';bins[key]=bins.get(key,0)+alpha
                col=sorted({(n//256)%width for n in r['alpha']});rowInfo=dict(body=r['row'][0],onBodyRGB=r['row'][4],summedAlpha=r['row'][1],equivalentCovered360Pixels=r['row'][1]/(scale*scale*255),xColumns=col,destinationBins=bins)
                values[tick]=rowInfo
            meta[str(scale)]=values;p.close()
    write(w/'dense.json',dict(revision=rev,grids=meta));print({s:[v['body'] for v in d.values()]for s,d in meta.items()},flush=True)
if __name__=='__main__':main()
