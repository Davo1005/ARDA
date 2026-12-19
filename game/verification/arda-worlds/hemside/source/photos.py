from common import *
def main():
    url,archive,folder,mode=sys.argv[1:];w=Path(folder);src=Path(__file__).parent;ww,h,sm=MODES[mode]
    basis,alias,meta=framesets(json.loads(read_file(Path(archive))));folder=w/'photos';folder.mkdir(exist_ok=True,parents=True)
    keys=[(f'CC/{i}',t)for i in (16,104)for t in range(12,16)]+[('SC/102',0)]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio'])as br:
        p=br.new_page(viewport=dict(width=ww,height=h));p.goto(url+'/health');rev=p.evaluate(LOAD)
        p.evaluate((src/'probe.js').read_text('utf-8-sig'),dict(width=ww,height=h,smooth=sm))
        for group,t in keys:
            key=f'moving/a8>c8/{group}/west/duel/{t}';png=p.evaluate('q=>stepPhoto(q)',basis[alias[key]])
            (folder/(mode+'-'+group.replace('/','-')+'-t'+str(t)+'.png')).write_bytes(base64.b64decode(png))
if __name__=='__main__':main()
