"""Resolve narrow target outlines on denser sample grids with an unchanged field of view."""
from study import *
def main():
    url,focus,archive,folder=sys.argv[1:];w=Path(folder);w.mkdir(exist_ok=True,parents=True);src=Path(__file__).parent
    stableFrame=json.loads(read_file(Path(focus)));archiveFrame=json.loads(read_file(Path(archive)))
    ii,aa,_=framesets(stableFrame);jj,bb,_=framesets(archiveFrame)
    subjects={}
    for idx,ticks in [('99',range(11,19)),('16',range(10,16)),('104',range(10,16))]:
        for t in ticks:
            key=f'moving/a8>c8/CC/{idx}/west/duel/{t}'
            subjects[idx+'/'+str(t)]=ii[aa[key]] if idx=='99' else jj[bb[key]]
    results={}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        for scale in (2,4):
            width=360*scale;height=204*scale;p=br.new_page(viewport={'width':width,'height':height});p.goto(url+'/health');rev=p.evaluate(LOAD)
            p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=False));p.evaluate((src/'solid.js').read_text('utf-8-sig'));p.evaluate((src/'parts.js').read_text('utf-8-sig'))
            results[str(scale)]={}
            for part in ('actual','core','full'):
                p.evaluate('x=>treatment(x)',part);entries=render(p,subjects); table={}
                for key,r in entries.items():
                    bins={}
                    for v in r['alpha']:
                        i,alpha=divmod(v,256);x=i%width;y=i//width;label=f'{x//scale},{y//scale}';bins[label]=bins.get(label,0)+alpha
                    table[key]=dict(bodyPixels=r['r'][0],onBodyRGB=r['r'][4],equivalentFull360Pixels=r['r'][1]/(scale**2*255),projectedAlphaSums=bins)
                results[str(scale)][part]=table
            p.close()
    write(w/'dense.json',dict(revision=rev,grids=results))
if __name__=='__main__':main()
