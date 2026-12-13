// The flat skyline in the 5308 sky tile sat in front of both mountain ranges.
// Restore that tile without its buildings in the open sky above UX04's roofline.
const fullTurn = 2 * Math.PI;
const skylineHorizon = 582;
const ridgeUrl = new URL('./market-ridges.png', import.meta.url);
const rooflineUrl = new URL('./market-roofline.json', import.meta.url);

async function loadRidges() {
    const ridges = new Image();
    ridges.src = ridgeUrl.href;
    const [response] = await Promise.all([fetch(rooflineUrl), ridges.decode()]);
    if (!response.ok) throw Error('Tokyo roof outline returned ' + response.status);
    const {width, corners, gaps} = await response.json();
    const outline = new Uint16Array(width);
    corners.forEach(([x, top], i) => outline.fill(top, x, corners[i + 1]?.[0] ?? width));
    return {ridges, outline, gaps};
}

function drawAboveRoofs(ctx, width, horizon, focal, yaw, {ridges, outline, gaps}) {
    const pixelsPerRadian = outline.length / fullTurn;
    const tileWidth = Math.round(width * 1.25);
    const scroll = yaw / fullTurn * tileWidth * 4;
    const offset = ((scroll % tileWidth) + tileWidth) % tileWidth;
    ctx.save();
    const sky = new Path2D();
    const openings = new Path2D();
    sky.moveTo(0, 0);
    // A one-pixel skyline trace keeps antennas, the mast and thin roof details.
    for (let x = 0; x <= width; x++) {
        const angle = Math.atan((x - width / 2) / focal);
        const u = Math.floor(outline.length / 2 + (yaw + angle) * pixelsPerRadian);
        const column = ((u % outline.length) + outline.length) % outline.length;
        const scale = focal / (pixelsPerRadian * Math.cos(angle));
        const rowY = row => horizon + (row - skylineHorizon) * scale;
        sky.lineTo(x, Math.min(horizon, rowY(outline[column]) - .65));
        const gapsHere = gaps[column];
        if (gapsHere) {
            for (let i = 0; i < gapsHere.length; i += 2) {
                const top = rowY(gapsHere[i]) + .4;
                const height = Math.min(horizon, rowY(gapsHere[i + 1]) - .4) - top;
                if (height > 0) openings.rect(x, top, 1, height);
            }
        }
    }
    sky.lineTo(width, 0);
    sky.closePath();
    sky.addPath(openings);
    ctx.clip(sky);
    for (let x = -offset; x < width; x += tileWidth) ctx.drawImage(ridges, x, 0, tileWidth + 1, horizon + 1);
    ctx.restore();
}

export function preserveMarketRidges(scene) {
    let resources;
    return {...scene, async prepareBackground() {
        resources ??= loadRidges().catch(() => {resources = undefined; return null;});
        const [base, layers] = await Promise.all([scene.prepareBackground(), resources]);
        if (!base.drawBackground || !layers) return base;
        const frame = document.createElement('canvas');
        const paint = frame.getContext('2d');
        let lastYaw, lastFocal, lastHorizon;
        return {...base, drawBackground(ctx, width, horizon, focal, yaw) {
            if (frame.width !== width || lastHorizon !== horizon || lastFocal !== focal || lastYaw !== yaw) {
                if (frame.width !== width) frame.width = width;
                if (frame.height !== Math.ceil(horizon)) frame.height = Math.ceil(horizon);
                base.drawBackground(paint, width, horizon, focal, yaw);
                drawAboveRoofs(paint, width, horizon, focal, yaw, layers);
                lastYaw = yaw;
                lastFocal = focal;
                lastHorizon = horizon;
            }
            ctx.drawImage(frame, 0, 0);
        }};
    }};
}
