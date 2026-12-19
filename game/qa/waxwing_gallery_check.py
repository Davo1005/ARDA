"""Exercise the local Coil Market comparison with no web server."""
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
        let choices=0, pairs=0, shots=0;
        for (let i=0;i<letter.length;i++) {
            for (const [n,button] of ["left","right"].entries()) {
                show(i);
                await decode("scene");
                for (const link of ["wide","small"]) {
                    const photo = new Image();
                    photo.src=$(link).href;
                    await photo.decode();
                }
                $(button).click();
                if(step!==letter[i].links[n].step)throw Error(button);
                choices++;
            }
        }
        $("reset").click();
        for(const renderer of ["WebGL","Canvas"]){
            change("renderer",renderer);
            for(let i=0;i<order.length;i++){
                await decode("compare");
                if($("compare").naturalWidth!==1282)throw Error("Missing pair");
                $("next").click();
                pairs++;
            }
        }
        for(const r of ["ab","ba"]){
            change("route",r);
            for(const policy of ["aim","parked"]){
                change("policy",policy);
                for(const b of $("ticks").children){
                    if(policy==="parked" && +b.textContent<258)continue;
                    b.click();
                    await Promise.all([decode("cyan"),decode("amber")]);
                    if(!$("readout").textContent.includes("Tick "+b.textContent+" "))throw Error(b.textContent);
                    shots+=2;
                }
            }
        }
        if(document.documentElement.scrollWidth>innerWidth)throw Error("Layout overflow");
        return {choices,pairs,shots};
    }""")
    assert not errors and result == dict(choices=26, pairs=68, shots=40), (errors, result)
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
