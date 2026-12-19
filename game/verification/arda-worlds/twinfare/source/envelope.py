from capture import *
def main():
    url,frames,folder,mode=sys.argv[1:];source,meta=inputs_from(json.loads(read_file(Path(frames))));src=Path(__file__).parent;w=Path(folder);width,h,smooth=MODES[mode]
    trace={str(t):source[f'c5/SS/432/{t}']for t in range(4)}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        p=br.new_page(viewport=dict(width=width,height=h));p.goto(url+'/health');rev=p.evaluate(LOAD);p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=width,height=h,smooth=smooth));env=p.evaluate((src/'envelope.js').read_text('utf-8-sig'));p.evaluate((src/'scene.js').read_text('utf-8-sig'),True)
        out={}
        for label in ('original','full','replace'):
            p.evaluate('k=>variants(k)',label);out[label]=run_samples(p,trace,True)
        for v in sorted({o['mesh']for o in env['intersecting']}):
            if v=='frontline-screen-7':continue
            p.evaluate('key=>treat([key])',v);out['omit-'+v]=run_samples(p,trace,True)
        write(w/(mode+'-envelope.json'),dict(revision=rev,extent=env,groups=out));print(mode,{k:[r['row'][4] for r in v.values()]for k,v in out.items() if v!=out['original']},flush=True)
if __name__=='__main__': main()
