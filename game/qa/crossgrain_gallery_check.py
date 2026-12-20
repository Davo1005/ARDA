"""Check all Crossgrain photographs, timing controls and labels without a server."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright


CHECK = """async ()=>{
  const seen=new Set();
  let stats=0;
  const select=(id,i)=>{
    $(id).selectedIndex=i;
    $(id).dispatchEvent(new Event('change'));
  };
  const ensure=(ok,why)=>{if(!ok)throw Error(why)};
  const fits=()=>ensure(document.documentElement.scrollWidth<=innerWidth,'Page overflow');
  const picture=async expected=>{
    const image=$('capture');
    await image.decode();
    ensure(image.naturalWidth===1282 && image.naturalHeight===400,'Missing picture');
    ensure(image.src.endsWith('/art/'+expected.photo) && $('large').href===image.src,expected.photo);
    ensure($('caption').textContent.includes(expected.support+' rival pixels'), 'Support');
    seen.add(expected.photo);
    fits();
  };
  for(let r=0;r<2;r++){
    select('order',r);
    for(let s=0;s<2;s++){
      select('resolution',s);
      ensure($('phases').rows.length===6 && $('size').textContent.includes(s?'360':'640'),'Stage count');
      for(const cam of ['moving','parked']){
        $(cam).click();
        for(const which of ['median','p95']){
          $(which).click();
          const target=data.runs[r][s];
          const values=[...document.querySelectorAll('.value')].map(n=>n.textContent);
          for(const [i,b] of ['before','after'].entries()){
            ensure(values[i]===target[b][cam][which].toFixed(2)+' ms','Incorrect frame time');
          }
          stats++;
          fits();
        }
      }
    }
  }
  for(const p of data.pairs){
    ensure($('location').value===p.name,'Location');
    await picture(p.ends[0]);
    $('swap').click();
    await picture(p.ends[1]);
    $('swap').click();
    $('next').click();
  }
  $('prev').click();
  await picture(data.pairs.at(-1).ends[0]);
  select('location',0);
  await picture(data.pairs[0].ends[0]);
  return {width:innerWidth,stats,images:[...seen].sort()};
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    args = parser.parse_args()
    folder = args.folder.resolve()
    photos = sorted(json.loads((folder / 'art/crossgrain.json').read_bytes())['photos'])
    assert len(photos) == 52
    results = []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width in (320, 1120):
            page = browser.new_page(viewport=dict(width=width, height=760), offline=True)
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.goto((folder/'index.html').as_uri())
            result = page.evaluate(CHECK)
            assert result == dict(width=width, stats=16, images=photos)
            assert not errors, errors
            results.append(dict(width=width, stats=result['stats'], images=len(photos)))
            page.close()
    print(results)
    (folder/'gallery.json').write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')


if __name__ == '__main__':
    main()
