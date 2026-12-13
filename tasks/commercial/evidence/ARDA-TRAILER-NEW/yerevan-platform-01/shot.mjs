// ARDA — Opening Scene, Version 1. First-person station reveal ending at YEREVAN.
export const frameRate = 24;
export const frameCount = 240;
const width = 1280, height = 720;
const plate = new Image();
plate.src = new URL('./station-plate.png', import.meta.url).href;
await plate.decode();
const canvas = document.createElement('canvas');
canvas.width = width; canvas.height = height;
const ctx = canvas.getContext('2d', {alpha:false});
const clamp = x => Math.max(0, Math.min(1,x));
const smooth = value => { const x=clamp(value); return x*x*(3-2*x); };
const mix = (a,b,t) => a+(b-a)*t;

// Worn card stock, two punch marks and faded serial ruling, with no legible copy.
function paintTicket(){
    const paper=document.createElement('canvas');
    paper.width=440; paper.height=188;
    const p=paper.getContext('2d');
    const outline=new Path2D('M4 4 L183 2 L245 5 L431 4 L437 25 L435 83 L439 126 L425 135 L435 146 L433 181 L290 184 L213 180 L142 186 L6 183 L2 154 L5 111 L2 76 L9 67 L2 56 Z');
    p.clip(outline);
    p.fillStyle='#b6a78c';p.fillRect(0,0,440,188);
    let seed=51821;
    function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
    for(let i=0;i<22000;i++){
        p.fillStyle=random()>.48?'rgba(78,62,48,.17)':'rgba(237,217,184,.29)';
        p.fillRect(random()*440,random()*188,.4+random()*2,1);
    }
    p.strokeStyle='#827665';p.lineWidth=1.6;p.strokeRect(11,12,416,162);
    p.strokeStyle='rgba(113,59,45,.72)';p.lineWidth=3;p.strokeRect(18,19,397,146);
    p.fillStyle='#87745b';p.fillRect(85,27,2,133);
    p.fillStyle='#6f6356';
    for(let i=0;i<17;i++)p.fillRect(26+(i%3),32+i*7.1,34+random()*16,1+random()*1.5);
    p.strokeStyle='#876650';p.lineWidth=2;
    for(let i=0;i<3;i++){p.beginPath();p.ellipse(164,94,48-i*5,40-i*5,-.08,0,Math.PI*2);p.stroke()}
    for(let row=0;row<4;row++)for(let col=0;col<4;col++)p.fillRect(245+col*36,55+row*18,17+random()*12,2);
    p.fillStyle='rgba(237,221,193,.48)';p.fillRect(212,0,3,188);
    p.fillStyle='rgba(85,66,48,.25)';p.fillRect(215,0,2,188);
    p.globalCompositeOperation='destination-out';
    for(const x of [39,374]){p.beginPath();p.ellipse(x,22,5,4,-.26,0,Math.PI*2);p.fill()}
    return paper;
}
const paper=paintTicket();

function drawTicket(time){
    const wind=smooth((time-2.72)/.36)*(1-smooth((time-5.72)/.78));
    const path=.58*smooth((time-2.77)/1.47)+.42*smooth((time-4.16)/1.97);
    const wobble=Math.sin(time*10.7+.5);
    const x=mix(.300,.423,path)+wind*.008*Math.sin(path*10);
    const y=mix(.912,.683,path);
    const size=mix(.074,.023,path)*plate.width;
    const lift=wind*(.008+.013*(.5+.5*wobble))*plate.height;
    const angle=-.31+.63*path+wind*.50*Math.sin(2.4+path*8);
    ctx.save();
    ctx.translate(x*plate.width,y*plate.height);ctx.rotate(angle*.65);
    ctx.scale(1,.32);ctx.filter='blur(2px)';
    ctx.fillStyle='rgba(15,15,18,'+(.48-.21*wind)+')';ctx.beginPath();
    ctx.ellipse(0,2,size*.52,size*.22,0,0,Math.PI*2);ctx.fill();
    ctx.restore();
    ctx.save();ctx.translate(x*plate.width,y*plate.height-lift);ctx.rotate(angle);
    const h=size*.355, strips=24;
    ctx.globalAlpha=.98;
    for(let i=0;i<strips;i++){
        const u=(i+.5)/strips;
        const curl=wind*Math.sin(u*5.6-time*12)*h*.16;
        const folded=1+wind*.22*Math.sin(u*4.7+time*9);
        const lighting=.11+.14*wind*(.5+.5*Math.sin(u*4.7+time*9));
        const dx=(i/strips-.5)*size, dy=-(h*folded)/2+curl;
        ctx.drawImage(paper,i*paper.width/strips,0,paper.width/strips,paper.height,
            dx,dy,size/strips+.35,h*folded);
        ctx.fillStyle='rgba(25,31,42,'+lighting+')';
        ctx.fillRect(dx,dy+h*.08,size/strips,h*folded*.83);
    }
    ctx.restore();
}

export function draw(frame){
    const t=frame/frameRate;
    const follow=smooth((t-2.89)/3.25);
    const rise=smooth((t-5.00)/2.70);
    const finish=smooth((t-7.72)/2.4);
    const cropWidth=plate.width*(.433+.073*follow+.392*rise-.077*finish);
    const cropHeight=cropWidth*height/width;
    const centerX=(.319+.082*follow+.122*rise+.030*finish)*plate.width;
    const centerY=(.790-.087*follow-.212*rise-.047*finish)*plate.height;
    const left=Math.min(plate.width-cropWidth,Math.max(0,centerX-cropWidth/2));
    const top=Math.min(plate.height-cropHeight,Math.max(0,centerY-cropHeight/2));
    const scale=width/cropWidth;
    ctx.setTransform(scale,0,0,scale,-left*scale,-top*scale);
    ctx.drawImage(plate,0,0);
    drawTicket(t);
    ctx.resetTransform();
    const fade=smooth((t-.9)/1.65);
    if(fade<1){ctx.fillStyle='rgba(0,0,0,'+(1-fade)+')';ctx.fillRect(0,0,width,height)}
    return canvas;
}
