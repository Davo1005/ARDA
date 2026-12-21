"""Profile four consecutive controlled visits, including the first delayed lobby draw."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import mean,median
import json
from foldsignal_draw import ROOT, SCRATCH, SIDES, PROBE, SUMMARY, TOOLS, page_for, sync_playwright, values
from echofoil_draw_glaze import clean

DETAIL="""async()=>{
  const {ArenaView}=await import('/arena.js');
  const {SoftwareWorld}=await import('/world-renderer.js');
  const setup=ArenaView.prototype.setArena,draw=SoftwareWorld.prototype.draw;
  ArenaView.prototype.setArena=function(...args){
    const done=setup.apply(this,args);
    if(this.canvas.id!=='inspect-view')return done;
    done.then(()=>{
      const inspect=this,original=inspect.tray;
      const result=window.phase={hasShadeMask:!!inspect.trayLighting.bits};
      inspect.tray=function(...args){
        if(result.geometry!==undefined)return original.apply(this,args);
        const start=performance.now();
        const g=original.apply(this,args);
        result.built=performance.now();
        result.geometry=result.built-start;
        result.vertices=g.data.length/8;
        result.maskBytes=inspect.trayLighting.bits?.byteLength;
        return g;
      };
    });
    return done;
  };
  SoftwareWorld.prototype.draw=function(ctx,...args){
    if(ctx.canvas.id!=='inspect-view'||phase.raster!==undefined)return draw.call(this,ctx,...args);
    const start=performance.now();
    const ok=draw.call(this,ctx,...args);
    phase.raster=performance.now()-start;
    phase.prepareMesh=start-phase.built;
    phase.surface=[this.w,this.h];
    phase.tileSizes=[...new Set([...this.finishes.values()].map(v=>v?.[0]?.size??0))].sort();
    delete phase.built;
    return ok;
  };
}"""


def repeat(browser,url,delay):
    page,errors=page_for(browser,url,True)
    for js in (PROBE,TOOLS,DETAIL):
        page.evaluate(js)
    results=[]
    for i in range(4):
        if delay and i==1:
            page.wait_for_timeout(delay)
        row=page.evaluate('timeVisit()')
        if not i:
            page.wait_for_function('completedPreviews.length>0')
        row.update(page.evaluate(SUMMARY))
        info=page.evaluate('window.phase')
        assert row['visible'] and row['focused'] and not row['lobby']
        stats=values(row)
        info.update(entry=stats['total'],draw=stats['draw'],wait=stats['toDraw'],
                    close=row['closeMs'],lobby=stats['onReturn'])
        results.append(info)
    assert not errors,errors
    page.close()
    return results


def capture(args):
    args.folder.mkdir(exist_ok=True,parents=True)
    rows=[]
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--disable-webgl','--mute-audio'])as browser:
        for i in range(6):
            delay=160 if i>=4 else 0
            order=SIDES if i%2==0 else SIDES[::-1]
            pair={side:repeat(browser,vars(args)[side],delay)for side in order}
            rows.append(dict(delay=delay,pair=pair))
            print(i,[[r['draw']for r in pair[side]]for side in SIDES],flush=True)
            path=args.folder/'repeat.json'
            path.write_bytes(json.dumps(clean(dict(browser=browser.version,rows=rows))).encode())


def summarize(rows):
    assert len(rows)==6
    metrics=('entry','wait','draw','geometry','prepareMesh','raster','close','lobby')
    summaries={}
    for label,group in [('immediate',rows[:4]),('delayed',rows[4:])]:
        assert all(item['delay']==(0 if label=='immediate' else 160)for item in group)
        outcome=summaries[label]={}
        for side in SIDES:
            visits=[record['pair'][side] for record in group]
            for chain in visits:
                assert len(chain)==4
                assert [r['hasShadeMask']for r in chain]==[False,True,True,True]
                assert len({(r['vertices'],r['maskBytes'],*r['surface'])for r in chain})==1
                assert chain[0]['lobby']>0
                assert all(r['draw']>=r['geometry']+r['prepareMesh']+r['raster']-.1 for r in chain)
            observed=[sum(r['entry']+r['close']+r['lobby']for r in chain) for chain in visits]
            byVisit=[{k:round(median(t[k]for t in items),2) for k in metrics}for items in zip(*visits)]
            outcome[side]=dict(count=len(visits),sumMean=round(mean(observed),2),visits=byVisit)
    return summaries


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('action',choices=('capture','seal','verify'))
    p.add_argument('--before',default='http://127.0.0.1:5081')
    p.add_argument('--after',default='http://127.0.0.1:7343')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    dest=ROOT/'repeat.json'
    if args.action=='capture':
        capture(args)
    else:
        if args.action=='seal':
            report=json.loads((args.folder/'repeat.json').read_bytes())
            report['summary']=summarize(report['rows'])
            ROOT.mkdir(exist_ok=True,parents=True)
            dest.write_bytes((json.dumps(report,separators=(',',':'))+'\n').encode())
        report=json.loads(dest.read_bytes())
        assert report['summary']==summarize(report['rows'])
        print('Verified 48 visits',report['summary'])
