import {box,face,strut} from "../../depot/geometry.js";

const paper=new URL("./mulberry-paper.png",import.meta.url).href;
const elm=new URL("./elm-grain.png",import.meta.url).href;
function finish(color,cell,metres,roughness,specular,strength,tileUrl) {
  return {color,surface:{kind:"limestone",cell,metres,roughness,specular,strength,tileUrl}};
}
export const passageMaterials={
  oiledElm:finish("#8e6042",1,1.25,.70,.13,.60,elm),
  deepElm:finish("#564235",1,1.25,.84,.07,.44,elm),
  screenPaper:finish("#f0dcb4",2,.70,.95,.035,.54,paper),
  newPaper:finish("#fff0c8",2,.70,.95,.035,.45,paper),
  unbleached:finish("#e1c394",2,.70,.95,.035,.61,paper),
  fibre:finish("#f3deba",2,.70,.95,.035,.54,paper),
  floorElm:finish("#ae8a67",1,1.94,.83,.10,.62,elm),
  floorHoney:finish("#b9936d",1,1.94,.81,.10,.60,elm),
  floorLight:finish("#c4a37c",1,1.94,.80,.11,.58,elm),
  plasterWarm:finish("#d5ba95",0,2.4,.92,.05,.27),
  charcoal:{color:"#403b34"}, mutedBlue:{color:"#446461"}, jadeEdge:{color:"#8faca1"},
  redEarth:finish("#b0634b",1,1.65,.72,.11,.40,elm),
  paintedPost:finish("#a5503b",2,1.6,.62,.20,.16,paper),
  soffitGreen:finish("#405c53",1,1.55,.83,.06,.26,elm),
  stoneA:finish("#b8a48a",0,2.80,.87,.08,.54),
  stoneB:finish("#bdac94",0,2.80,.87,.08,.54),
  weathered:finish("#a79581",0,2.80,.91,.05,.57)
};

function pane(model,x,z,width,mat) {
  // The two sides of every translucent paper leaf have the same wooden muntins.
  box(model,"deepElm",x,1.84,z,.105,1.78,width);
  box(model,mat,x,1.84,z,.114,1.61,width-.13);
  for(const side of [-1,1]){
    const plane=x+side*.063;
    for(const offset of [-.25,0,.25])box(model,"oiledElm",plane,1.83,z+offset*width,.025,1.60,.027);
    for(const y of [1.20,2.15,2.49])box(model,"oiledElm",plane,y,z,.025,.034,width-.12);
  }
}

export function eastScreens(hall,wall) {
  const {x,z,w,d,h}=wall,spacing=d/4,edge=x+w/2;
  box(hall,"plasterWarm",x,.49,z,w,.98,d);
  box(hall,"oiledElm",x,.91,z,w+.17,.15,d+.08);
  box(hall,"deepElm",x,3.28,z,w+.10,h-2.91,d);
  box(hall,"oiledElm",x,2.85,z,w+.17,.18,d+.08);
  for(let i=0;i<=4;i++) {
    const post=z-d/2+i*spacing;
    box(hall,"deepElm",x,1.83,post,w+.16,3.62,.19);
    box(hall,"timber",edge+.086,1.87,post,.036,2.98,.105);
  }
  for(let i=0;i<4;i++) {
    const center=z-d/2+(i+.5)*spacing,bay=spacing-.22,leaf=bay/2;
    const open=i===1||i===3;
    // Some leaves slide along an inner track. A rail and sill bound the opening.
    pane(hall,x+.09,center-leaf/2,leaf+.03,i%2?"newPaper":"screenPaper");
    pane(hall,x-.11,center+(open?-.17:.5)*leaf,leaf+.03,"screenPaper");
    box(hall,"deepElm",edge+.028,1.05,center,.10,.12,bay);
    for(const sign of [-1,1]) {
      const side=x+sign*(w/2+.065);
      box(hall,"unbleached",side,3.17,center,.032,.38,bay-.18);
      for(let j=0;j<6;j++)box(hall,"deepElm",side+sign*.034,3.17,center+(j-2.5)*.39,.045,.40,.043);
    }
    if(!open)continue;
    // A propped awning shades the recess without occupying the footpath below.
    const z0=center-bay*.48,z1=center+bay*.48;
    const at=(u,v)=>[edge+.03+u*.83,3.18-u*.38,v];
    for(let j=0;j<6;j++) {
      const a=z0+(z1-z0)*j/6,b=z0+(z1-z0)*(j+1)/6;
      const lower=t=>{const point=at(1,t);point[1]+=.055*Math.abs(j-2.5)/2.5;return point;};
      face(hall,j%3===1?"paleDye":"dyed",[at(0,a),at(0,b),lower(b),lower(a)]);
      strut(hall,"timber",at(.03,a),lower(a),.029);
    }
    box(hall,"jadeEdge",edge+.86,2.77,center,.08,.09,z1-z0);
    for(const end of [z0+.10,z1-.10])strut(hall,"oiledElm",[edge+.04,2.40,end],at(.94,end),.068);
  }
  for(let j=0;j<18;j++){
    const along=z-d/2+.30+j*.64;
    strut(hall,"oiledElm",[edge,3.56,along],[edge+.60,3.70,along],.105,.105);
  }
}

// Divide each stone face into small light samples. The roof and columns then shade
// the paving through the renderer's existing sun-visibility lookup.
function slab(model,mat,left,right,near,far,y,step=.40) {
  const cols=Math.ceil((right-left)/step),rows=Math.ceil((far-near)/step);
  const offset=model.vertices.length;
  for(let k=0;k<=rows;k++)for(let i=0;i<=cols;i++)
    model.vertices.push([left+(right-left)*i/cols,y,near+(far-near)*k/rows]);
  for(let k=0;k<rows;k++)for(let i=0;i<cols;i++){
    const a=offset+k*(cols+1)+i;
    model.faces.push({material:mat,indices:[a,a+cols+1,a+cols+2,a+1]});
  }
}

function paving(model,left,right,near,far,y,width,depth) {
  for(let j=0;near+j*depth<far-.04;j++) {
    const z=near+j*depth, start=left-(j%2)*width*.5;
    for(let i=0;start+i*width<right-.04;i++) {
      const l=Math.max(left,start+i*width),r=Math.min(right,start+(i+1)*width);
      if(r-l<.05)continue;
      slab(model,(i+2*j)%4===0?"stoneB":"stoneA",l+.013,r-.013,z+.013,Math.min(far,z+depth)-.013,y);
    }
  }
}

function terraceCoping(model) {
  for(const x of [8.2,14.8])for(let i=0;i<9;i++) {
    const z=-5.50+(i+.5)*13/9;
    box(model,i%3?"stoneB":"weathered",x,3.709,z,.53,.064,13/9-.028);
    box(model,"stoneA",x,3.666,z,.56,.038,13/9-.048);
    // The small drip notch casts a continuous shadow below the capstone.
    box(model,"joint",x,3.618,z,.458,.030,13/9-.042);
  }
}

export function gateColumn(model,x,z) {
  // Facets follow the round lacquered post. Its base stays on the existing stone foot.
  const profile=[[.80,.32],[1.04,.35],[2.74,.36],[4.54,.31]];
  const point=([y,r],i)=>[x+r*Math.cos(i*Math.PI/8),y,z+r*Math.sin(i*Math.PI/8)];
  for(let k=1;k<profile.length;k++)for(let i=0;i<16;i++)
    face(model,"paintedPost",[point(profile[k-1],i),point(profile[k],i),point(profile[k],i+1),point(profile[k-1],i+1)]);
}

function gateTimbers(model) {
  // Paired posts support short stacked bracket arms on each side of the opening.
  for(const x of [-4.8,4.8])for(const z of [17.28,18.72]) {
    box(model,"weathered",x,.85,z,.89,.16,.89);
    box(model,"deepElm",x,1.03,z,.74,.19,.74);
    for(const y of [3.41,3.84]) {
      box(model,"mutedBlue",x,y,z,.82,.115,.83);
      box(model,"ochre",x,y+.071,z,.84,.031,.85);
    }
    for(const side of [-1,1]) {
      strut(model,"redEarth",[x+side*.27,3.51,z],[x+side*.79,4.11,z],.20,.23);
      box(model,"mutedBlue",x+side*.66,4.10,z,.55,.15,.38);
      box(model,"jadeEdge",x+side*.82,4.21,z,.46,.075,.43);
    }
  }
  for(const [y,w,front,back] of [[4.45,11.8,15.50,20.50],[6.29,8.15,16.25,19.75]]) {
    for (const z of [front,back]) {
      const side=z===front?-1:1;
      const plaque=y===4.45 && side===-1;
      const gap=plaque?2.28:0;
      for(const dir of [-1,1]) {
        const length=(w-gap)/2,mid=dir*(gap+length)/2;
        box(model,"deepElm",mid,y+.01,z,length,.14,.22);
        box(model,"jadeEdge",mid,y+.11,z+side*.055,length,.063,.14);
      }
      for(let i=0;i<Math.floor(w/.50);i++) {
        const x=-w/2+.32+i*.5;
        if(plaque && Math.abs(x)<1.19)continue;
        box(model,"mutedBlue",x,y+.37,z,.24,.18,.33);
        box(model,"ochre",x,y+.38,z+side*.172,.11,.057,.035);
      }
    }
  }
  for(let i=0;i<9;i++) {
    const x=-4.8+i*1.2;
    for(const z of [16.89,19.11])box(model,"soffitGreen",x,4.299,z,1.08,.075,1.98);
    box(model,"deepElm",x-.56,4.272,18,.10,.115,4.33);
  }
  box(model,"oiledElm",0,4.259,18,10.78,.14,.14);
  for(const z of [16.54,19.46]) {
    const side=z<18?-1:1;
    for(let i=-3;i<=3;i++) {
      const x=i*.92;
      box(model,"deepElm",x,6.15,z,.81,.66,.13);
      box(model,"redEarth",x,6.13,z+side*.075,.65,.48,.045);
      for(const p of [-.19,.19])box(model,"mutedBlue",x+p,6.13,z+side*.109,.043,.43,.045);
    }
  }
}

function doorReveal(model,center,z,width,side) {
  for(const sign of [-1,1]) {
    const x=center+sign*(width/2+.06);
    box(model,"deepElm",x,1.56,z,.16,3.11,.58);
    box(model,"oiledElm",x+sign*.044,1.75,z+side*.32,.11,2.55,.095);
    box(model,"weathered",x,.22,z,.26,.44,.67);
  }
  box(model,"oiledElm",center,3.05,z+side*.09,width+.38,.14,.42);
  box(model,"deepElm",center,3.15,z+side*.36,width+.51,.10,.12);
}

function rolledSheet(model,x,y,z,length,radius) {
  const ring=(side,i,r)=>[x+side*length/2,y+r*Math.sin(i*Math.PI/6),z+r*Math.cos(i*Math.PI/6)];
  for(let i=0;i<12;i++) {
    face(model,"fibre",[ring(-1,i,radius),ring(-1,i+1,radius),ring(1,i+1,radius),ring(1,i,radius)]);
    for(const side of [-1,1]) {
      const rim=[ring(side,i,radius),ring(side,i+1,radius),ring(side,i+1,radius*.32),ring(side,i,radius*.32)];
      face(model,"unbleached",side===1?rim.reverse():rim);
    }
  }
}

function dryingBench(model) {
  // The shelf and paper rolls sit within the clearance of the existing wall.
  box(model,"oiledElm",-5.82,.86,6.61,3.13,.084,.34);
  for(const x of [-7.04,-4.58])strut(model,"deepElm",[x,.60,6.71],[x,.83,6.47],.069);
  rolledSheet(model,-6.25,1.01,6.53,1.54,.11);
  rolledSheet(model,-5.92,1.15,6.57,1.20,.078);
  for(let i=0;i<4;i++)box(model,i%2?"newPaper":"unbleached",-4.80+i*.011,.91+i*.027,6.53,.67,.026,.27);
}

function hallFloor(model) {
  // Butt joints stagger between courses. The exposed cut ends lead across the
  // boards toward the courtyard, whose opening admits the strongest light.
  const l=-7.76,r=.72,z0=-4.01,z1=6.90;
  for(let row=0;z0+row*.48<z1-.025;row++) {
    const near=z0+row*.48,far=Math.min(z1,near+.48);
    const start=l-(row%3)*.73;
    for(let col=0;start+col*2.68<r-.05;col++) {
      const left=Math.max(l,start+col*2.68),right=Math.min(r,start+(col+1)*2.68);
      const center=(left+right)/2;
      const light=near>5.25 && center> -3.75 && center<.12;
      slab(model,light?"floorLight":(col+row)%3===0?"floorHoney":"floorElm",
        left+.012,right-.012,near+.009,far-.009,.056,.35);
      if(right-left>.55 && row%3===1)box(model,"deepElm",left+.09,.058,near+.11,.025,.007,.025);
    }
  }
}

export function finishPassage(terrace,gate,hall) {
  terraceCoping(terrace);
  gateTimbers(gate);
  paving(gate,-7.1,7.1,11.25,21.75,.033,1.57,.88);
  paving(hall,-4.0,.24,6.92,9.35,.063,1.18,.61);
  paving(hall,-5.55,-1.45,-7.0,-4.17,.049,1.17,.61);
  doorReveal(hall,-3.5,-4,3.90,-1);
  doorReveal(hall,-1.9,7,3.80,1);
  dryingBench(hall);
  hallFloor(hall);
  // Light catches the edge of a worn brass sill between dry boards and stone.
  for(const [x,z,width] of [[-3.50,-4.13,3.87],[-1.9,6.90,3.77]]) {
    box(hall,"oiledElm",x,.041,z,width,.077,.23);
    box(hall,"bronze",x,.083,z+.069,width-.07,.014,.027);
  }
}
