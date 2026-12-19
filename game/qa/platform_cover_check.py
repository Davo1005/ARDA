"""Compare Rosevault's seven platform barriers on two published game builds."""
import argparse
import base64
import math
from pathlib import Path

from playwright.sync_api import sync_playwright

from frontline_cover_check import COVER
from frontline_render_check import OPEN, PAIR, write


# Opposite ground-level stops, surveyed against the platform, ramps and other barriers.
STOPS = [
    ((-7.2, 0), (-6.1, 8)), ((.0125, 6.2), (1.2125, 14.2)),
    ((-5.1, 5.5), (-5.1, 13.5)), ((-1.4, -7.7), (-1.4, .3)),
    ((-6.8, 2), (1.2, 2)), ((1.6, -15.5), (1.6, -7.5)),
    ((-1, 11), (-1, 18)),
]

LOAD = """async () => {
    const {frontlineStops,returnCrossing}=await import('/frontline-tour.js');
    const layout=await(await fetch('/api/arena?world=yerevan')).json();
    await view.setArena(layout);
    if (!view.depot?.gl || layout.world!=='yerevan') throw Error('Missing Rosevault WebGL scene');
    const screens=view.scene.instances.filter(i=>/^frontline-screen(?:-|$)/.test(i.mesh));
    const models=await Promise.all(screens.map(async panel=>{
        const model=view.scene.meshes.find(m=>m.id===panel.mesh);
        const bytes=new TextEncoder().encode(JSON.stringify([model.vertices,model.faces]));
        const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
        return {id:model.id, triangles:model.faces.reduce((n,f)=>n+f.indices.length-2,0),
            sha256:Array.from(digest,v=>v.toString(16).padStart(2,'0')).join('')};
    }));
    return {revision:layout.mapRevision,models,blocks:layout.blocks,ground:layout.walkSurfaces,
        cover:view.scene.frontline.cover.slice(2),ids:screens.map(i=>i.mesh),
        approaches:[frontlineStops('yerevan',view.scene)[1],returnCrossing('yerevan',view.scene)]};
}"""

PHOTO = """async pose => {
    const p={id:'platform-observer',...pose},v=view;
    if((v.floorAt.heightAt.supportAt?.(p.x,p.z)??0)!==0 || v.layout.blocks.some(b=>
        Math.abs(b.x-p.x)<b.w/2+.45 && Math.abs(b.z-p.z)<b.d/2+.45))throw Error('Occupied camera '+JSON.stringify(p));
    const {SoloCamera}=await import('/solo-camera.js');
    const walk=new SoloCamera(v.layout,p);walk.setKey('KeyW',true);
    const next=walk.step(1/60);
    if(Math.hypot(next.x-p.x,next.z-p.z)<.099 || Math.abs(next.y)>.001)
        throw Error('Not a walkable ground approach '+JSON.stringify(p));
    v.environmentDetail=1;
    v.render(p,[],p.yaw,4500,false);
    await new Promise(r=>requestAnimationFrame(r));
    v.render(p,[],p.yaw,4500,false);
    return v.canvas.toDataURL('image/jpeg',.94);
}"""

# Render only the selected mesh with its original instance transform and read its
# alpha. Ray/centre-plane intersections define the broad opaque face independently
# of the triangles under test. Each raster pixel gets a binary classification.
FACE_MASK = """({index,poses})=>{
    const r=view.depot,scene=view.scene,block=scene.frontline.cover[index+2];
    const panel=scene.instances.filter(i=>/^frontline-screen(?:-|$)/.test(i.mesh))[index];

    const canvas=document.createElement('canvas');canvas.width=480;canvas.height=270;
    const ctx=canvas.getContext('2d',{willReadFrequently:true}),out=[],focal=337.5;
    const render=(p)=>{
        r.lastView=null;r.environmentDetail=1;ctx.clearRect(0,0,480,270);
        if(!r.draw(ctx,p,[],p.yaw,4500,focal,1.33))throw Error('Missing context pass');
        return ctx.getImageData(0,0,480,270).data;
    };
    r.setScene(scene,'yerevan');
    const intact=poses.map(render);
    r.setScene({...scene,instances:scene.instances.filter(i=>i!==panel)},'yerevan');
    const without=poses.map(render);
    const contextPixels=poses.map((p,k)=>{
        let n=0;
        for(let j=0;j<intact[k].length;j+=4)
          if(Math.max(...[0,1,2,3].map(c=>Math.abs(intact[k][j+c]-without[k][j+c])))>=8)n++;
        return n;
    });
    r.setScene({...scene,instances:[panel]},'yerevan');
    for(const p of poses)for(const tier of [1,.5,0]){
        r.environmentDetail=tier;r.lastView=null;
        ctx.clearRect(0,0,480,270);
        if(!r.draw(ctx,p,[],p.yaw,4500,focal,1.33))throw Error('Missing screen pass');
        const alpha=ctx.getImageData(0,0,480,270).data;
        const wide=block.w>=block.d, sin=Math.sin(p.yaw),cos=Math.cos(p.yaw);
        let facePixels=0,holes=0,outline=0;
        for(let col=0;col<480;col++){
            const tangent=(col+.5-240)/focal;
            const dx=sin+cos*tangent,dz=cos-sin*tangent;
            const depth=wide?(block.z-p.z)/dz:(block.x-p.x)/dx;
            const along=wide?p.x+dx*depth-block.x:p.z+dz*depth-block.z;
            for(let row=0;row<270;row++){
                const a=alpha[4*(row*480+col)+3];if(a)outline++;
                const y=1.33-(row+.5-135)*depth/focal;
                if(depth<=0 || Math.abs(along)>.465*Math.max(block.w,block.d)||
                   y<.04*block.h || y>.95*block.h)continue;
                facePixels++;if(a<255)holes++;
            }
        }
        // Flood from the four image borders. A fully transparent pixel trapped
        // inside the rendered outline is a real opening, even outside the central face.
        const seen=new Uint8Array(480*270),queue=new Int32Array(480*270);
        let head=0,tail=0;
        function visit(i){
            if(!seen[i] && !alpha[i*4+3]){seen[i]=1;queue[tail++]=i;}
        }
        for(let x=0;x<480;x++){visit(x);visit(269*480+x);}
        for(let y=0;y<270;y++){visit(y*480);visit(y*480+479);}
        while(head<tail){
            const i=queue[head++],col=i%480;
            if(col>0)visit(i-1);if(col<479)visit(i+1);
            if(i>=480)visit(i-480);if(i<269*480)visit(i+480);
        }
        const visible=new Uint8Array(480*270/8);
        for(let i=0;i<480*270;i++)if(alpha[4*i+3])visible[i>>3]|=1<<(i%8);
        const outlineMask=btoa(String.fromCharCode(...visible));
        out.push({side:p.side,tier,facePixels,holes,outline,outlineMask,enclosed:480*270-outline-tail,
            contextPixels:contextPixels[poses.indexOf(p)]});
    }
    if(r.gl.getError())throw Error('WebGL screen failure');
    return out;
}"""

# Clearing only color leaves the full station's depth in front of the real actor.
# Clearing depth as well yields the unobstructed silhouette at the very same pose.
ACTOR_MASK = """({camera,target})=>{
    const r=view.depot,gl=r.gl,rig=r.mechanics,draw=rig.draw;
    const canvas=document.createElement('canvas');canvas.width=360;canvas.height=204;
    const ctx=canvas.getContext('2d',{willReadFrequently:true});
    const yaw=Math.atan2(target.x-camera.x,target.z-camera.z);
    const peer={id:'porter',team:'cyan',modelId:'wayfinder',activeSlot:19,grounded:true,
        walkPhase:0,walkAmount:0,yaw:yaw+Math.PI,...target,y:view.floorAt.heightAt.supportAt?.(target.x,target.z)??0};
    if(view.layout.blocks.some(b=>Math.abs(peer.x-b.x)<b.w/2+.45 &&
        Math.abs(peer.z-b.z)<b.d/2+.45))throw Error('Actor intersects solid '+JSON.stringify(target));
    let clearDepth=false,calls=0;const out=[];
    try{
      rig.draw=function(...args){
        calls++;gl.clear(gl.COLOR_BUFFER_BIT|(clearDepth?gl.DEPTH_BUFFER_BIT:0));
        return draw.apply(this,args);
      };
      for(const tier of [1,.5,0]){
        const masks=[];
        for(clearDepth of [false,true]){
          calls=0;r.environmentDetail=tier;r.lastView=null;ctx.clearRect(0,0,360,204);
          if(!r.draw(ctx,camera,[peer],yaw,4500,255,1.33,[],view.floorAt.heightAt)||!calls)
            throw Error('Actor missing from WebGL pass');
          const px=ctx.getImageData(0,0,360,204).data,bits=new Uint8Array(360*204/8);
          for(let i=0;i<360*204;i++)if(px[i*4+3])bits[i>>3]|=1<<(i%8);
          masks.push(btoa(String.fromCharCode(...bits)));
        }
        out.push(masks);
      }
    }finally{rig.draw=draw;}
    if(gl.getError())throw Error('WebGL actor failure');return out;
}"""


def camera(x, z, b, side):
    return dict(x=x, y=0, z=z, yaw=math.atan2(b['x']-x, b['z']-z), side=side)


def actor_target(b, eye, fraction, crouching=False, *, clearance=.59):
    # Project the chosen point on the camera-side face to a safe stance behind
    # its far face. Both editions receive the same world pose and facing.
    wide = b['w'] >= b['d']
    u, v = ('x', 'z') if wide else ('z', 'x')
    width, depth = (b['w'], b['d']) if wide else (b['d'], b['w'])
    side = math.copysign(1, b[v]-eye[v])
    near = b[v]-side*depth/2
    far = b[v]+side*(depth/2+clearance)
    scale = (far-eye[v])/(near-eye[v])
    return {u: round(eye[u]+(b[u]+fraction*width-eye[u])*scale, 7),
            v: round(far, 7), 'crouching': crouching}


def mask_row(before, after):
    old, reference, new, new_reference = [
        int.from_bytes(base64.b64decode(x), 'little') for x in [*before, *after]]
    assert reference == new_reference and reference, 'Unmasked actor silhouette changed or was empty'
    return dict(before=old.bit_count(),after=new.bit_count(),possible=reference.bit_count(),
                gained=(new & ~old).bit_count(),lost=(old & ~new).bit_count())


def compare_actor(pages, camera_pose, target):
    yaw = math.atan2(target['x'] - camera_pose['x'], target['z'] - camera_pose['z'])
    pose = dict(x=camera_pose['x'], y=0, z=camera_pose['z'], yaw=yaw)
    results = [page.evaluate(ACTOR_MASK, dict(camera=pose, target=target)) for page in pages]
    tiers = [dict(tier=tier, **mask_row(before, after))
             for tier, before, after in zip(('High', 'Balanced', 'Low'), *results, strict=True)]
    return dict(camera=pose, target=target, tiers=tiers)


def photo_pair(pages, output, name, pose, caption):
    before, after = [page.evaluate(PHOTO, pose) for page in pages]
    jpeg = pages[1].evaluate(PAIR, [before, after, caption])
    (output / name).write_bytes(base64.b64decode(jpeg))
    return before != after


def check(before_url, after_url, output, sign_update=False):
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome') as browser:
        pages = [browser.new_page() for _ in range(2)]
        info = []
        for page, url in zip(pages, (before_url, after_url)):
            page.goto(url.rstrip('/') + '/health')
            page.evaluate(OPEN)
            info.append(page.evaluate(LOAD))
            assert page.evaluate(COVER) == 7
        original, final = info
        for key in ('cover', 'blocks', 'ground', 'approaches'):
            assert original[key] == final[key], f'Server or approach changed: {key}'
        assert final['ids'] == [f'frontline-screen-{i}' for i in range(7)], final['ids']
        assert len({m['sha256'] for m in final['models']}) == 7, 'Duplicate screen geometry and finishes'

        photos, poses, issues = [], [], []
        for i, (block, stops) in enumerate(zip(final['cover'], STOPS, strict=True)):
            sides = [camera(x, z, block, side) for (x, z), side in zip(stops, ('near', 'far'))]
            poses.append(sides)
            for pose in sides:
                side = pose['side']
                name = f'barrier-{i}-{side}.jpg'
                changed = photo_pair(pages, output, name, pose, f'Rosevault barrier {i + 1}')
                # The overhead board is visible behind the forward departure
                # panel. A sign-only update should leave most close views intact.
                if not changed and (not sign_update or (i == 1 and side == 'near')):
                    issues.append(f'Unchanged photograph {i} {side}')
                photos.append(dict(screen=i, pose=pose, image=name, changed=changed))
        if sign_update and all(p['changed'] for p in photos):
            issues.append('Missing unchanged control photograph')

        approach_photos = []
        for side, pose in zip(('first', 'return'), final['approaches'], strict=True):
            name = f'crossing-{side}.jpg'
            photo_pair(pages, output, name, pose, f'Rosevault {side} approach')
            approach_photos.append(dict(side=side, pose=pose, image=name))

        actors = []
        # Keep the signed deck entry, turning only the camera to frame each target.
        # The deck control also preserves the published heading.
        trials = [('first', 3, final['approaches'][0], 1), ('return', 4, final['approaches'][1], -1)]
        for side, index, pose, sign in trials:
            samples = [('covered', 0, False), ('crouched', 0, True),
                       ('edge', .5 * sign, False), ('crouch edge', .5 * sign, True),
                       ('clear', .85 * sign, False), ('deck', None, False)]
            for label, fraction, crouch in samples:
                target = (dict(x=-5.5, z=-3.5, crouching=False) if fraction is None else
                          actor_target(final['cover'][index], pose, fraction, crouch))
                sample = compare_actor(pages, pose, target)
                actors.append(dict(approach=side, screen=index, stance=label, **sample))
                for row in sample['tiers']:
                    if row['gained'] or row['lost']:
                        issues.append(f'{side} {label} actor mask differs from reference')
                    if label in ('covered', 'crouched') and row['after']:
                        issues.append(f'{side} {label} leaks')
                    if label in ('edge', 'crouch edge') and not 0 < row['after'] < row['possible']:
                        issues.append(f'{side} {label} lacks a partially exposed actor')
                    if label in ('clear', 'deck') and not row['after']:
                        issues.append(f'{side} {label} hides the clear actor')

        for i, sides in enumerate(poses):
            for pose in sides:
                target = actor_target(final['cover'][i], pose, 0, True)
                sample = compare_actor(pages, pose, target)
                actors.append(dict(screen=i, side=pose['side'], stance='crouched centre', **sample))
                if any(row['before'] or row['after'] for row in sample['tiers']):
                    issues.append(f'Screen {i} {pose["side"]} actor leak')

        faces = []
        for i, sides in enumerate(poses):
            result = [page.evaluate(FACE_MASK, dict(index=i, poses=sides)) for page in pages]
            for prior, current in zip(*result, strict=True):
                side, tier = current['side'], current['tier']
                assert current['facePixels'] == prior['facePixels'] and current['facePixels'] > 500
                if current['contextPixels'] < .55 * current['outline']:
                    issues.append(f'Obscured photograph {i} {side}')
                old_outline = int.from_bytes(base64.b64decode(prior['outlineMask']), 'little')
                new_outline = int.from_bytes(base64.b64decode(current['outlineMask']), 'little')
                outline_delta = (old_outline ^ new_outline).bit_count()
                if outline_delta:
                    issues.append(f'Screen {i} {side} has a changed exterior silhouette')
                if current['enclosed'] or current['holes']:
                    issues.append(f'Screen {i} {side} at tier {tier} has transparent pixels')
                faces.append(dict(screen=i, side=side, tier=tier, samples=current['facePixels'],
                                  beforeHoles=prior['holes'], afterHoles=current['holes'], outlineDelta=outline_delta,
                                  beforeEnclosed=prior['enclosed'], afterEnclosed=current['enclosed'],
                                  beforeOutline=prior['outline'], afterOutline=current['outline'],
                                  beforeContext=prior['contextPixels'], afterContext=current['contextPixels']))

        methods = dict(face='Isolate each original instance and test every central face pixel '
                       '(93% width, 4 to 95% height) for full opacity. Flood the entire outline for '
                       'enclosed transparent pixels. Count its contribution in the complete street '
                       'by rendering with and without the instance at 480 by 270.',
                       actor='Retain the full scene depth for a real character, then clear depth '
                       'for its reference silhouette. Gained and lost are per-pixel binary alpha '
                       'differences between editions at 360 by 204.',
                       tiers=['High', 'Balanced', 'Low'])
        report = dict(world='yerevan', browser=browser.version, before=original['revision'],
                      after=final['revision'], solids=final['cover'], models=final['models'],
                      trianglesBefore=sum(m['triangles'] for m in original['models']),
                      trianglesAfter=sum(m['triangles'] for m in final['models']),
                      photos=photos, approachPhotos=approach_photos, faces=faces, actors=actors,
                      methods=methods, issues=list(dict.fromkeys(issues)))
        write(output / 'platform.json', report)
        print(f'{len(photos)} screen photos, {len(faces)} opacity masks, '
              f'{len(actors) * 3} paired actor masks. {report["issues"]}', flush=True)
        if issues:
            raise SystemExit(1)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('before_url')
    cli.add_argument('after_url')
    cli.add_argument('output', type=Path)
    cli.add_argument('--sign-update', action='store_true', help='Expect the new overhead name and unchanged control frames')
    args = cli.parse_args()
    check(args.before_url, args.after_url, args.output, args.sign_update)
