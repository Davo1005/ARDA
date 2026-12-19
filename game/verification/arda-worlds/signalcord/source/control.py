"""Isolate individual original face materials and the archived reader-splice control."""
from common import *
def main():
    url,fn,folder,mode=sys.argv[1:];root=Path(__file__).parent;w=Path(folder);src=json.loads(read_file(Path(fn)));inputs,meta=inputs_from(src);width,height,smooth=MODES[mode]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--mute-audio','--disable-renderer-backgrounding'])as br:
        p=br.new_page(viewport=dict(width=width,height=height));p.goto(url+'/health');rev=p.evaluate(LOAD);assert rev==src['revision']
        p.evaluate((root/'probe.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
        results={};material={}
        if mode=='800-off':
            p.evaluate("""async()=>{const {equipAvatar,skinForPlayerDevice}=await import('/loadout-model.js'),{getAvatarModel}=await import('/avatar-model.js');window.sourceParts=a=>equipAvatar(getAvatarModel(a.modelId,a.team),a.activeSlot,skinForPlayerDevice(a),0).parts;}""")
            p.evaluate((root/'profile.js').read_text('utf-8-sig'),dict(width=width,height=height,smooth=smooth))
            for k,q in inputs.items():
                sh,st,offset,t=k.split('/')
                if st in ('SS','CC')and abs(int(offset))==432 and int(t)<=3:
                    v=p.evaluate('q=>spindleProfile({...q,auditMaterials:true})',q);material[k]=v['materialCoverage']
        p.evaluate("""()=>{const s=view.scene;const keep=s.instances.filter(v=>v.mesh!=='reader-splice');if(s.instances.length-keep.length!==1)throw Error('Expected single splice');view.depot.setScene({...s,instances:keep},'depot');}""")
        results=run_samples(p,inputs)
        write(w/(mode+'-control.json'),dict(revision=rev,rollback=results,materialCoverage=material));print('control',mode,len(results),len(material),flush=True)
if __name__=='__main__':main()
