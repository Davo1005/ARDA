"""Check each new equip-worker painting against cached and synchronous pixels."""
from argparse import ArgumentParser
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from verify_web_package import environment, local_game, sha

SLOTS=(24,26,30,25)

PROBE="""async ({items,fail})=>{
  const {supportForGrip}=await import('/assets/arda/devices/held-firearm.js');
  const worker=new Worker('/assets/arda/devices/equip-worker.js',{type:'module'});
  const results=[];
  try{
    for(const {slot,id} of items)for(const team of ['cyan','amber'])for(const scale of [512,720]){
      const data=await new Promise((resolve,reject)=>{
        const timer=setTimeout(()=>reject(Error('missing reply')),10000);
        worker.onmessage=e=>{clearTimeout(timer);resolve(e.data)};
        worker.onerror=()=>reject(Error('worker failed'));
        worker.postMessage({slot,team,skin:id,scale,support:supportForGrip(slot)});
      });
      if(fail&&slot===24){
        if(data!==null)throw Error('missed module failure');
        results.push(null);
        continue;
      }
      if(data?.id!==id)throw Error('wrong skin '+id);
      const {width,height,pixels}=data.image;
      const ctx=document.createElement('canvas').getContext('2d',{willReadFrequently:true});
      ctx.canvas.width=width;ctx.canvas.height=height;
      ctx.putImageData(new ImageData(pixels,width,height),0,0);
      const bytes=ctx.getImageData(0,0,width,height).data;
      const digest=await crypto.subtle.digest('SHA-256',bytes);
      results.push([...new Uint8Array(digest)].map(x=>x.toString(16).padStart(2,'0')).join(''));
      ctx.canvas.width=0;
    }
    return results;
  }finally{worker.terminate()}
}"""


def jobs(skins,fail):
    return [row for slot in SLOTS for row in
            [item for item in skins['finishes'] if item['slot']==slot][:(1 if fail else None)]]


def verify(data,skins):
    assert data['server']==skins['server']
    for fail,key,count in [(False,'normal',160),(True,'missing',16)]:
        expected=[None if fail and row['slot']==24 else row[team+str(scale)]
                  for row in jobs(skins,fail) for team in ('cyan','amber') for scale in (512,720)]
        assert len(expected)==count and expected==data[key]
    assert data['blocked']>=1


def run(game,skins):
    from playwright.sync_api import sync_playwright
    assert sha((game/'PrismYard.Server.dll').read_bytes())==skins['server']
    with TemporaryDirectory() as directory,sync_playwright() as pw:
        work=Path(directory)
        with local_game(work,game,environment(work)) as server,pw.chromium.launch(channel='chrome') as browser:
            result=dict(server=skins['server'],chrome=browser.version,blocked=0)
            def block(route):
                result['blocked']+=1
                route.abort()
            for fail,key in [(False,'normal'),(True,'missing')]:
                tab=browser.new_page()
                tab.goto(f'http://127.0.0.1:{server.port}/health')
                if fail:
                    # The foreground catalog must remain available for fallback.
                    tab.evaluate("async()=>{await import('/assets/arda/devices/held-firearm.js')}")
                    tab.context.route('**/finishes/mp5-sd/index.js',block)
                items=[dict(slot=row['slot'],id=row['id']) for row in jobs(skins,fail)]
                result[key]=tab.evaluate(PROBE,dict(items=items,fail=fail))
                tab.close()
            verify(result,skins)
            return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    for field in ('game','skins','out'):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    if not __debug__ or args.out.exists() or args.out.resolve().is_relative_to(args.game.resolve()):
        parser.error('Use assertions and an unused report path outside the game')
    report=run(args.game.resolve(),json.loads(args.skins.read_bytes()))
    args.out.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    print('Matched all 160 finished images and recovered from a missing module.')
