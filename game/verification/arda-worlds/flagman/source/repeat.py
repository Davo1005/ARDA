"""Independently replay signed 432 mm phone frames in a fresh browser."""
import sys
from capture import *
def main():
    url,frames,folder=sys.argv[1:];raw=json.loads(read_file(Path(frames)));groups=load_frames(raw);folder=Path(folder)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        p=br.new_page(viewport=dict(width=360,height=204));p.goto(url.rstrip('/')+'/health');assert p.evaluate(LOAD)==raw['revision']
        p.evaluate(Path(__file__).with_name('probe.js').read_text('utf-8-sig'),dict(width=360,height=204,smooth=True))
        output={}
        for sh,angle in [('c5',432),('a5',-432)]:
            q=groups[f'{sh}/SS/{angle}']
            for t in (0,1,2,3):
                key,payload,f=q[t]
                results=p.evaluate('q=>[0,1,2].map(()=>stepSample(q))',payload)
                output[key]=[dict(bodyPixels=len(r['v']),onBodyRGB=r['onBody'],rawRGB=r['colorPixels'],bodyHash=packed(r['v'])) for r in results]
        write(folder/'repeat-360.json',dict(revision=raw['revision'],mode='360-on',rows=output))
if __name__=='__main__':main()
