import {box,face,mesh,strut} from "../../depot/geometry.js";

const beds=["silt","milk","rose","rust","amber","clear","chalk"];
const bedColours=["#aa9586","#e6dbca","#d4ae9e","#a84d3c","#c68c69","#c7c2af","#e9dfc9"];
const tones={
  coreIron:"#495650",coreSlate:"#616863",coreBrass:"#b29664",coreBright:"#ddc28f",coreCard:"#e6dcc4",
  corePaper:"#dcd3b7",coreMat:"#7f8277",coreShadow:"#a8a698",coreFacet:"#d1d2c0",coreFlash:"#f5e9d3",
  coreDull:"#b7ac9c",coreInk:"#505652",coreRoseInk:"#964d3c",corePeg:"#77786c"
};
export const coreExhibitMaterials=Object.fromEntries(Object.entries(tones).map(([key,color])=>[key,{color}]));
for(let i=0;i<beds.length;i++){
  coreExhibitMaterials["sample-"+beds[i]]={color:bedColours[i]};
  coreExhibitMaterials["section-"+beds[i]]={color:bedColours[i]};
}
for(const band of ["sample-milk","sample-clear","sample-chalk"])
  coreExhibitMaterials[band].surface={kind:"glass",metres:.45,strength:.041,roughness:.62,specular:.11};

const centers=[3.5,6.6,9.7],radius=.315,base=.658,height=1.32,coreZ=22.9;
const sectionX=x=>(x-2.5)/8.2;
function boundary(t,level){
  const seam=.57-.22*Math.cos(1.45*Math.PI*t)+.065*Math.sin(3*Math.PI*t);
  return [0,.095+.018*Math.sin(t*8),seam*.51,seam-.034,seam+.032,
    seam+.073,seam+(1-seam)*.52,1][level];
}

function marks(m,x,y,z,count,scale,mat){
  for(let i=0;i<count;i++)box(m,mat,x+(i-(count-1)/2)*scale*1.19,y,z,scale*.46,scale*2.77,.007);
}

// Each cut is two nested, square-bottomed steps following cubic cleavage.
// The cut stays inside its original bed even on the dipping third specimen.
function cleavages(x,number){
  const pits=[];
  for(const [i,[offset,level,frac,nominal]] of [
    [-.223,6,.52,.062],[-.075,6,.35,.083],[.117,6,.61,.072],[.227,6,.18,.040],
    [-.165,5,.40,.065],[.085,5,.30,.050],[.197,1,.62,.042],[-.035,1,.38,.047]
  ].entries()){
    const cx=x+offset+.009*Math.sin(number+i),t=sectionX(cx);
    const low=base+height*boundary(t,level),high=base+height*boundary(t,level+1);
    const half=Math.min(nominal,(high-low)*.38)/2;
    const y=low+half+.008+Math.max(0,high-low-2*half-.016)*frac;
    pits.push({l:cx-half,r:cx+half,b:y-half,t:y+half,from:0,to:.011,level});
    const size=half*(i%2?1.00:1.18),l=cx-half+.006,b=y-half+.007;
    pits.push({l,r:l+size,b,t:b+size,from:.011,to:.024,level});
  }
  return pits;
}

// Sample the bed boundaries at the exact same horizontal coordinates on
// the sawn face, round edge and survey sheet. Each diagram marker is a knot.
function samplingKnots(){
  const xs=Array.from({length:53},(_,i)=>2.5+8.2*i/52);
  centers.forEach(x=>{
    xs.push(x);
    for(let j=0;j<=16;j++)xs.push(x+radius*Math.cos(Math.PI*j/16));
  });
  return [...new Set(xs.map(x=>Math.round(x*1e9)/1e9))].sort((a,b)=>a-b);
}

function mount(m,x,number){
  box(m,"coreIron",x,.063,coreZ,.984,.126,.853);
  box(m,"coreSlate",x,.288,coreZ,.929,.324,.782);
  box(m,"coreBrass",x,.457,coreZ,.926,.014,.778);
  box(m,"coreMat",x,.518,coreZ,.867,.107,.723);
  box(m,"coreIron",x,.596,coreZ,.779,.049,.680);
  box(m,"coreMat",x,.639,coreZ+.072,.722,.038,.539);
  box(m,"coreInk",x,.308,coreZ-.401,.558,.177,.024);
  marks(m,x,.310,coreZ-.418,number,.048,"coreBright");
  for(const side of [-1,1]){
    box(m,"corePeg",x+side*.234,.307,coreZ-.416,.019,.021,.008);
    const xx=x+side*.321;
    box(m,"coreIron",xx,.685,coreZ+.017,.028,.106,.087);
    box(m,"coreBrass",xx-side*.006,.732,coreZ+.020,.027,.018,.076);
  }
  // Slim steel rule beside the rock, with a brass index at its marker bed.
  const xx=x+.434,z=coreZ+.086;
  box(m,"coreIron",xx,1.226,z,.072,1.548,.049);
  for(let i=0;i<=12;i++)box(m,i%3?"coreCard":"coreBright",xx-.013,base+i*height/12,z-.027,i%3?.023:.042,.009,.006);
  const t=sectionX(x),marker=base+height*(boundary(t,3)+boundary(t,4))/2;
  face(m,"coreBright",[[xx-.031,marker+.020,z-.034],[xx-.079,marker,z-.034],[xx-.031,marker-.020,z-.034]]);
}

function cutWalls(m,p){
  const z0=coreZ+p.from,z1=coreZ+p.to;
  face(m,"coreFlash",[[p.l,p.b,z0],[p.l,p.b,z1],[p.l,p.t,z1],[p.l,p.t,z0]]);
  face(m,"coreShadow",[[p.r,p.b,z0],[p.r,p.t,z0],[p.r,p.t,z1],[p.r,p.b,z1]]);
  face(m,"coreFacet",[[p.l,p.b,z0],[p.r,p.b,z0],[p.r,p.b,z1],[p.l,p.b,z1]]);
  face(m,"coreShadow",[[p.l,p.t,z0],[p.l,p.t,z1],[p.r,p.t,z1],[p.r,p.t,z0]]);
}

function core(m,patch,cx,number,pits,knots){
  mount(m,cx,number);
  const xs=knots.filter(x=>x>=cx-radius-1e-8&&x<=cx+radius+1e-8);
  const curve=x=>coreZ+Math.sqrt(Math.max(0,radius**2-(x-cx)**2));
  const y=(x,k)=>base+height*boundary(sectionX(x),k);
  for(let i=1;i<xs.length;i++){
    const a=xs[i-1],b=xs[i],za=curve(a),zb=curve(b);
    for(let layer=0;layer<beds.length;layer++){
      const mat="sample-"+beds[layer],al=y(a,layer),bl=y(b,layer),at=y(a,layer+1),bt=y(b,layer+1);
      patch(mat,[[a,al,za],[b,bl,zb],[b,bt,zb],[a,at,za]]);
      const relevant=pits.filter(p=>p.level===layer&&p.r>a&&p.l<b);
      const breaks=[a,...new Set(relevant.flatMap(p=>[p.l,p.r]).filter(u=>u>a&&u<b)),b].sort((l,r)=>l-r);
      const interp=(left,right,u)=>left+(right-left)*(u-a)/(b-a);
      for(let q=1;q<breaks.length;q++){
        const l=breaks[q-1],r=breaks[q],mid=(l+r)/2;
        const active=relevant.filter(p=>mid>p.l&&mid<p.r);
        const cuts=[...new Set(active.flatMap(p=>[p.b,p.t]))].sort((v,w)=>v-w);
        const left=[interp(al,bl,l),...cuts,interp(at,bt,l)],right=[interp(al,bl,r),...cuts,interp(at,bt,r)];
        for(let j=1;j<left.length;j++){
          const ym=(left[j-1]+left[j]+right[j-1]+right[j])/4;
          const depth=active.reduce((h,p)=>p.b<ym&&ym<p.t?Math.max(h,p.to):h,0);
          const z=coreZ+depth;
          patch(depth>.012?"coreFlash":depth?"coreFacet":mat,[[l,left[j-1],z],[l,left[j],z],[r,right[j],z],[r,right[j-1],z]]);
        }
      }
    }
  }
  // A cap uses the very same outside vertices as the wrapping beds.
  for(const yy of [base,base+height]){
    const rim=xs.map(x=>[x,yy,curve(x)]),middle=[cx,yy,coreZ+.13];
    for(let i=0;i<rim.length;i++){
      const a=rim[i],b=rim[(i+1)%rim.length];
      patch("coreCard",yy===base?[middle,a,b]:[middle,b,a]);
    }
  }
  for(const p of pits)cutWalls(m,p);
  for(const [dx,dz,w,d,h] of [[-.119,.137,.073,.067,.014],[-.101,.139,.037,.038,.027],
      [.162,.104,.046,.054,.012],[.035,.217,.088,.054,.014]]){
    box(m,h>.020?"coreFlash":"coreFacet",cx+dx,base+height+h/2,coreZ+dz,w,h,d);
  }
}

function chart(m,patch,knots){
  const x=6.6,z=26.8,w=4.70,h=1.29,foot=.855,front=z-.132;
  for(const sign of [-1,1]){
    const xx=x+sign*2.398;
    box(m,"coreSlate",xx,1.234,z,.151,2.468,.267);
    box(m,"coreIron",xx,.073,z,.350,.146,.497);
    strut(m,"coreSlate",[xx,.127,z+.189],[xx,.571,z+.021],.073);
  }
  box(m,"coreSlate",x,1.502,z,5.26,1.883,.184);
  box(m,"corePaper",x,1.489,z-.102,5.114,1.737,.035);
  box(m,"coreBrass",x,2.445,z-.035,5.258,.042,.148);
  const at=(v,k)=>[x+(sectionX(v)-.5)*w,foot+h*boundary(sectionX(v),k),front];
  for(let i=1;i<knots.length;i++)for(let k=0;k<beds.length;k++)
    patch("section-"+beds[k],[at(knots[i-1],k),at(knots[i-1],k+1),at(knots[i],k+1),at(knots[i],k)]);
  for(const [i,sx] of centers.entries()){
    const t=sectionX(sx),xx=x+(t-.5)*w,marker=foot+h*(boundary(t,3)+boundary(t,4))/2;
    for(let j=0;j<12;j++)box(m,"coreInk",xx,foot+.041+j*.109,front-.003,.010,.048,.005);
    face(m,"coreBright",[[xx-.043,marker,front-.011],[xx,marker+.027,front-.011],[xx+.043,marker,front-.011],[xx,marker-.027,front-.011]]);
    box(m,"coreInk",xx,.732,front-.005,.383,.142,.012);
    marks(m,xx,.735,front-.017,i+1,.040,"coreBright");
  }
  for(let i=0;i<=12;i++)box(m,"coreInk",x-w/2-.084,foot+h*i/12,front-.003,i%3?.053:.105,.009,.006);
  for(const s of [-1,1]){
    const xx=x+s*2.510;
    for(const yy of [.683,2.297])box(m,"coreBrass",xx,yy,front-.003,.031,.031,.009);
  }
}

export function buildCoreExhibits(){
  const m=mesh("salt-archive-core-exhibits"),indices=new Map();
  const index=p=>{
    const key=p.map(n=>Math.round(n*1e9)).join("/");
    if(!indices.has(key)){indices.set(key,m.vertices.length);m.vertices.push(p);}
    return indices.get(key);
  };
  const patch=(material,points)=>m.faces.push({material,indices:points.map(index)});
  const cuts=centers.map((x,i)=>cleavages(x,i+1)),knots=samplingKnots();
  centers.forEach((cx,i)=>core(m,patch,cx,i+1,cuts[i],knots));
  chart(m,patch,knots);
  return m;
}
