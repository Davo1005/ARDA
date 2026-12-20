import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// The fish sellers sew a key into the carp's tail. Across the umbrella
// a snapped copper lead interrupts the checkpoint's red eye.
const ink="gillInk", sea="gillSea", foam="gillFoam", silk="gillSilk",
  fire="gillFire", wine="gillWine", gold="gillGold", sky="gillSky";
const dyes={
  [ink]:"#122337", [sea]:"#164957", [foam]:"#8de6cf", [silk]:"#fff2c2",
  [fire]:"#ff673d", [wine]:"#af3436", [gold]:"#ffc457", [sky]:"#297b83"
};

export const gillMaterials=Object.fromEntries(Object.entries(dyes).map(([name,color])=>[name,{color}]));

// Centimetres on two lengths of indigo canvas. Draw each side as a
// separate print, with the key always pointing towards the canopy.
function banner(m,door,side,fish) {
  const piece=mesh("");
  const {patch,rect,brace,disk}=panel(piece,q=>q,-1);
  const poly=(colour,d,...pts)=>patch(colour,pts.map(([a,b])=>[a,b,d]));
  const line=(c,d,w,...pts)=>{
    for(let i=1;i<pts.length;i++)brace(c,...pts[i-1],...pts[i],w,d);
  };
  rect(ink,0,0,0,49,46);
  rect(sea,0,1,1,46,40);
  rect(ink,0,2,2,42,34);
  rect(gold,0,20,3,45,.9);
  for(const u of [-20,-7,7,20])rect(silk,u,21.4,4,2.4,1.6);
  for(const u of [-19,0,19])poly(gold,3,[u-1.6,-19],[u,-17.5],[u+1.6,-19],[u,-20.5]);

  if(fish){
    disk(gold,-4,6,3,11,16);
    // The forked tail and head sit on opposite sides of the brass sun.
    poly(wine,5,[-9,1],[-19,9],[-17,1],[-12,-2]);
    poly(fire,6,[-9,1],[-19,-8],[-17,1],[-12,3]);
    poly(silk,7,[-13,1],[-5,8],[7,10],[15,7],[17,4],[9,0],[0,-3]);
    poly(fire,8,[-12,1],[-4,8],[6,10],[15,7],[12,5],[1,3]);
    poly(wine,9,[2,4],[9,9],[7,3]);
    poly(silk,10,[-5,7],[-10,12],[1,9]);
    poly(fire,10,[1,1],[-4,-5],[6,0]);
    disk(ink,12,6,11,1.55,8);
    disk(silk,12.4,6.4,12,.55,6);
    for(const u of [-6,-2,2])brace(gold,u,4,u+1.5,6,.85,11);
    disk(gold,-12,-6,9,3.6);
    disk(ink,-12,-6,10,1.7);
    rect(gold,-1,-6,9,17,1.8);
    for(const u of [3,6.6])rect(gold,u,-7.3,9,1.6,3.4);
  }else{
    // A scanner cut in half. Leave a strip of the original night cloth
    // between the severed pieces and turn both wire ends outwards.
    for(const s of [-1,1]){
      line(sky,3,1.7,[s*20,10],[s*15,10],[s*9,15],[s*5,15]);
      rect(gold,s*5,15,4,2,2);
      line(wine,4,1.8,[s*19,3],[s*12,3],[s*6,-5],[s*6,-9]);
      poly(fire,5,[s*18,3],[s*7,11],[0,11],[0,-5],[s*7,-5]);
      poly(ink,6,[s*13,3],[s*5,8],[0,8],[0,-2],[s*5,-2]);
    }
    disk(gold,0,3,7,5);
    disk(wine,0,3,8,2.8);
    line(ink,9,6,[-9,-9],[8,15]);
    line(foam,10,2,[-11,-8],[-6,-2],[-2,-2],[7,14]);
    line(silk,11,1.7,[9,14],[5,6],[8,5],[15,12]);
    rect(fire,15,12,12,2.4,2.4);
  }
  for(const u of [-14,0,14]){
    poly(sky,13,[u-7,-14],[u+1,-9],[u+7,-14]);
    line(foam,14,1.1,[u-7,-14],[u+1,-9],[u+7,-14]);
    poly(silk,15,[u-2,-11],[u+1,-9],[u+4,-11]);
  }

  const first=m.vertices.length;
  for(const [u,y,d] of piece.vertices){
    m.vertices.push([door.x+side*(.143+d*.0004),2.53+y*.01,
      door.z+side*((fish?-.72:.72)+u*.01)]);
  }
  for(const f of piece.faces)m.faces.push({...f,indices:f.indices.map(i=>first+i)});
}

export function fishGatePrint(door) {
  const m=mesh("tokyo-fish-gate-print");
  m.decoration=true;
  for(const side of [-1,1]){
    banner(m,door,side,true);
    banner(m,door,side,false);
  }
  return m;
}
