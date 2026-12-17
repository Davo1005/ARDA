import {box, face, instance, mesh, solid, strut} from "../../depot/geometry.js";
import {paintLetters} from "../lisbon/painted-letters.js";

import {buildMosaicBench, buildMosaicPetal, mosaicBenchMaterials} from "./mosaic-bench.js";

const palette={
  setterMortar:"#806857",setterBrick:"#ac765a",setterPaleBrick:"#bd8c73",setterOxide:"#8b594b",
  setterPlaster:"#cfb99c",setterScreed:"#ab9581",setterSlip:"#bfa68b",setterJoint:"#887d70",
  setterPine:"#897362",setterIron:"#525d5c",setterGutter:"#767567",setterPan:"#946757",
  setterTile:"#ac7963",setterSky:"#a8c3bd",setterFrame:"#c3b6a5",setterInk:"#3d6270",
  setterGold:"#ccaa65",setterLetter:"#efdbaf"
};
export const mosaicWorkshopMaterials=Object.fromEntries(Object.entries(palette).map(([id,color])=>[id,{color}]));

function workshopWall(m,wall){
  const alongX=wall.w>wall.d,span=alongX?wall.w:wall.d,thick=alongX?wall.d:wall.w;
  const course=(finish,u,y,w,h,d)=>box(m,finish,
    wall.x+(alongX?u:0),y,wall.z+(alongX?0:u),alongX?w:d,h,alongX?d:w);
  course("setterPlaster",0,wall.h/2,span,wall.h,thick);
  for(let row=0;row<4;row++){
    const brick=.54,shift=(row%2)*brick/2;
    for(let u=-span/2-brick+shift;u<span/2;u+=brick){
      const a=Math.max(u,-span/2)+.004,b=Math.min(u+brick,span/2)-.004;
      if(b-a<.012)continue;
      course(row===2?"setterPaleBrick":row%2?"setterBrick":"setterOxide",(a+b)/2,.097+row*.195,b-a,.185,thick+.008);
    }
  }
  course("setterMortar",0,.808,span,.045,thick+.018);
  course("setterGold",0,.847,span,.020,thick+.02);
  course("setterPine",0,wall.h-.076,span,.15,thick+.026);
}

function door(m,opening,height){
  const acrossX=opening.axis==="x",w=opening.width;
  const point=(u,y,offset=0)=>acrossX?[opening.x+u,y,opening.z+offset]:[opening.x+offset,y,opening.z+u];
  const beam=(finish,u,y,v,length,h,thick)=>box(m,finish,...point(u,y,v),acrossX?length:thick,h,acrossX?thick:length);
  beam("setterPaleBrick",0,(opening.height+height)/2,0,w,height-opening.height,.24);
  beam("setterIron",0,opening.height+.034,0,w+.33,.068,.275);
  for(const side of [-1,1]){
    for(let i=0;i<10;i++)beam(i%2?"setterBrick":"setterPaleBrick",side*(w/2+.081),.123+i*.252,0,.154,.236,.268);
  }
  // The plate sits on the wall at shoulder height on each side of the door.
  for(const outside of [true,false]){
    const sign=outside?-1:1,mid=acrossX?1.70:-1.68;
    beam("setterGold",mid,1.58,sign*.140,1.07,.345,.028);
    beam("setterInk",mid,1.58,sign*.160,1.018,.303,.014);
    const writing=mesh("letters");
    paintLetters(writing,outside?"MOSAIC":acrossX?"ARCADE":"GLAZE",0,1.510,0,.139,"setterLetter");
    const right=acrossX?-sign:sign;
    for(const panel of writing.faces)face(m,panel.material,panel.indices.map(i=>{
      const [u,y]=writing.vertices[i];return point(mid+right*u,y,sign*.172);
    }));
  }
}

function roof(m,l,r,s,n,eaves,ridge){
  const mid=(l+r)/2,angle=(ridge-eaves)/(mid-l),y=x=>ridge-Math.abs(x-mid)*angle;
  const slab=(finish,a,b,z0,z1,top,depth)=>{
    const row=[a,b].map(x=>[x,y(x)+top]);
    const [left,right]=row;
    solid(m,finish,[
      [a,left[1]-depth,z0],[b,right[1]-depth,z0],[b,right[1],z0],[a,left[1],z0],
      [a,left[1]-depth,z1],[b,right[1]-depth,z1],[b,right[1],z1],[a,left[1],z1]]);
  };
  const startZ=s-.23,endZ=n+.23;
  for(const [a,b,finish] of [[l-.24,l+.92,"setterTile"],[l+.92,l+1.67,"setterSky"],[l+1.67,mid,"setterTile"],[mid,r+.24,"setterPan"]]){
    slab(finish,a,b,startZ,endZ,.036,.092);
    for(let z=s+.36;z<n;z+=.76)slab(finish==="setterSky"?"setterFrame":"setterBrick",a,b,z-.025,z+.025,.060,.027);
  }
  box(m,"setterOxide",mid,ridge+.043,(s+n)/2,.20,.136,endZ-startZ+.075);
  for(const x of [l-.22,r+.22])box(m,"setterGutter",x,y(x)-.038,(s+n)/2,.104,.085,endZ-startZ);
  for(const z of [s,n]){
    const outer=z+(z===s?-.121:.121),inner=z+(z===s?.121:-.121);
    for(const plane of [outer,inner]){
      const triangle=[[l,eaves,plane],[r,eaves,plane],[mid,ridge,plane]];
      face(m,"setterPlaster",plane<z?triangle.reverse():triangle);
    }
    for(const x of [l,r])strut(m,"setterPine",[x,eaves-.02,inner],[mid,ridge-.072,inner],.094,.085);
  }
  for(let z=s+.88;z<n-.26;z+=1.59){
    box(m,"setterPine",mid,eaves-.025,z,r-l,.110,.082);
    for(const x of [l+.07,r-.07])strut(m,"setterPine",[x,eaves+.02,z],[mid,ridge-.078,z],.081,.086);
    strut(m,"setterIron",[mid,eaves+.008,z],[mid,ridge-.092,z],.030,.031);
  }
}

// Three glazed chips form each waymark. Their cut tips point toward the next plate.
function routeTiles(m,west,south){
  function mark(x,z,y,directionX,directionZ){
    const length=Math.hypot(directionX,directionZ),ux=directionX/length,uz=directionZ/length;
    const project=(u,v)=>[x+u*uz+v*ux,y,z-u*ux+v*uz];
    for(const side of [-1,1]){
      const a=.27*side;
      const shard=[project(0,-.04),project(a,-.20),project(a,-.055),project(0,.103)];
      face(m,"setterInk",side>0?shard.reverse():shard);
    }
    face(m,"setterGold",[project(-.13,.067),project(0,.226),project(.13,.067),project(0,-.008)]);
  }
  mark(19.46,22.28,-.007,west.x-19.46,west.z-22.28);
  mark(21.30,22.18,-.033,west.x-21.30,west.z-22.18);
  mark(12.51,15.18,.026,1,0);
  mark(19.43,15.22,-.033,south.x-19.43,south.z-15.22);
  mark(south.x,south.z-1.28,-.032,0,1);
}

function buildMosaicWorkshop(walls,west,south){
  const eastWall=walls.find(b=>b.id==="mosaic-east-wall"),northWall=walls.find(b=>b.id==="mosaic-north-wall");
  const m=mesh("kiln-mosaic-workshop");
  const l=west.x,r=eastWall.x,s=south.z,n=northWall.z;
  const eaves=eastWall.h,ridge=eaves+.98;
  const floorHeight=-.005;
  box(m,"setterScreed",(l+r)/2,floorHeight-.026,(s+n)/2,r-l,.052,n-s);
  for(let z=s+.36;z<n;z+=.74)box(m,"setterJoint",(l+r)/2,floorHeight+.002,z,r-l,.004,.019);
  for(let row=0;row<9;row++)for(let x=l+.83+(row%2)*.52;x<r-.18;x+=1.49){
    box(m,"setterJoint",x,floorHeight+.003,s+.735+row*.74,.018,.004,.715);
  }
  for(const wall of walls)workshopWall(m,wall);
  for(const opening of [west,south])door(m,opening,eaves);
  for(const [x,z,w,d] of [[l-.46,west.z,.93,west.width],[south.x,s-.46,south.width,.93]])
    box(m,"setterSlip",x,-.012,z,w,.028,d);
  roof(m,l,r,s,n,eaves,ridge);
  routeTiles(m,west,south);
  return m;
}

export function withMosaicWorkshop(scene,plan){
  if(!plan.rooms?.some(r=>r.id==="mosaic-setters-workshop"))return scene;
  const wallIds=["mosaic-glaze-south","mosaic-glaze-north","mosaic-arcade-west","mosaic-arcade-east","mosaic-east-wall","mosaic-north-wall"];
  const walls=wallIds.map(id=>plan.blocks.find(b=>b.id===id&&b.kind==="mosaic-wall"));
  const west=plan.doors?.find(d=>d.id==="mosaic-glaze-door"),south=plan.doors?.find(d=>d.id==="mosaic-arcade-door");
  const counter=plan.blocks.find(b=>b.id==="mosaic-setting-counter");
  if(!counter||!west||!south||walls.some(w=>!w))return scene;

  const shell=buildMosaicWorkshop(walls,west,south);
  const bench=buildMosaicBench(counter),petals=[buildMosaicPetal(counter,1),buildMosaicPetal(counter,2)];
  function decorate(base){
    const materials={...base.materials,...mosaicWorkshopMaterials,...mosaicBenchMaterials};
    const instances=[...base.instances,...[shell,bench,petals[0]].map(m=>instance(m.id,0,0,0))];
    const explorePlace=base.explorePlace&&{...base.explorePlace,arrivalClue:
      base.explorePlace.arrivalClue+" Follow the blue-and-honey tiles east from the fired samples to the MOSAIC door."};
    function mosaicPetalScene(position){
      if(position!==1&&position!==2)throw new RangeError("Choose the loose or fitted petal.");
      return editions[position-1];
    }
    const editions=petals.map(petal=>({...base,materials,instances,
      meshes:[...base.meshes,shell,bench,petal],explorePlace,mosaicPetalScene}));
    if(base.prepareBackground){
      let prepared;
      editions.forEach((edition,i)=>{
        edition.prepareBackground=async()=>{
          prepared??=Promise.resolve(base.prepareBackground()).then(next=>next===base?editions:decorate(next));
          return (await prepared)[i];
        };
      });
    }
    return editions;
  }
  return decorate(scene)[0];
}
