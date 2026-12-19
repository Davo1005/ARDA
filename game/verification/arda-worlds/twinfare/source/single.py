from capture import *
def main():
    url,frames,out=sys.argv[1:];source,meta=inputs_from(json.loads(read_file(Path(frames))));src=Path(__file__).parent;w=Path(out);trace={str(t):source[f'c5/SS/432/{t}']for t in range(4)};results={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        for sm in (False,True):
            p=br.new_page(viewport=dict(width=360,height=204));p.add_init_script("""const old=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,v,...a){if(k==='webgl')v={...v,antialias:false};return old.call(this,k,v,...a)}""")
            p.goto(url.rstrip('/')+'/health');rev=p.evaluate(LOAD);p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=360,height=204,smooth=sm))
            aa=p.evaluate("()=>({attributes:view.depot.gl.getContextAttributes(),samples:view.depot.gl.getParameter(view.depot.gl.SAMPLES)})")
            assert aa['attributes']['antialias']==False
            results['360-on'if sm else'360-off']=dict(gl=aa,samples=run_samples(p,trace,True));p.close()
    write(w/'single-sample.json',dict(revision=rev,results=results))
if __name__=='__main__':main()
