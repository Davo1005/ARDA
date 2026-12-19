"""Exercise the local Sunletter gallery without a running game or network."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, directory):
    checks = []
    for width in (320, 1120):
        page = browser.new_page(viewport=dict(width=width, height=740), has_touch=width == 320)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((directory / 'index.html').resolve().as_uri())
        assert not errors, errors
        row = page.evaluate("""async ()=>{
         const result={width:innerWidth,photos:0,contactCells:0,stops:0,pairs:0,states:0,firstSight:0};
         const change=(name,i)=>{const s=$(name);s.selectedIndex=i;s.onchange()};
         const check=async(...names)=>{
          await Promise.all(names.map(id=>$(id).decode()));
          for(const n of names)if(!$(n).naturalWidth)throw Error($(n).src);
          if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow '+names);
         };
         for(const engine of [0,1])for(const lens of [0,1]){
          change('engine',engine);change('zoom',lens);
          for(const b of $('stages').children){b.click();await check('signalPhoto');result.states++}
          change('backend',engine);change('lens',lens);
          for(let i=0;i<15;i++){
           change('place',i);await check('before','after');
           if($('before').naturalWidth!==1602)throw Error('photo size');
           result.pairs++;
          }
         }
         for(const pos of [0,50,100]){$('slider').value=pos;slide();if(!$('after').style.clipPath)throw Error('clip')}
         for(const b of $('chapters').children){b.click();await check('desktop','phone');result.stops++}
         for(const v of [0,1])for(const g of [0,1,2]){
          change('gaze',g);
          change('side',v);
          for(const b of $('ticks').children){b.click();await check('actor');result.firstSight++}
         }
         result.replies=0;result.late=0;
         for(let size=0;size<2;size++){
          change('size',size);
          $('clear').click();
          for(let j=0;j<12;j++){
           const h=(j+9)%12+1;
           await check('answer');
           if(!$('answer').src.endsWith('-aim'+h+'.jpg'))throw Error('wrong hour');
           $('send').click();await check('answer');
           if((h===1)!==$('copy').textContent.includes('green seal')||!$('send').disabled)throw Error('wrong response');
           if(h===1){
            if(!$('turn').disabled)throw Error('missing receipt');
            $('clear').click();
            for(let k=0;k<3;k++)$('turn').click();
           }
           $('turn').click();result.replies++;
          }
         }
         for(let i=0;i<24;i++){
          change('area',i);
          for(const b of $('direction').children){b.click();await check('cross');result.photos++}
          for(const b of $('marks').children){
           b.click();if($('board').children.length!==64)throw Error('seats');
           [...$('board').children].forEach((cell,j)=>{
            cell.click();if(cell.getAttribute('aria-pressed')!=='true'||cell.textContent!==String(D.worlds[i].matrix[mark].flat()[j]??'–'))throw Error('wrong data');
            if(cell.dataset.late==="true")result.late++;result.contactCells++;
           });
          }
         }
         return result
        }""")
        assert not errors, errors
        page.goto((directory / 'index.html').resolve().as_uri()+'#kestrel-cableway')
        page.wait_for_function("document.getElementById('scores').textContent.includes('Kestrel')")
        page.goto((directory / 'index.html').resolve().as_uri()+'#observatory')
        page.wait_for_function("document.getElementById('time').textContent.includes('7.82 s later')")
        assert not errors, errors
        assert row == dict(width=width, replies=24, late=186, pairs=60, contactCells=3072,
                           photos=48, stops=9, states=28, firstSight=42)
        checks.append(row)
        page.close()
    return checks


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gallery", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as chrome:
        results = check(chrome, args.gallery)
    if args.output:
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_text(json.dumps(results, indent=2)+"\n", encoding="utf8")
    print(results)
