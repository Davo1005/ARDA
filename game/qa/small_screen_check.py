"""Check opt-in edge sampling on actual WebGL views, cached frames and the settings panel."""
import argparse
import base64
import hashlib
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write


FRAME = """async ({key, grouped, previous, carbonleaf}) => {
  const {frontlineStops}=await import('/frontline-tour.js');
  const a=await(await fetch('/api/arena?world='+key)).json();
  await view.setArena(a);
  const r=view.depot, gl=r.gl, samples=[], pose=frontlineStops(key,view.scene)[0];
  const canvas=document.createElement('canvas');
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const pixels=()=>ctx.getImageData(0,0,canvas.width,canvas.height).data;
  const digest=async data=>Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',data)))
    .map(v=>v.toString(16).padStart(2,'0')).join('');
  const render=()=>{
    const {width:w,height:h}=canvas;
    ctx.clearRect(0,0,w,h);
    if(!r.draw(ctx,{...pose,id:'visitor'},[],pose.yaw,4500,Math.min(.77*w,1.25*h),(pose.y??0)+1.33))
      throw Error('Missing world layer');
    if(ctx.imageSmoothingEnabled || ctx.imageSmoothingQuality!=='low')throw Error('Canvas state leaked');
    if(gl.getError()!==gl.NO_ERROR)throw Error('WebGL failure');
  };
  if(key==='depot')for(let i=0;i<100 && !r.atlas;i++)await new Promise(resolve=>setTimeout(resolve,25));
  await new Promise(resolve=>setTimeout(resolve,150));
  const frames=[];
  for(const [width,height] of grouped){
    canvas.width=width;canvas.height=height;
    ctx.imageSmoothingEnabled=false;
    ctx.imageSmoothingQuality='low';
    const row={width,height};
    const ink=key==='melbourne';
    for(const setting of previous && !carbonleaf?['default']:['default','on','off']){
      if(setting!=='default')r.smoothSmallScreens=setting==='on' && !(ink && width<height);
      const scaled=r.smoothSmallScreens && width<=480 && height<=1024;
      const columns=scaled && ink && !previous ? Math.round(width*23/10) : width;
      render();
      const frame=pixels(),hash=await digest(frame);
      if(!frame.some(byte=>byte>0))throw Error('Empty canvas');
      if(gl.drawingBufferWidth!==columns || gl.drawingBufferHeight!==height*(scaled?2:1))
        throw Error('Wrong backing store '+key+' '+width+' '+setting);
      row[setting]={hash,columns:gl.drawingBufferWidth,rows:gl.drawingBufferHeight};
      if(width===360 && height===204 && setting!=='off'){
        frames.push(canvas.toDataURL());
        render();
        if(!r.stillReady)throw Error('Still frame unavailable');
        render();
        if(hash!==await digest(pixels()))throw Error('Stale or cropped still frame '+key);
        row[setting].still=true;
      }
    }
    if(!previous || carbonleaf){
      if(row.off.hash!==row.default.hash)throw Error('Disabled view changed '+key);
      if(row.on.rows===height && row.on.hash!==row.default.hash)throw Error('Larger view changed');
      if(row.on.rows!==height && row.on.hash===row.default.hash)throw Error('Sampling did not change');
    }
    samples.push(row);
  }
  return {revision:a.mapRevision,samples,frames};
}"""

PAIR = """async ([before,after])=>{
  const canvas=document.createElement('canvas');canvas.width=722;canvas.height=204;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='#10212d';ctx.fillRect(0,0,722,204);
  for(const [i,url] of [before,after].entries()){
    const img=new Image();img.src=url;await img.decode();
    ctx.drawImage(img,i*362,0);
  }
  return canvas.toDataURL().split(',')[1];
}"""


def compare(browser, before, after, out, carbonleaf):
    pages = [browser.new_page() for _ in range(2)]
    for page, url in zip(pages, (before, after)):
        page.goto(url + '/health')
        page.evaluate(OPEN)
    worlds = pages[1].evaluate("async()=>Object.keys((await import('/assets/sector-profiles.js')).sectors)")
    assert len(worlds) == 24
    result = []
    for key in worlds:
        sizes = [[360, 204], [800, 450]]
        if key in ('saffron-tideworks', 'cinder-library'):
            sizes += [[320, 181], [334, 587], [390, 219], [480, 270], [481, 270], [480, 1025]]
        if key == 'melbourne':
            sizes += [[334, 585], [464, 398], [480, 270], [481, 270], [360, 204]]
        original, current = [p.evaluate(FRAME, dict(key=key, grouped=sizes, previous=i == 0,
                                                    carbonleaf=carbonleaf))
                             for i, p in enumerate(pages)]
        for a, b in zip(original['samples'], current['samples'], strict=True):
            if not carbonleaf or key != 'melbourne':
                assert a['default'] == b['default'], (key, b['width'])
                if carbonleaf:
                    assert a['on'] == b['on'], (key, b['width'], 'on')
            elif b['width'] == 360:
                assert a['on']['columns'] == 360 and b['on']['columns'] == 828
        if key == 'melbourne':
            assert current['samples'][0] == current['samples'][-1]
        pair = pages[1].evaluate(PAIR, [original['frames'][0], current['frames'][1]])
        name = 'layers-' + key + '.png'
        content = base64.b64decode(pair)
        (out / name).write_bytes(content)
        result.append(dict(key=key, before=original['revision'], after=current['revision'],
                           frames=current['samples'], picture=name, sha256=hashlib.sha256(content).hexdigest()))
        print(key, len(sizes), 'sizes passed', flush=True)
    for p in pages:
        p.close()
    return result


OBSERVE = """async () => {
  const {ArenaView}=await import('/arena.js');
  const draw=ArenaView.prototype.render;
  window.observedViews={};
  ArenaView.prototype.render=function(...args){
    const result=draw.apply(this,args);
    if(this.depot?.gl && this.canvas.clientWidth){
      const {width,height,id}=this.canvas;
      observedViews[id]={width,height,rows:this.depot.gl.drawingBufferHeight,
        world:this.world,columns:this.depot.gl.drawingBufferWidth,enabled:this.smoothSmallScreens,detail:this.environmentDetail};
    }
    return result;
  };
}"""


def settings(browser, origin, out):
    page = browser.new_page(viewport={'width': 360, 'height': 740}, is_mobile=True,
                            has_touch=True, device_scale_factor=2)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    find = page.locator
    panel = find("button[data-pane=settings]")
    toggle = find('#small-screen-smoothing')
    steps = find('#sector-steps')
    bed = find('#sector-bed')
    detail = find('#sector-detail')

    def open_lobby(key='saffron-tideworks'):
        page.goto(origin + '/?world=' + key, wait_until='domcontentloaded')
        if find('#arda-intro-skip').is_visible():
            find('#arda-intro-skip').click()
        page.evaluate(OBSERVE)
        panel.click()
        assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')

    def explore(enabled):
        page.evaluate('window.observedViews={}')
        find('button[data-pane=play]').click()
        find('#inspect-lobby').click()
        page.wait_for_function("window.observedViews['inspect-view']?.rows>0")
        record = page.evaluate("observedViews['inspect-view']")
        assert record['width'] <= 480 and record['detail'] == .5
        assert record['enabled'] == enabled
        assert record['rows'] == record['height'] * (2 if enabled else 1)
        find('#inspect-close').click()
        panel.click()
        return record

    open_lobby()
    assert not any(field.is_checked() for field in [toggle, bed, steps])
    detail.select_option('0.5')
    steps.check()
    toggle.check()
    assert steps.is_checked() and not bed.is_checked()
    find('#panorama-settings').screenshot(path=out/'settings.png')
    first = explore(True)
    open_lobby()
    assert toggle.is_checked() and steps.is_checked() and not bed.is_checked()
    persisted = explore(True)
    # At one crouched Ink Junction angle smoothing loses the last portrait pixel.
    open_lobby('melbourne')
    assert toggle.is_checked()
    find('button[data-pane=play]').click()
    find('#inspect-lobby').click()
    ink = []
    for w, h in [(360, 740), (480, 360), (360, 740)]:
        page.set_viewport_size({'width': w, 'height': h})
        page.wait_for_function('''portrait => {
            const v=window.observedViews['inspect-view'];
            return v?.world==='melbourne' && v.rows>0 && (v.width<v.height)===portrait;
        }''', arg=w < h, timeout=6500)
        sample = page.evaluate("observedViews['inspect-view']")
        assert sample['width'] <= 480 and sample['height'] <= 1024
        assert sample['enabled'] == (w >= h)
        assert sample['rows'] == sample['height'] * (1 if w < h else 2)
        expected = sample['width'] if w < h else (23 * sample['width'] + 5) // 10
        assert sample['columns'] == expected
        ink.append(sample)
    find('#inspect-close').click()
    panel.click()
    assert toggle.is_checked()
    open_lobby()
    toggle.uncheck()
    assert steps.is_checked() and not bed.is_checked()
    restored = explore(False)
    open_lobby()
    assert not toggle.is_checked() and steps.is_checked() and not bed.is_checked()
    assert not errors, errors
    page.close()
    return dict(viewport=[360, 740], deviceScaleFactor=2, initialOff=True, enabled=first,
                persisted=persisted, disabled=restored, inkRotation=ink,
                separateAudioAndDetail=True, errors=errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('output', type=Path)
    parser.add_argument('--carbonleaf', action='store_true',
                        help='Use Loomlight as baseline and check smoothed output in 23 unchanged worlds')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        control = settings(browser, args.after.rstrip('/'), args.output)
        rows = compare(browser, args.before.rstrip('/'), args.after.rstrip('/'), args.output, args.carbonleaf)
        write(args.output / 'smoothing.json', dict(browser=browser.version, settings=control,
              method='Raw RGBA hashes in the first outpost view. Check live, cached, restored and large views. '
                     'Each PNG pairs baseline default on the left with opt-in sampling on the right at 360 × 204.',
              worlds=rows))
