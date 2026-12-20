"""Open the Glint exhibit as a local file in offline Chrome and test every photo control."""
import argparse
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import write


TEST = """async expected=>{
  const $=id=>document.getElementById(id), seen=new Set();
  const require=(ok,note)=>{if(!ok)throw Error(note)};
  const keys=Object.keys(expected.details);
  async function settled(i){
    for(let j=0;j<30;j++){
      if($('choose').selectedIndex===i && $('actor').textContent.startsWith('View '+(i+1)+' /')){
        await Promise.all([...document.images].map(img=>img.decode()));
        return;
      }
      await new Promise(r=>requestAnimationFrame(r));
    }
    throw Error('Navigation failed at '+i);
  }
  $('measure').open=true;
  let states=0;
  for(const [i,key] of keys.entries()){
    $('choose').selectedIndex=i;
    $('choose').dispatchEvent(new Event('change'));
    await settled(i);
    const clear=expected.details[key].pulse;
    require($('state').textContent===(clear?'Clear':'Blocked'),key);
    require($('body').textContent.includes(clear?'without the weapon':'zero body pixels'),key);
    for(const field of ['rival','empty','cropRival','cropEmpty','overlay']){
      const button=document.querySelector('[data-view="'+field+'"]');
      button.click();
      require(button.getAttribute('aria-pressed')==='true','Button '+field);
      for(const mode of ['WebGL','Canvas']){
        const row=expected.renders[mode][key], box=$(mode), image=box.querySelector('img');
        await image.decode();
        require(image.width>0 && image.naturalWidth===640 && image.naturalHeight===360,key);
        require(image.getAttribute('src')===row[field] && image.src===box.querySelector('a').href,field);
        require(parseInt(box.querySelector('b').textContent)===row.pixels,'Count '+key);
        seen.add(row[field]);
      }
      require(document.documentElement.scrollWidth<=innerWidth,'Overflow '+key+' '+field);
      states++;
    }
  }
  for(const [button,i] of [['next',0],['prev',12],['blocked',0],['controls',11]]){
    $(button).click(); await settled(i);
  }
  require(document.querySelector('nav a').getAttribute('href')==='../README.md','Methods link');
  return {width:innerWidth,states,files:seen.size};
}"""


def verify(folder):
    data = json.loads((folder/'glint.json').read_bytes())
    assert len(data['details']) == 13 and sum(d['pulse'] for d in data['details'].values()) == 2
    assert set(data['photos']) == {p.name for p in folder.glob('*.png')}
    issues, checks = [], []
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        for width in (320, 1280):
            page = browser.new_page(viewport=dict(width=width, height=800), offline=True)
            page.on('pageerror', lambda e: issues.append(str(e)))
            page.on('requestfailed', lambda request: issues.append(request.url))
            page.goto((folder/'index.html').resolve().as_uri())
            assert json.loads(page.locator('#data').text_content()) == data
            result = page.evaluate(TEST, data)
            assert result == dict(width=width, states=65, files=len(data['photos']))
            checks.append(result)
            page.close()
    assert not issues, issues
    write(folder/'gallery.json', dict(offline=True, views=13, checks=checks, issues=issues))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    verify(parser.parse_args().folder)
