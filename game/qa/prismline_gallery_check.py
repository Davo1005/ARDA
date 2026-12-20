"""Check every Prismline comparison and both ends of every crossing offline."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

CHECK = """async ()=>{
  const seen=new Set();
  const ensure=(test,msg)=>{if(!test)throw Error(msg)};
  async function photo(id,link,file){
    const img=$(id);
    await img.decode();
    ensure(img.complete && img.naturalWidth===1282 && img.naturalHeight===400,file);
    ensure(img.src.endsWith('/art/'+file) && $(link).href===img.src,file);
    ensure(document.documentElement.scrollWidth<=innerWidth,'Horizontal overflow at '+file);
    seen.add(file);
  }
  async function check(key){
    const p=data.pairs[key];
    ensure($('pulse').textContent===(p.pulse?'Shot clear':'Shot blocked'),key);
    for(let i=0;i<2;i++){
      for(let j=0;j<(p.focus?3:2);j++){
        const ref=scale===2;
        const l=p[ref?'WebGL':mode],r=p[ref?'Canvas':mode];
        await photo('photo','file',ref?p.reference:scale?r.crop:r.photo);
        ensure($('old').textContent.endsWith(' '+l.pre.support.length+' px'),key);
        ensure($('now').textContent.endsWith(' '+r.post.support.length+' px'),key);
        $('scale').click();
      }
      $('view').click();
    }
  }
  for(let n=388;n<=390;n++){
    $('ticks').children[n-388].click();
    for(let e=0;e<2;e++){
      for(let h=0;h<2;h++){
        await check('ab-c6a7-'+(e?'a7':'c6')+'-aim-'+n+(h?'':'-held'));
        $('held').click();
      }
      $('eyes').click();
    }
  }
  for(const opt of [...$('other').options].slice(1)){
    $('other').value=opt.value;
    $('other').dispatchEvent(new Event('change'));
    ensure($('held').hidden,opt.value);
    await check(opt.value);
    $('eyes').click();
    ensure($('other').value===data.pairs[opt.value].other,opt.value);
  }
  for(const s of data.worlds){
    ensure($('district').value===s.key,s.key);
    for(const way of s.ways){
      for(const name of ['Canvas','WebGL']){
        await photo('world','large',way[name].photo);
        ensure($('clue').textContent===way.clue,s.key);
        $('engine').click();
      }
      $('return').click();
    }
    $('next').click();
  }
  $('prev').click();
  ensure(world===23,'Previous world');
  $('district').selectedIndex=8;
  $('district').dispatchEvent(new Event('change'));
  ensure(world===8 && $('district').value==='opal-viaduct','Direct world choice');
  return {width:innerWidth,views:Object.keys(data.pairs).length,crossings:data.worlds.length*2,images:seen.size};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    folder = args.folder.resolve()
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel="chrome") as browser:
        for width in (320, 1120):
            page = browser.new_page(viewport=dict(width=width, height=740), offline=True)
            errors = []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.goto((folder/"index.html").as_uri())
            result = page.evaluate(CHECK)
            assert result == dict(width=width, views=24, crossings=48, images=186), result
            assert not errors, errors
            results.append(result)
            page.close()
    print(results)
    (folder/"gallery.json").write_text(json.dumps(results, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
