"""Exercise the local Coil Market corner comparison with no web server."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def check(browser, directory, width):
    page = browser.new_page(viewport=dict(width=width, height=880), has_touch=width==320)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((directory / "index.html").resolve().as_uri())
    result = page.evaluate("""async () => {
        const decode = async id => {
            await $(id).decode();
            if (!$(id).naturalWidth) throw Error(id);
        };
        const change = (id, value) => {
            $(id).value=value;
            $(id).dispatchEvent(new Event('change'));
        };
        let pairs=0,crops=0,trace=0,views=0;
        for(const r of ["WebGL","Canvas"]){
            change("engine",r);
            change("mode",r);
            for(let i=0;i<keys.length;i++){
                await decode("frame");
                if($("frame").naturalWidth!==1282)throw Error("Missing pair");
                $("next").click();
                pairs++;
            }
            for(const dest of ["ab","ba"]){
                change("marks",dest);
                for(const camera of ["0","1"]){
                    change("team",camera);
                    for(const pair of ["c2a2","c6a3"]){
                        change("pair",pair);
                        for(const b of buttons){
                            b.click();
                            await decode("view");
                            if($("view").naturalWidth!==1282 || $("ray").getAttribute("d").includes("NaN"))throw Error(b.textContent);
                            if(+b.value===36 && !$("depth").textContent.includes("63.23"))throw Error("Impact");
                            if(+b.value===37 && !$("distance").textContent.includes("+8.8410"))throw Error("Gap");
                            trace++;
                            if(pair==="c2a2"){
                                $("zoom").click();
                                await decode("view");
                                if($("view").src.includes("crop-"))throw Error("Full view");
                                $("zoom").click();
                                await decode("view");
                                if(!$("view").src.includes("crop-"))throw Error("Crop");
                                crops++;
                            }
                        }
                    }
                }
            }
        }
        for(const dest of ["ab","ba"]){
            change("assign",dest);
            for(const k of Object.keys(shots[dest])){
                change("which",k);
                await Promise.all([decode("old"),decode("new")]);
                views++;
            }
        }
        if(document.documentElement.scrollWidth>innerWidth)throw Error("Layout overflow");
        return {pairs,crops,trace,views};
    }""")
    assert not errors and result == dict(pairs=184, crops=32, trace=64, views=18), (errors, result)
    page.close()
    return dict(width=width, **result)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        reports=[check(browser,args.archive,width) for width in (320,1120)]
    args.output.write_bytes((json.dumps(reports,indent=2)+"\n").encode())
    print(reports)
