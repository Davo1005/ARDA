"""Time the two reticle painters and an empty scoped control on a shared local canvas."""
import argparse
import hashlib
import json
import statistics
from pathlib import Path
from playwright.sync_api import sync_playwright


def painter(package):
    script = (package/"wwwroot/long-emitter-view.js").read_text(encoding="utf8")
    return "function drawLongHit(" + script.split("export function drawLongHit(")[1]


def measure(browser, versions):
    page = browser.new_page()
    for k, code in enumerate(versions):
        page.evaluate("() => {window.paint"+str(k)+"="+code+"}")
    rows = page.evaluate("""() => {
        const canvas=document.createElement('canvas');
        canvas.width=640; canvas.height=360;
        const ctx=canvas.getContext('2d',{willReadFrequently:true});
        const run=fn=>{
            const start=performance.now();
            for(let i=0;i<300;i++)fn(ctx,105);
            ctx.getImageData(320,180,1,1);
            return (performance.now()-start)*1000/300;
        };
        const records=[];
        const tests={original:window.paint0,current:window.paint1,empty:()=>{}};
        for(let i=-6;i<30;i++){
            const keys=Object.keys(tests);
            if(i%2)keys.reverse();
            const row=Object.fromEntries(keys.map(k=>[k,run(tests[k])]));
            if(i>=0)records.push(row);
        }
        return records;
    }""")
    page.close()
    return dict(medianMicroseconds={k:round(statistics.median(r[k] for r in rows),3) for k in rows[0]},
                batch=300,ageMs=105,rows=rows,
                functions=[hashlib.sha256(code.encode()).hexdigest() for code in versions])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("before","after","out"):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        report=measure(browser,[painter(args.before),painter(args.after)])
    print(report["medianMicroseconds"])
    args.out.write_bytes((json.dumps(report,indent=2)+"\n").encode())
