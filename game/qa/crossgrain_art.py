"""Crossgrain. Verify all archived Prismline actors, native RGBA and depth at 640 × 360."""
import argparse
import base64
import gzip
import json
from pathlib import Path
from urllib.request import urlopen

from playwright.sync_api import sync_playwright

from frontline_render_check import OPEN, write
from prismline_art import FRAME, LOAD, MODES, OPAL, thumbnail

ORIGINAL = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/prismline/art'
EXAMPLES = {f'ab-{pair}-{seat}-aim-{tick}-held'
            for pair, tick, seats in [('c6a7', 389, ('c6', 'a7')), ('c3a6', 235, ('c3', 'a6'))]
            for seat in seats}


# Use exactly the same rendering path, including the empty held-item
# reference, as the archived shots. Fingerprint the bytes before JPEG.
NORMAL = FRAME.replace('({q,gpu})=>{', 'async ({q,gpu,photo})=>{').replace(
    'const base=frame([]),image=frame(q.actors);',
    '''const base=frame([]);
    const empty=gpu?null:view.software.depth.slice();
    const image=frame(q.actors);''').replace(
    "return {pixels:canvas.toDataURL('image/png').split(',')[1],support,salient};",
    """const pixels=photo?canvas.toDataURL('image/png').split(',')[1]:null;
    const result={pixels,support,salient,image:await fingerprint(image),base:await fingerprint(base)};
    if(!gpu){
      result.scene=await fingerprint(view.software.image.data);
      result.depth=await fingerprint(view.software.depth);
      result.emptyDepth=await fingerprint(empty);
      result.samples=view.software.depth.length;
    }
    return result;""")


def archive():
    data = json.loads((ORIGINAL/'prismline.json').read_bytes())
    masks = json.loads(gzip.decompress((ORIGINAL/'support.json.gz').read_bytes()))['after']
    assert len(data['poses']) == 72 and len(data['afterRevisions']) == 24
    return data, masks


FINGERPRINT = """()=>{
  window.fingerprint=async values=>{
    const hash=await crypto.subtle.digest('SHA-256',values);
    return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
  };
}"""


def native(url, output):
    output.mkdir(exist_ok=True, parents=True)
    data, masks = archive()
    report = dict(revisions={}, frames={m: {} for m in MODES})
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        page.evaluate(FINGERPRINT)
        for world in data['afterRevisions']:
            report['revisions'][world] = page.evaluate(LOAD, world)
            for mode in MODES:
                for key, label in data['details'].items():
                    if label['world'] != world:
                        continue
                    photo = mode == 'Canvas' and (key in EXAMPLES or 'direction' in label)
                    args = dict(q=data['poses'][key], gpu=mode == 'WebGL', photo=photo)
                    row = page.evaluate(NORMAL, args)
                    pixels = row.pop('pixels')
                    if photo:
                        (output / f'canvas-{key}.png').write_bytes(base64.b64decode(pixels))
                    for field in ('support', 'salient'):
                        assert row[field] == masks[mode][key][field], (world, mode, key, field)
                    report['frames'][mode][key] = row
            print(world, 'RGBA', flush=True)
    (output / 'native.json.gz').write_bytes(gzip.compress(json.dumps(report).encode(), mtime=0))

# WebGL 1 does not expose its native multisampled depth plane to readPixels.
# Replay into an independent single-sample depth texture. The colour proof
# above always uses the regular game framebuffer, without this probe.
PROBE = """()=>{
  const gl=view.depot.gl,w=640,h=360, target=gl.FRAMEBUFFER, tex=gl.TEXTURE_2D;
  const vao=gl.getExtension('OES_vertex_array_object');
  if(!vao || !gl.getExtension('WEBGL_depth_texture') || !gl.getExtension('OES_texture_float') ||
     !gl.getExtension('WEBGL_color_buffer_float'))throw Error('Depth inspection extensions unavailable');
  const gpuSamples=gl.getParameter(gl.SAMPLES);
  const prev=gl.getParameter(gl.TEXTURE_BINDING_2D),buffer=gl.getParameter(gl.ARRAY_BUFFER_BINDING);
  function surface(format,type){
    const id=gl.createTexture();gl.bindTexture(tex,id);
    gl.texParameteri(tex,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
    gl.texParameteri(tex,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
    gl.texParameteri(tex,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
    gl.texParameteri(tex,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
    gl.texImage2D(tex,0,format,w,h,0,format,type,null);
    return id;
  }
  function framebuffer(colour,depth){
    const id=gl.createFramebuffer();gl.bindFramebuffer(target,id);
    gl.framebufferTexture2D(target,gl.COLOR_ATTACHMENT0,tex,colour,0);
    if(depth)gl.framebufferTexture2D(target,gl.DEPTH_ATTACHMENT,tex,depth,0);
    if(gl.checkFramebufferStatus(target)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Depth probe not complete');
    return id;
  }
  const depth=surface(gl.DEPTH_COMPONENT,gl.UNSIGNED_INT);
  const replay=framebuffer(surface(gl.RGBA,gl.UNSIGNED_BYTE),depth);
  const bits=gl.getParameter(gl.DEPTH_BITS),resolve=framebuffer(surface(gl.RGBA,gl.FLOAT));
  gl.bindFramebuffer(target,null);gl.bindTexture(tex,prev);
  const shader=gl.createProgram();
  for(const [kind,code] of [
    [gl.VERTEX_SHADER,'attribute vec2 v;void main(){gl_Position=vec4(v,0.,1.);}'],
    [gl.FRAGMENT_SHADER,'precision highp float; uniform highp sampler2D z; void main(){gl_FragColor=texture2D(z,gl_FragCoord.xy/vec2(640.,360.)).rrrr;}']
  ]){
    const item=gl.createShader(kind);gl.shaderSource(item,code);gl.compileShader(item);
    if(!gl.getShaderParameter(item,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(item));
    gl.attachShader(shader,item);
  }
  gl.bindAttribLocation(shader,0,'v');gl.linkProgram(shader);
  if(!gl.getProgramParameter(shader,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(shader));
  const quad=vao.createVertexArrayOES();vao.bindVertexArrayOES(quad);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  vao.bindVertexArrayOES(null);gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
  const rgba=new Float32Array(w*h*4),ray=new Float32Array(w*h);
  window.depthFrame=async q=>{
    const d=view.depot;
    function game(players){
      d.lastView=null;view.movement.reset();
      view.render(q.camera,players,q.camera.yaw,q.timeMs,q.active,[],[],[],null);
    }
    game([]);
    gl.bindFramebuffer(target,replay);
    game(q.actors);
    if(gl.getParameter(gl.FRAMEBUFFER_BINDING)!==replay)throw Error('Wrong depth target');
    const program=gl.getParameter(gl.CURRENT_PROGRAM);
    const previous=gl.getParameter(gl.TEXTURE_BINDING_2D);
    gl.bindFramebuffer(target,resolve);
    gl.useProgram(shader);vao.bindVertexArrayOES(quad);gl.disable(gl.DEPTH_TEST);
    gl.bindTexture(tex,depth);
    gl.drawArrays(gl.TRIANGLES,0,3);
    gl.readPixels(0,0,w,h,gl.RGBA,gl.FLOAT,rgba);
    gl.bindTexture(tex,previous);gl.enable(gl.DEPTH_TEST);vao.bindVertexArrayOES(null);
    gl.useProgram(program);gl.bindFramebuffer(target,null);
    if(gl.getError())throw Error('WebGL failed in depth replay');
    let occupied=0;
    for(let i=0;i<ray.length;i++){
      const v=ray[i]=rgba[4*i];
      if(!(v>0 && v<=1))throw Error('Invalid replay depth '+v);
      occupied+=v<1;
    }
    if(!occupied)throw Error('Empty replay');
    return {occupied,depth:await fingerprint(ray)};
  };
  return {gpuSamples,bits};
}"""


def webgl_depth(url, output):
    data, _ = archive()
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page(viewport=dict(width=640, height=360))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        page.evaluate(FINGERPRINT)
        rows = {}
        for world in data['afterRevisions']:
            page.evaluate(LOAD, world)
            if not rows:
                config = page.evaluate(PROBE)
            for key, label in data['details'].items():
                if label['world'] == world:
                    rows[key] = page.evaluate('q=>depthFrame(q)', data['poses'][key])
            print(world, 'depth', flush=True)
    write(output/'gpu-depth.json', dict(config=config, rows=rows))


def compare(before, after, output, urls):
    output.mkdir(exist_ok=True, parents=True)
    archive_data, masks = archive()
    a, b = [json.loads(gzip.decompress((f/'native.json.gz').read_bytes())) for f in (before, after)]
    old_z, new_z = [json.loads((f/'gpu-depth.json').read_bytes()) for f in (before, after)]
    keys = archive_data['poses'].keys()
    assert a['revisions'] == archive_data['afterRevisions']
    assert a['revisions'].keys() == b['revisions'].keys()
    assert old_z['config'] == new_z['config'] and old_z['rows'].keys() == new_z['rows'].keys() == keys
    assert len(keys) == 72 and EXAMPLES <= keys
    report = dict(before=a['revisions'][OPAL], after=b['revisions'][OPAL],
                  beforeRevisions=a['revisions'], afterRevisions=b['revisions'],
                  renders={}, details=archive_data['details'], aliases=archive_data['aliases'],
                  gpuCheck=old_z['config'], photos=[])
    for world in a['revisions']:
        layouts = []
        for url, side in zip(urls, (a, b), strict=True):
            with urlopen(url.rstrip('/')+'/api/arena?world='+world, timeout=10) as response:
                layout = json.load(response)
            assert layout.pop('mapRevision') == side['revisions'][world]
            layouts.append(layout)
        assert layouts[0] == layouts[1], world
    for mode in MODES:
        assert a['frames'][mode].keys() == b['frames'][mode].keys() == keys
        shots = report['renders'][mode] = {}
        for key in keys:
            old, new = [side['frames'][mode][key] for side in (a, b)]
            assert old == new, (mode, key, [k for k in old if old[k] != new.get(k)])
            assert old['support'] == masks[mode][key]['support']
            assert old['salient'] == masks[mode][key]['salient']
            shot = shots[key] = dict(image=old['image'], base=old['base'],
                                    support=len(old['support']), strong=len(old['salient']))
            if mode == 'Canvas':
                shot.update({field: old[field] for field in ('scene', 'depth', 'emptyDepth', 'samples')})
            else:
                assert old_z['rows'][key] == new_z['rows'][key], ('GPU depth replay', key)
                shot.update(old_z['rows'][key])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome', args=['--mute-audio']) as browser:
        page = browser.new_page()
        for key, label in report['details'].items():
            if key not in EXAMPLES and 'direction' not in label:
                continue
            name = f'canvas-{key}'
            title = 'Canvas · ' + key.upper().replace('-', ' ')
            photo, delta = thumbnail(page, before/(name+'.png'), after/(name+'.png'),
                                     output, name+'.jpg', title)
            assert delta['changed'] == 0, key
            report['renders']['Canvas'][key]['photo'] = photo
            report['photos'].append(photo)
    assert len(set(report['photos'])) == 52
    report['method'] = (
        'Replayed all Prismline 640 × 360 poses. Exact SHA-256 matches on both builds, with one digest '
        'stored per matching pair. Image and base hash the displayed RGBA with and without the rival. '
        'Support and strong count identical actor pixel sets checked against the archived masks, '
        'including shadows and equipment. Strong requires at least 32 levels on one RGB channel. '
        'Canvas scene hashes the occupied internal RGBA buffer. Depth and emptyDepth hash the complete '
        'Canvas depth arrays including additional focus samples. WebGL depth is an independent '
        'single-sample depth-texture replay of each occupied view read back as float32. Native '
        'multisample depth is unavailable in WebGL 1. Photos show the matching Canvas pairs.')
    write(output/'crossgrain.json', report)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('work', type=Path)
    args = parser.parse_args()
    for label, url in [('before', args.before), ('after', args.after)]:
        native(url, args.work/label)
        webgl_depth(url, args.work/label)
    compare(args.work/'before', args.work/'after', args.work/'sealed', (args.before, args.after))
