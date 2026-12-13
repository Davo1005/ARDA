// The ridge strip matches the frozen arena sky below its sun. Only the generic
// building band is repainted. The physical hillside and city blocks render in front.
const ridgeWidth = 950, skyHeight = 280, bandTop = 194;
const farRidge = [[0,209],[61,185],[99,201],[162,174],[217,203],[291,178],[372,209],
    [448,184],[526,203],[580,181],[651,198],[727,167],[800,195],[881,173],[950,209]];
const nearRidge = [[0,237],[86,211],[137,229],[217,197],[272,219],[324,194],
    [430,230],[483,209],[553,227],[622,200],[699,223],[769,192],[864,220],[950,237]];
const panoramaWidth = 4096, panoramaHeight = 150, tau = 2*Math.PI;
let backdrop;

function surface(width, height) {
    const canvas = document.createElement("canvas");
    canvas.width = width;
    canvas.height = height;
    return canvas;
}

function shape(ctx, color, points) {
    ctx.beginPath();
    ctx.moveTo(...points[0]);
    for (const point of points.slice(1)) ctx.lineTo(...point);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
}

function block(ctx, color, x, y, width, height) {
    ctx.fillStyle = color;
    ctx.fillRect(x,y,width,height);
}

function ridgeStrip() {
    const strip = surface(ridgeWidth, skyHeight-bandTop);
    const ctx = strip.getContext("2d");
    ctx.translate(0,-bandTop);
    const wash = ctx.createLinearGradient(0,0,0,skyHeight);
    wash.addColorStop(0,"#738da5");
    wash.addColorStop(.47,"#a5ada9");
    wash.addColorStop(1,"#cebba1");
    block(ctx,wash,0,bandTop,ridgeWidth,strip.height);
    ctx.fillStyle="#ffe3aa";
    ctx.beginPath();
    ctx.arc(565,158,43,0,tau);
    ctx.fill();
    for (let i=0;i<5;i++) block(ctx,"#efad93",520,168+i*6,88,1+i*.3);
    for (const [ridge,tone] of [[farRidge,"#a8a397"],[nearRidge,"#848a7a"]])
        shape(ctx,tone,[...ridge,[ridgeWidth,skyHeight],[0,skyHeight]]);
    return strip;
}

// Elevations in the panorama are measured upward from the horizon. The east
// district has the sloping stadium tower and a low ring of stands at its foot.
function olympicPark(ctx, x) {
    ctx.save();
    ctx.translate(x,0);
    shape(ctx,"#999d99",[[-33,46],[-22,53],[3,57],[28,58],[61,55],[80,49],[74,46],[22,51]]);
    shape(ctx,"#babbb0",[[-35,47],[-22,54],[1,58],[27,59],[61,56],[81,50],[63,52],[27,56],[-8,55]]);
    for(let i=0;i<9;i++){
        const px=-17+i*10, crown=54-((px-24)/24)**2;
        shape(ctx,"#979d98",[[px,crown-1],[px+4,crown-1],[px+1,45],[px-3,45]]);
    }
    shape(ctx,"#9da5a2",[[-36,51],[-23,54],[-5,89],[9,117],[17,119],[14,113],[-3,84],[-14,53]]);
    shape(ctx,"#bdc0b5",[[-24,54],[-18,54],[0,89],[15,116],[9,117],[-7,90]]);
    shape(ctx,"#8b999a",[[6,115],[10,122],[23,125],[27,124],[23,118],[15,115]]);
    shape(ctx,"#d1ccba",[[10,122],[23,126],[29,125],[26,123],[11,120]]);
    shape(ctx,"#839396",[[10,118],[13,121],[24,123],[22,121],[14,118]]);
    for(let i=0;i<5;i++){
        const t=.18+i*.14, px=-19+33*t, py=54+61*t;
        shape(ctx,"#a4aba6",[[px-2,py],[px+3,py+.9],[px+3.4,py+1.7],[px-1.6,py+.9]]);
    }
    ctx.strokeStyle="#a9b2ab";
    ctx.lineWidth=1;
    for (const end of [16,26,38,50,62]) {
        ctx.beginPath();
        ctx.moveTo(17,117);
        ctx.lineTo(end,57-(end-26)**2*.002);
        ctx.stroke();
    }
    ctx.restore();
}

function roofs(ctx) {
    // A distant, pale line of roofs is set behind wider brick terraces. Even at
    // a small field of view their slates, cornices and chimneys differ in scale.
    let i=0;
    for(let x=-22;x<panoramaWidth;x+=19,i++) {
        const roof=38+8*Math.sin(x*.012)+5*Math.sin(x*.034)+[2,5,0,7,1][i%5];
        const tone=["#a3a49e","#a0a39e","#aaaba1"][i%3];
        shape(ctx,tone,[[x,0],[x,roof-4],[x+4,roof],[x+11,roof+1],[x+17,roof-4],[x+22,roof-4],[x+22,0]]);
    }
    olympicPark(ctx,Math.round(1.30/tau*panoramaWidth));
    // A second, distinct massing to the south-west: a stepped downtown crown
    // and smaller office roofs, seen through the same distant air as the stadium.
    for (const [x,w,h] of [[2290,31,61],[2327,37,83],[2369,32,65],[2414,30,72],[2456,27,57]]) {
        shape(ctx,"#949d9c",[[x,0],[x,h-7],[x+5,h-7],[x+5,h],[x+w-7,h],
            [x+w-7,h-5],[x+w,h-5],[x+w,0]]);
        block(ctx,"#a9afaa",x+4,h-15,w-10,1.5);
        block(ctx,"#a1aaa7",x+w-8,0,5,h-6);
    }
    let x=-36, n=0;
    while(x<panoramaWidth) {
        const w=[33,46,25,41,57,29,38][n%7], h=22+6*Math.sin(x*.018)+[2,7,4,13,1][n%5];
        const wall=["#9b9188","#92958f","#9b978c","#97918b"][n%4];
        block(ctx,wall,x,0,w,h);
        block(ctx,"#888d87",x+w*.83,0,w*.17,h);
        if(n%4===2) {
            for(let bay=0;bay<3;bay++) {
                const a=x+bay*w/3;
                shape(ctx,"#818c8b",[[a,h],[a+w/3,h+5],[a+w/3,h]]);
            }
        } else {
            shape(ctx,"#808b8d",[[x-1,h],[x+4,h+5],[x+w-5,h+5],[x+w+1,h]]);
            block(ctx,"#b0aba0",x,h-.7,w,1.55);
            block(ctx,"#888b86",x+w*.68,h+4,3.8,4+n%4);
            if(n%3===0)shape(ctx,"#a6a295",[[x+8,h+1],[x+8,h+6],[x+11,h+9],[x+14,h+6],[x+14,h+1]]);
        }
        for(let win=x+4;win<x+w*.80-2;win+=8)
            block(ctx,n%3===1?"#a7a398":"#868c88",win,h-7,2.6,3.8);
        x+=w;
        n++;
    }
    // Slate mansards on adjoining walk-ups give the near band a human scale.
    // Their dormers are readable below the much paler stadium in the east.
    for(const [left,width,eaves,tone] of [[773,23,32,"#a3988b"],[796,30,35,"#a18f83"],[826,21,29,"#aaa18f"]]){
        block(ctx,tone,left,0,width,eaves);
        shape(ctx,"#7e898c",[[left-1,eaves],[left+3,eaves+8],[left+width-3,eaves+8],[left+width+1,eaves]]);
        block(ctx,"#c0b8a5",left-1,eaves-1,width+2,1.5);
        block(ctx,"#908b83",left+width-7,eaves+7,2.7,4.3);
        for(let bay=left+5;bay<left+width-2;bay+=8){
            block(ctx,"#a8aaa1",bay,eaves+1,3,4);
            shape(ctx,"#b4b3a7",[[bay-.8,eaves+5],[bay+1.4,eaves+7],[bay+3.8,eaves+5]]);
            for(let floor=1;floor<5;floor++)block(ctx,"#808c8c",bay,eaves-floor*6,2.6,3.5);
        }
    }
}

function panorama() {
    const skyline=surface(panoramaWidth,panoramaHeight);
    const ctx=skyline.getContext("2d");
    ctx.translate(0,panoramaHeight);
    ctx.scale(1,-1);
    // Fade the roofline into the ridge at the wrap seam.
    roofs(ctx);
    ctx.globalCompositeOperation="destination-in";
    const edge=ctx.createLinearGradient(0,0,panoramaWidth,0);
    edge.addColorStop(0,"transparent");
    edge.addColorStop(.012,"white");
    edge.addColorStop(.988,"white");
    edge.addColorStop(1,"transparent");
    block(ctx,edge,0,0,panoramaWidth,panoramaHeight);
    return skyline;
}

function paintWrapped(ctx,image,period,scroll,width,top,height,overlap=0) {
    const offset=((scroll%period)+period)%period;
    for(let x=-offset;x<width;x+=period) ctx.drawImage(image,x,top,period+overlap,height);
}

export function drawMontrealHorizon(ctx,width,horizon,focal,yaw) {
    backdrop??={ridge:ridgeStrip(),city:panorama()};
    const ridgePeriod=Math.round(width*1.25);
    const ridgeTop=(horizon+1)*bandTop/skyHeight;
    ctx.save();
    ctx.beginPath();
    ctx.rect(0,0,width,horizon);
    ctx.clip();
    paintWrapped(ctx,backdrop.ridge,ridgePeriod,yaw/tau*ridgePeriod*4,width,ridgeTop,horizon+1-ridgeTop,1);
    const period=tau*focal, height=panoramaHeight*period/panoramaWidth;
    paintWrapped(ctx,backdrop.city,period,yaw*focal-width/2,width,horizon-height,height);
    ctx.restore();
}
