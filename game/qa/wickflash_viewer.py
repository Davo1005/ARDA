"""Check every offline comparison and all marker lifespan controls."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1] / "verification/arda-worlds/wickflash"
WALK = """async () => {
    const groups=[...document.querySelectorAll('.group')];
    function choose(group,i){
        const button=groups[group].querySelectorAll('button')[i];
        button.click();
        if(button.getAttribute('aria-pressed')!=='true')throw Error('state');
    }
    function fits(){
        if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+innerWidth);
    }
    const seen={};
    for(let n=0;n<72;n++){
        let rest=n;
        for(let i=4;i>=0;i--){
            const size=i<2?3:2;
            choose(i,rest%size);
            rest=Math.floor(rest/size);
        }
        const images=[...document.querySelectorAll('figure img')];
        await Promise.all(images.map(img=>img.decode()));
        const file=images[0].src.split('/').pop();
        if(!images[1].src.endsWith('/after/'+file)||!images[0].src.endsWith('/before/'+file))throw Error(file);
        if(images.some(img=>img.naturalWidth!==640||img.naturalHeight!==360))throw Error('size');
        await new Promise(requestAnimationFrame);
        seen[file]=['old','new'].map(id=>Number(document.getElementById(id).textContent.match(/[0-9]+/)?.[0]||0));
        const result=document.getElementById('result');
        if(result.hasAttribute('data-miss')!==file.includes('-miss-'))throw Error('outcome');
        if(!document.getElementById('play').href.endsWith(file.startsWith('salt-')?'salt-archive':'yerevan'))throw Error('world');
        fits();
    }
    choose(0,0);
    choose(1,1);
    choose(3,1);
    for(let c=1;c<=2;c++)for(let zoom=0;zoom<2;zoom++)for(let mode=0;mode<2;mode++){
        choose(5,c);choose(2,zoom);choose(4,mode);
        const imgs=[...document.querySelectorAll('figure img')];
        await Promise.all(imgs.map(img=>img.decode()));
        const name=(c===1?'west':'east')+'-'+(zoom?'3x':'1x')+'-'+(mode?'canvas':'webgl')+'.webp';
        if(!imgs.every(img=>img.src.endsWith('/crossing/photos/'+img.id+'/'+name)))throw Error(name);
        seen[name]=['old','new'].map(id=>Number(document.getElementById(id).textContent.match(/[0-9]+/)?.[0]||0));
        fits();
    }
    for(let i=0;i<4;i++){
        choose(6,i);
        const img=document.getElementById('sample');
        await img.decode();
        if(!img.src.endsWith('/'+[0,105,145,175][i]+'.png'))throw Error('delay');
        fits();
    }
    return seen;
}"""


def verify(screens):
    expected = {}
    for base in ("edges","edges/crossing"):
        check_files(base,expected)
    verify_ui(screens,expected)


def check_files(base,expected):
    receipt = json.loads((ROOT/base/"receipt.json").read_bytes())
    photos = receipt["photos"]
    for name in photos["before"]:
        expected[name] = []
        for stage in ("before","after"):
            record = photos[stage][name]
            frame = ROOT/base/"photos"/stage/name
            assert sha256(frame.read_bytes()).hexdigest() == record["sha256"]
            expected[name].append(record["hudPixels"])


def verify_ui(screens,expected):
    assert len(expected)==80
    signal = json.loads((ROOT/"signal/signal.json").read_bytes())
    for age,record in signal["frames"].items():
        assert sha256((ROOT/"signal"/(age+".png")).read_bytes()).hexdigest()==record["sha256"]
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome") as browser:
        for width in (1280, 768, 320):
            errors = []
            page = browser.new_page(viewport={"width":width,"height":860})
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("requestfailed",lambda r: errors.append(r.url))
            page.goto((ROOT/"index.html").as_uri())
            page.locator("#after").evaluate("img=>img.decode()")
            if screens:
                screens.mkdir(exist_ok=True,parents=True)
                page.screenshot(path=screens/f"{width}.png",full_page=True)
            assert page.evaluate(WALK)==expected
            assert not errors,errors
            print(width, "80 pairs and 4 delay settings passed", flush=True)
            page.close()


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens",type=Path)
    verify(parser.parse_args().screens)
