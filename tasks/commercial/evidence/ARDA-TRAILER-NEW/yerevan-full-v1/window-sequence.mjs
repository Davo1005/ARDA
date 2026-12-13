// Storyboard coordinates are pixels in the original 1672 x 941 window plate.
const W=1280,H=720,SW=1672,SH=941;
function surface(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return c}
async function picture(name){const img=new Image();img.src=new URL(name,import.meta.url);await img.decode();return img}
const [station,look,point,hand,radio,belt]=await Promise.all([
  '../yerevan-platform-01/station-plate.png','woman-at-window.png','carriage-window.png',
  'wipe-hand.png','player-radio.png','belt-radio.png'].map(picture));
const canvas=surface(W,H),ctx=canvas.getContext('2d',{alpha:false});
const clamp=n=>Math.max(0,Math.min(1,n));
const s=n=>{const t=clamp(n);return t*t*(3-2*t)};
const ease=(t,a,b)=>s((t-a)/(b-a)),lerp=(a,b,t)=>a+(b-a)*t;
const amp=(t,c,w)=>Math.exp(-Math.pow((t-c)/w,2));
const pane=new Path2D('M105 61 Q110 34 164 33 L1517 41 Q1574 44 1582 104 L1553 685 Q1547 731 1482 737 L152 760 Q105 760 98 702 Z');

// A stationary condensation layer. Its broad blur completely veils the passengers
// until an inside hand clears a swath across the pane.
const mist=surface(836,471),mc=mist.getContext('2d');
mc.fillStyle='#59646a';mc.fillRect(0,0,836,471);
mc.save();mc.filter='blur(19px)';mc.globalAlpha=.14;mc.drawImage(look,-12,-12,862,495);mc.restore();
let rng=0x7304f9;function random(){rng=(Math.imul(rng,1664525)+1013904223)>>>0;return rng/4294967296}
for(let i=0;i<28000;i++){
  const x=random()*836,y=random()*471,r=random()**3;
  mc.fillStyle=i%2?'rgba(190,207,208,.10)':'rgba(16,32,41,.12)';
  mc.fillRect(x,y,.4+1.2*r,.5+4*r);
}
for(let i=0;i<80;i++){
  const x=random()*836,y=random()*471,rad=9+random()*39,g=mc.createRadialGradient(x,y,0,x,y,rad);
  g.addColorStop(0,'rgba(172,189,192,.10)');g.addColorStop(1,'rgba(172,189,192,0)');mc.fillStyle=g;mc.fillRect(x-rad,y-rad,rad*2,rad*2);
}
const wiped=surface(836,471),wc=wiped.getContext('2d');
const palmPath=u=>[lerp(171,1335,u),490-190*Math.sin(u*Math.PI)+40*u];
function paintMist(t){
  wc.clearRect(0,0,836,471);wc.drawImage(mist,0,0);
  const f=ease(t,19.92,22.02);
  if(f>0){
    wc.save();wc.globalCompositeOperation='destination-out';wc.scale(.5,.5);wc.lineCap='round';wc.lineJoin='round';
    for(const [weight,alpha] of [[460,.16],[420,.30],[370,.62],[332,.97]]){
      wc.strokeStyle='rgba(0,0,0,'+alpha+')';wc.lineWidth=weight;wc.beginPath();
      for(let j=0;j<=30;j++){const [x,y]=palmPath(f*j/30);if(j===0)wc.moveTo(x,y);else wc.lineTo(x,y)}wc.stroke();
    }
    wc.restore();
  }
  ctx.save();ctx.clip(pane);ctx.globalAlpha*=1-.88*ease(t,21.65,23.55);ctx.drawImage(wiped,0,0,SW,SH);ctx.restore();
}
const pointingArm=surface(SW,SH),ac=pointingArm.getContext('2d');
ac.save();ac.clip(new Path2D('M402 758 Q487 709 566 650 Q616 605 670 583 Q714 536 787 506 Q823 495 852 498 L952 491 Q981 487 981 506 Q981 519 957 523 L864 537 L846 543 Q877 555 877 575 Q895 601 861 607 Q862 627 839 637 L771 650 Q742 663 715 680 L790 742 L459 765 Z'));
ac.drawImage(point,0,0,SW,SH);ac.restore();
// Animate the original photographed lip contour. The surrounding cheek and
// chin taper to zero displacement at the edge of the patch.
const lipBounds={x:350,y:396,w:172,h:120};
const neutralLips=surface(lipBounds.w,lipBounds.h);
const lipContext=neutralLips.getContext('2d',{willReadFrequently:true});
lipContext.drawImage(look,lipBounds.x,lipBounds.y,lipBounds.w,lipBounds.h,0,0,lipBounds.w,lipBounds.h);
const lipTexture=lipContext.getImageData(0,0,lipBounds.w,lipBounds.h).data;
const lipSeam=[];
for(let x=0;x<lipBounds.w;x++){
  const prediction=42+5*clamp((x-32)/96);
  let best=prediction,lowest=Infinity;
  for(let y=Math.round(prediction)-3;y<=Math.round(prediction)+3;y++){
    const pixel=4*(y*lipBounds.w+x);
    const shade=lipTexture[pixel+1]+.25*lipTexture[pixel]+1.6*Math.abs(y-prediction);
    if(shade<lowest){lowest=shade;best=y}
  }
  lipSeam.push(best);
}
function lipPose(open,round){
  const {w,h}=lipBounds,pose=surface(w,h),pen=pose.getContext('2d');
  const result=pen.createImageData(w,h),pixels=result.data;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const offset=(x-84)/50;
    const seam=lipSeam[x];
    const shape=Math.max(0,1-offset*offset);
    const distance=y-seam;
    const surround=Math.exp(-Math.pow(distance/35,2));
    const lipX=Math.max(0,Math.min(w-1.001,x+round*9*offset*shape*surround));
    const topShift=2.8*open*shape,lowerShift=15*open*shape;
    const sourceY=distance<0 ? y+topShift*surround : y-lowerShift*surround;
    const lipY=Math.max(0,Math.min(h-1.001,sourceY));
    const x0=Math.floor(lipX),y0=Math.floor(lipY),fx=lipX-x0,fy=lipY-y0;
    const dest=4*(y*w+x),src=4*(y0*w+x0);
    const gap=Math.min(distance+topShift,lowerShift-distance);
    const inside=clamp(gap)*clamp(shape*7);
    const depth=clamp((distance+topShift)/(topShift+lowerShift+.001));
    for(let c=0;c<3;c++){
      const upper=lipTexture[src+c]*(1-fx)+lipTexture[src+4+c]*fx;
      const lower=lipTexture[src+4*w+c]*(1-fx)+lipTexture[src+4*w+4+c]*fx;
      const skin=upper*(1-fy)+lower*fy;
      const enamel=open*shape*Math.exp(-Math.pow((depth-.14)/.10,2));
      const interior=[30,12,14][c]+[52,41,31][c]*enamel+[13,4,5][c]*depth;
      pixels[dest+c]=skin*(1-inside)+interior*inside;
    }
    pixels[dest+3]=255;
  }
  pen.putImageData(result,0,0);
  return pose;
}
const vowels=Array.from({length:17},(_,i)=>[lipPose(i/16,0),lipPose(i/16,.9)]);
function silentQuestion(t){
  const syllables=[
    [34.79,.13,.96],[35.17,.10,.78],[35.43,.09,.49],[35.78,.12,.44],
    [36.12,.10,.65],[36.55,.16,.93],[37.04,.19,.70]
  ];
  const opening=clamp(syllables.reduce((v,[at,width,a])=>v+a*amp(t,at,width),0));
  const rounded=clamp(amp(t,34.88,.12)+.66*amp(t,35.77,.14)+.45*amp(t,36.18,.13));
  const shapes=vowels[Math.round(opening*16)];
  ctx.drawImage(shapes[0],lipBounds.x,lipBounds.y);
  ctx.save();ctx.globalAlpha*=rounded;ctx.drawImage(shapes[1],lipBounds.x,lipBounds.y);ctx.restore();
}

function crop(img,w,cx,cy){
  const h=w*H/W;const x=Math.max(0,Math.min(img.width-w,cx-w/2)),y=Math.max(0,Math.min(img.height-h,cy-h/2));
  ctx.drawImage(img,x,y,w,h,0,0,W,H);
}
function exterior(t){
  const f=ease(t,10,13.6),g=ease(t,13.8,16.3);
  crop(station,lerp(1373,879,f)-85*g,lerp(925,347,f)-15*g,lerp(418,516,f)-10*g);
}
function handAt(t){
  const u=ease(t,19.92,22.02),[x,y]=palmPath(u);
  const grow=ease(t,19.23,19.96),drop=ease(t,21.99,22.47);
  ctx.save();ctx.clip(pane);
  ctx.translate(x,y+245*(1-grow)+350*drop);
  ctx.rotate(-.45+.91*u);ctx.globalAlpha=.91*grow*(1-drop);
  ctx.drawImage(hand,-164,-265,330,495);
  ctx.restore();
}
function windowScene(t){
  const approach=ease(t,17.56,19.82),rack=ease(t,22.9,24.9),close=ease(t,33.88,34.61)*(1-ease(t,37.5,38.55));
  const w=lerp(1660,1432,approach)-472*close+40*rack;
  const cx=lerp(828,737,approach)+67*rack-356*close,cy=lerp(477,420,approach)-22*close;
  const x=Math.max(0,cx-w/2),y=Math.max(0,cy-w*H/W/2);
  const kicks=[16.76,17.11,17.52].reduce((n,k)=>n+amp(t,k+.025,.035),0);
  ctx.save();const scale=W/w;ctx.scale(scale,scale);ctx.translate(-x+kicks*2,-y+kicks*1.3);
  ctx.drawImage(look,0,0,SW,SH);
  const gesture=ease(t,22.56,23.47)*(1-ease(t,25.8,26.4));
  if(gesture>0){ctx.save();ctx.clip(pane);ctx.translate(450,745);ctx.rotate(.89*(1-gesture));ctx.translate(-450,-745);ctx.globalAlpha=Math.min(1,gesture*4);ctx.drawImage(pointingArm,0,0);ctx.restore()}
  if(t>34.55&&t<37.72)silentQuestion(t);
  if(t<23.75){
    paintMist(t);
    if(t>=16.60&&t<17.78){ctx.save();ctx.clip(pane);ctx.globalAlpha=.035+.12*kicks;
      ctx.translate(479,520);ctx.scale(1+.08*kicks,1+.08*kicks);ctx.drawImage(hand,-89,-134,178,257);ctx.restore()}
    if(t>=19.23&&t<22.47)handAt(t);
  }
  ctx.restore();
}
// A local displacement around the visible push-to-talk switch makes the
// thumb flex independently from the radio body.
const radioPoses=[];
function radioPose(amount){
  const base=surface(650,650),bc=base.getContext('2d',{willReadFrequently:true});bc.drawImage(radio,0,0,650,650);
  const from=bc.getImageData(0,0,650,650),to=bc.createImageData(650,650);to.data.set(from.data);
  for(let y=194;y<333;y++)for(let x=78;x<211;x++){
    const g=Math.exp(-(((x-157)/34)**2+((y-239)/46)**2));
    const sx=Math.max(0,Math.min(649,Math.round(x-11*amount*g))),sy=Math.round(y+4*amount*g);
    const si=(sy*650+sx)*4,di=(y*650+x)*4;
    for(let c=0;c<4;c++)to.data[di+c]=from.data[si+c];
  }
  bc.putImageData(to,0,0);return base;
}
for(let n=0;n<=8;n++)radioPoses.push(radioPose(n/8));
function heldRadio(t){
  const pickup=ease(t,30.38,31.45),raise=ease(t,37.73,40.37),yieldFace=ease(t,33.75,34.45)*(1-raise);
  const press=ease(t,31.76,32.03)*(1-ease(t,34.04,34.36));
  const size=lerp(599,515,raise),x=lerp(715,385,raise)+70*yieldFace;
  const y=lerp(400,257,raise)+(1-pickup)*365+159*yieldFace+2*Math.sin(t*1.7);
  ctx.save();ctx.translate(x+size*.32,y+size*.57);ctx.rotate(-.10*pickup-.15*raise+.035*press);
  ctx.drawImage(radioPoses[Math.round(press*8)],-size*.32,-size*.57,size,size);
  if(press>.05){ctx.globalAlpha=press*.80;ctx.fillStyle='#f9a74c';ctx.beginPath();ctx.arc(size*.023,-size*.306,3.6,0,Math.PI*2);ctx.fill()}
  ctx.restore();
}
function subtitle(text,opacity=1){
  ctx.save();ctx.globalAlpha=opacity;ctx.textAlign='center';ctx.font='500 30px "Segoe UI", sans-serif';
  const span=ctx.measureText(text).width;ctx.fillStyle='rgba(9,17,23,.78)';
  ctx.beginPath();ctx.roundRect((W-span)/2-18,643,span+36,52,6);ctx.fill();
  ctx.fillStyle='#f8f3e7';ctx.textBaseline='middle';ctx.fillText(text,W/2,669);ctx.restore();
}
const quotes=[
  [10.72,14.45,'The last passenger has stepped off. The train is empty.'],
  [26.20,31.02,'Yerevan, this is Tokyo. Did it say your train was empty, too?'],
  [32.08,34.07,'Yeah. I can see them.'],[34.58,37.72,'How many of us are there?']
];
const mark=[new Path2D('M0 100 L38 0 H52 L90 100 H71 L64 80 H26 L19 100 Z M32 64 H58 L45 27 Z'),
  new Path2D('M0 100 V0 H52 L72 17 V48 L56 62 L83 100 H60 L35 64 H18 V100 Z M18 16 V47 H45 L54 39 V24 L46 16 Z'),
  new Path2D('M0 100 V0 H49 L77 25 V75 L49 100 Z M18 16 V84 H42 L59 68 V32 L42 16 Z')];
export const frameCount=960;
export function draw(frame){
  const t=10+frame/24;
  ctx.setTransform(1,0,0,1,0,0);ctx.fillStyle='#080c10';ctx.fillRect(0,0,W,H);
  if(t<16.28)exterior(t);
  if(t>=15.52){ctx.save();ctx.globalAlpha=ease(t,15.52,16.28);windowScene(t);ctx.restore()}
  if(t>=25.43&&t<30.93){
    ctx.save();ctx.globalAlpha=ease(t,25.43,25.74)*(1-ease(t,30.37,30.93));
    const push=ease(t,25.4,30.9);crop(belt,lerp(1654,1310,push),lerp(837,991,push),lerp(468,449,push));ctx.restore();
  }
  if(t>=30.38)heldRadio(t);
  for(const [a,b,text] of quotes)if(t>=a&&t<b)subtitle(text,Math.min(ease(t,a,a+.10),1-ease(t,b-.10,b)));
  if(t>=46.15){
    ctx.fillStyle='rgba(9,16,21,'+ease(t,46.15,46.85)+')';ctx.fillRect(0,0,W,H);
    ctx.save();ctx.globalAlpha=ease(t,46.46,47.4);const size=1.63+.035*ease(t,46.5,50);
    ctx.translate(W/2-199*size,H/2-50*size);ctx.scale(size,size);ctx.fillStyle='#f1e2c4';
    [0,106,207,308].forEach((x,i)=>{ctx.save();ctx.translate(x,0);ctx.fill(mark[[0,1,2,0][i]],'evenodd');ctx.restore()});ctx.restore();
  }
  return canvas;
}
