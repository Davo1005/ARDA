"""Compare matched local 1v1 browser samples. Use two Windows publish directories."""
import argparse
import json
import statistics
import time
from pathlib import Path

import psutil
from playwright.sync_api import sync_playwright

from frontline_load_check import local_build
from trigger_room import connect


def probe(browser, package):
    errors=[]
    with local_build(package) as url:
        process,=[p for p in psutil.Process().children() if p.name()=='PrismYard.Server.exe'
                  and p.cmdline()[-1]==url]
        page,peer=connect(browser,url,0,errors)
        packets=[]
        page.bring_to_front()
        page.wait_for_function('()=>window.current && current.activeSlot===19')
        if page.locator('#resume').is_visible():
            page.locator('#resume').click()
        page.locator('#arena-view').focus()
        cdp=page.context.new_cdp_session(page)
        cdp.send("Performance.enable")
        cdp.send("Network.enable")
        # Count only application text bytes. Do not retain identifiers or packets.
        cdp.on("Network.webSocketFrameReceived",
               lambda e: packets.append(len(e["response"]["payloadData"].encode())))
        page.wait_for_timeout(1200)

        def metrics():
            items=cdp.send("Performance.getMetrics")['metrics']
            values={r['name']:r['value'] for r in items}
            cpu=process.cpu_times()
            return time.monotonic(),cpu.user+cpu.system,values['TaskDuration'],values['JSHeapUsedSize']

        packets.clear()
        start=metrics()
        page.evaluate("""() => {
          window.times=[];
          window.sampling=true;
          function update(t){ if(sampling){ times.push(t); requestAnimationFrame(update); } }
          requestAnimationFrame(update);
        }""")
        for _ in range(4):
            page.keyboard.press('Space')
            page.wait_for_timeout(510)
        page.wait_for_timeout(380)
        end=metrics()
        times,rounds=page.evaluate('()=>{sampling=false;return [times,current.pulseSequence]}')
        assert rounds==4 and len(times)>10 and len(packets)>15 and not errors, (rounds,len(times),len(packets),errors)
        intervals=sorted(b-a for a,b in zip(times,times[1:]))
        elapsed=end[0]-start[0]
        result=dict(seconds=elapsed,accepted=rounds,packets=len(packets),bytesPerFrame=statistics.mean(packets),
                    serverCpuMsPerSec=1000*(end[1]-start[1])/elapsed,
                    tabTaskMsPerSec=1000*(end[2]-start[2])/elapsed,
                    rssMiB=process.memory_info().rss/2**20,heapMiB=end[3]/2**20,
                    callbackMedianMs=statistics.median(intervals),callbackP95Ms=intervals[int(.95*len(intervals))])
        page.close()
        peer.close()
        return {k:round(v,3) for k,v in result.items()}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('before','after','report'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    runs={'before':[],'after':[]}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for i in range(4):
            for tag in list(runs)[::1 if i%2==0 else -1]:
                sample=probe(browser,getattr(args,tag))
                print(tag,sample,flush=True)
                runs[tag].append(sample)
    summary={tag:{k:round(statistics.median(r[k] for r in group),3) for k in group[0]}
             for tag,group in runs.items()}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_bytes((json.dumps(dict(median=summary,runs=runs),indent=2)+'\n').encode())
    print(summary)
