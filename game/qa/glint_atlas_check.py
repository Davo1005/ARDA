"""Glint. Compare each sector photo pair, then verify live Explore travel and return."""
import argparse
import io
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import expect, sync_playwright

from frontline_render_check import write

VIEWS = ('front', 'crew', 'machine')
# Observe the real inspection camera without overriding pose, timers or controls.
OBSERVE = """async ()=>{
    const {ArenaView}=await import('/arena.js'), render=ArenaView.prototype.render;
    ArenaView.prototype.render=function(player,...args){
      const result=render.call(this,player,...args);
      if(this.canvas.id==='inspect-view')window.shot={
        world:this.world,x:player.x,y:player.y,z:player.z,yaw:player.yaw,
        magnified:!!this.exploreMagnified
      };
      return result;
    };
}"""


def enter(page, url, touch):
    page.goto(url, wait_until='domcontentloaded')
    def activate(key):
        node = page.locator('#'+key)
        if touch:
            node.tap()
        else:
            node.click()

    activate('arda-intro-skip')
    page.locator('#world').select_option('yerevan')
    page.evaluate(OBSERVE)
    activate('inspect-lobby')
    page.wait_for_function("()=>window.shot?.world==='yerevan' && !document.querySelector('#inspect-postcard').disabled")
    return activate


def near(page, sector, target):
    page.wait_for_function("""({sector,target:t})=>shot.world===sector &&
      Math.hypot(shot.x-t.x,shot.y-t.y,shot.z-t.z)<.005 && Math.cos(shot.yaw-t.yaw)>.999999""",
                           arg=dict(sector=sector, target=target))
    pose = page.evaluate('shot')
    assert pose['magnified'] == target.get('magnified', False), pose
    expect(page.locator('#inspect-view')).to_be_focused()
    return pose

# Await both visible images after each selection, including decodes that finish
# out of order. Compare actual served bytes with the photo capture ledger.
PAIR = """async ({world,angle,pose})=>{
  const el=id=>document.getElementById(id), box=el('sector-atlas');
  const ok=(v,n)=>{if(!v)throw Error([world,angle,n].join(' '))};
  const info=['then','now'].map((age,i)=>({
    image:el(i?'atlas-new':'atlas-old'),...pose.photos[age]
  }));
  function ready(){
    return info.every(({file,image})=>image.currentSrc.includes('/assets/sector-atlas/'+file)
      && image.complete && image.naturalWidth>0) && !el('atlas-photo').classList.contains('atlas-loading')
      && el('atlas-status').hidden;
  }
  const deadline=performance.now()+8000;
  while(!ready() && performance.now()<deadline)await new Promise(r=>setTimeout(r,20));
  ok(ready(),info.map(o=>o.image.currentSrc).join(','));
  ok(el('atlas-world').value===world,'selector');
  ok(el('atlas-'+angle).getAttribute('aria-pressed')==='true' &&
    box.querySelectorAll('.atlas-route [aria-pressed="true"]').length===1,'angle');
  ok(el('atlas-note').firstChild.textContent===pose.name &&
     pose.arrivalClue.endsWith(el('atlas-note').lastChild.textContent),'description');
  ok(!el('atlas-visit').hidden && !el('atlas-visit').disabled,'unavailable jump');
  ok(box.open && box.matches(':modal'),'modal focus');
  const bounds=box.getBoundingClientRect();
  ok(bounds.left>=-1 && bounds.right<=innerWidth+1 && bounds.top>=-1 && bounds.bottom<=innerHeight+1,
     'dialog outside screen');
  ok(document.documentElement.scrollWidth<=innerWidth+1 && box.scrollWidth<=box.clientWidth+1,'overflow');
  const size=[];
  for(const {image,sha256} of info){
    await image.decode();
    const rect=image.getBoundingClientRect(),css=getComputedStyle(image);
    ok(image.naturalWidth===960 && image.naturalHeight===540,'wrong native size');
    ok(rect.width>190 && rect.height>100 && css.visibility==='visible' && css.display!=='none','missing image');
    size.push([rect.x,rect.y,rect.width,rect.height]);
    const bytes=await (await fetch(image.currentSrc,{cache:'force-cache'})).arrayBuffer();
    const hash=await crypto.subtle.digest('SHA-256',bytes);
    const hex=Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
    ok(hex===sha256,image.currentSrc);
  }
  ok(size[0].every((v,i)=>Math.abs(v-size[1][i])<=1),'unaligned images');
  return size[0].map(Math.round);
}"""


def compare_strip(images):
    # Ignore the centre divider and the labels. Each side of Split should
    # reproduce the corresponding age at its own rendered resolution.
    def distance(left, right, x):
        w, h = left.size
        rect = (int(w*x), int(.22*h), int(w*(x+.33)), int(.8*h))
        delta = ImageChops.difference(left.crop(rect), right.crop(rect))
        return round(sum(ImageStat.Stat(delta).mean)/3, 3)
    out = {}
    for x, match, other in [(.09, 'then', 'now'), (.58, 'now', 'then')]:
        fixed = distance(images['split'], images[match], x)
        changed = distance(images['split'], images[other], x)
        assert changed > 1 and fixed < changed*.2, (match, fixed, changed)
        out[match] = dict(matching=fixed, opposite=changed)
    return out


def inspect(browser, url, sectors, output, width, height):
    touch = width == 320
    errors = []
    pictures = []
    page = browser.new_page(viewport=dict(width=width, height=height), has_touch=touch,
                            is_mobile=touch, reduced_motion='reduce')
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('response', lambda r: errors.append(str(r.status)+' '+r.url)
            if r.status >= 400 and '/assets/sector-atlas/' in r.url else None)
    activate = enter(page, url, touch)
    origin = page.evaluate('shot')
    modal = page.locator('#sector-atlas')
    chooser = page.locator('#atlas-world')
    slider = page.locator('#atlas-range')
    atlas_button = page.locator('#journal-atlas-open')
    report = dict(width=width, height=height, touch=touch, origin=origin, photos=pictures,
                  checked={}, travel={}, issues=errors)

    def save(name):
        filename = f'{width}-{name}.jpg'
        if touch:
            # Allow Chrome's temporary blue tap highlight to fade.
            page.wait_for_timeout(350)
        page.screenshot(path=output/filename, type='jpeg', quality=94)
        pictures.append(filename)

    def open_atlas():
        activate('journal-toggle')
        expect(atlas_button).to_be_visible()
        if touch:
            atlas_button.tap()
        else:
            atlas_button.focus()
            page.keyboard.press('Enter')
        expect(modal).to_be_visible()
        expect(chooser).to_have_value('yerevan')

    def pair(world, angle):
        pose = sectors[world]['poses'][VIEWS.index(angle)]
        return page.evaluate(PAIR, dict(world=world, angle=angle, pose=pose))

    def switch(world, angle):
        chooser.select_option(world)
        activate('atlas-'+angle)
        return pair(world, angle)

    def travel(world, angle, name):
        switch(world, angle)
        target = sectors[world]['poses'][VIEWS.index(angle)]
        activate('atlas-visit')
        expect(modal).to_be_hidden()
        report['travel'][name] = near(page, world, target)
        expect(page.locator('#inspect-arrival-text')).to_have_text(target['arrivalClue'])
        save(name)

    open_atlas()
    assert modal.evaluate('node=>node.contains(document.activeElement)')
    expect(slider).to_have_value('50')
    pair('yerevan', 'front')
    save('rosevault')
    images = {}
    for age, value in [('then', 100), ('now', 0), ('split', 50)]:
        activate('atlas-'+age)
        expect(slider).to_have_value(str(value))
        expect(slider).to_have_attribute('aria-valuetext', f'{value}% then, {100-value}% now')
        expect(page.locator('#atlas-'+age)).to_have_attribute('aria-pressed', 'true')
        if age != 'split':
            save('rosevault-'+age)
        data = page.locator('#atlas-photo').screenshot()
        images[age] = Image.open(io.BytesIO(data)).convert('RGB')
    report['split'] = compare_strip(images)
    slider.focus()
    for key, value in [('Home', 0), ('End', 100), ('Home', 0)]:
        page.keyboard.press(key)
        expect(slider).to_have_value(str(value))
    page.keyboard.press('ArrowRight')
    assert 0 < int(slider.input_value()) < 50
    page.keyboard.press('Tab')
    expect(page.locator('#atlas-then')).to_be_focused()
    activate('atlas-split')
    page.keyboard.press('Escape')
    expect(modal).to_be_hidden()
    expect(atlas_button).to_be_focused()
    activate('journal-atlas-open')
    expect(modal).to_be_visible()
    options = chooser.locator('option').evaluate_all('items=>items.map(item=>item.value)')
    assert len(options) == len(sectors) == 24 and set(options) == set(sectors)
    chooser.select_option(options[0])
    for action, key in [('prev', options[-1]), ('next', options[0])]:
        activate('atlas-'+action)
        expect(chooser).to_have_value(key)
        pair(key, 'front')
    for world in options:
        chooser.select_option(world)
        for angle in VIEWS:
            # Drive all 72 controls via their real click handlers after
            # testing keyboard, pointer and touch on representative entries.
            page.locator('#atlas-'+angle).evaluate('button=>button.click()')
            report['checked'][f'{world}/{angle}'] = pair(world, angle)
            if (world, angle) in [('opal-viaduct', 'front'), ('montreal', 'front'), ('rain-gardens', 'machine')]:
                save(world+'-'+angle)
        print(width, world, flush=True)
    activate('atlas-close')
    expect(modal).to_be_hidden()
    expect(atlas_button).to_be_focused()
    activate('journal-atlas-open')
    travel('yerevan', 'crew', 'station-clock')
    activate('inspect-scenic-return')
    report['travel']['sameReturn'] = near(page, 'yerevan', origin)
    expect(page.locator('#inspect-scenic-return')).to_be_hidden()
    open_atlas()
    travel('yerevan', 'front', 'assembly-arm')
    activate('inspect-scenic-return')
    report['travel']['frontReturn'] = near(page, 'yerevan', origin)
    open_atlas()
    travel('opal-viaduct', 'machine', 'opal-arrival')
    activate('journal-city-return')
    report['travel']['crossReturn'] = near(page, 'yerevan', origin)
    expect(page.locator('#journal-city-return')).to_be_hidden()
    expect(page.locator('#world')).to_have_value('yerevan')
    assert not errors, errors
    page.close()
    return report


def main(url, manifest, output):
    output.mkdir(exist_ok=True, parents=True)
    sectors = json.loads(manifest.read_bytes())['sectors']
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        runs = [inspect(browser, url, sectors, output, w, h) for w, h in [(1120, 800), (320, 568)]]
    write(output/'glint-atlas.json', dict(sectors=len(sectors), runs=runs))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    parser.add_argument('manifest', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    main(args.url, args.manifest, args.output)
