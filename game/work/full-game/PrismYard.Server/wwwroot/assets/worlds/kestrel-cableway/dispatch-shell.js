import {box, face, mesh, strut} from "../../depot/geometry.js";

const finishes = {
  dispatchStone: "#8b8271", dispatchMortar: "#746f63", dispatchJamb: "#b3a68c",
  dispatchPine: "#b9a078", dispatchWeatherboard: "#80908a", dispatchFloor: "#ac9d86",
  dispatchGlass: "#93aba8", dispatchGlassSky: "#acc2bd", dispatchTrim: "#465b56",
  dispatchIron: "#4d5650", dispatchRoof: "#707e79", dispatchLip: "#adb2a0",
  dispatchEnamel: "#314f51", dispatchLetter: "#f3dfb1", dispatchOxide: "#995c47"
};
export const dispatchShellMaterials = Object.fromEntries(
  Object.entries(finishes).map(([name,color])=>[name,{color}])
);

const glyphs = {
  A:["010","101","111","101","101"], C:["011","100","100","100","011"],
  D:["110","101","101","101","110"], E:["111","100","110","100","111"],
  H:["101","101","111","101","101"], I:["111","010","010","010","111"],
  L:["100","100","100","100","111"], N:["1001","1101","1011","1001","1001"],
  P:["110","101","110","100","100"], R:["110","101","110","101","101"],
  S:["011","100","010","001","110"], T:["111","010","010","010","010"],
  W:["10001","10001","10101","10101","01010"]
};

export function enamelSign(model, at, label) {
  const tile=.028, advance=(ch)=>glyphs[ch][0].length+1;
  const len=[...label].reduce((acc,ch)=>acc+advance(ch),-1)*tile;
  const rect=(material,left,right,low,high,t)=>face(model,material,[
    at(left,low,t),at(left,high,t),at(right,high,t),at(right,low,t)
  ]);
  rect("dispatchTrim",-.67,.67,-.171,.171,.005);
  rect("dispatchLip",-.65,.65,-.151,.151,.009);
  rect("dispatchEnamel",-.63,.63,-.130,.130,.012);
  let x=-len/2;
  for (const ch of label) {
    glyphs[ch].forEach((row,r)=>{
      for(let i=0;i<row.length;i++)if(row[i]==="1"){
        rect("dispatchLetter",x+i*tile,x+(i+1)*tile,.07-(r+1)*tile,.07-r*tile,.017);
      }
    });
    x+=advance(ch)*tile;
  }
  for (const end of [-.59,.59])rect("dispatchLip",end-.019,end+.019,-.019,.019,.016);
}

function shellWall(model,wall) {
  const alongX=wall.w>wall.d, span=alongX?wall.w:wall.d;
  const piece=(mat,offset,y,length,height,depth)=>box(model,mat,
    wall.x+(alongX?offset:0),y,wall.z+(alongX?0:offset),
    alongX?length:depth,height,alongX?depth:length);
  piece("dispatchStone",0,.36,span,.72,.24);
  piece("dispatchJamb",0,.706,span,.070,.269);
  const hasWindows=span>=1.70&&wall.id!=="dispatch-north-wall";
  if(hasWindows){
    piece("dispatchWeatherboard",0,.98,span,.55,.235);
    piece("dispatchTrim",0,1.285,span,.073,.25);
    piece("dispatchGlass",0,1.866,span,1.09,.168);
    piece("dispatchGlassSky",0,2.45,span,.074,.168);
    piece("dispatchTrim",0,2.16,span,.047,.225);
    const panels=Math.ceil(span/.95);
    for(let bay=0;bay<=panels;bay++){
      const u=(bay/panels-.5)*(span-.075);
      piece("dispatchTrim",u,1.889,.072,1.2,.234);
    }
    piece("dispatchPine",0,2.827,span,.69,.237);
  }else{
    piece("dispatchWeatherboard",0,1.945,span,2.46,.23);
    const courses=9;
    for(let i=1;i<courses;i++)piece("dispatchTrim",0,.713+i*.27,span,.014,.237);
  }
  piece("dispatchTrim",0,3.142,span,.08,.267);
}

function door(model,portal) {
  const carrier=portal.axis==="x", half=portal.width/2, jamb=.102;
  const at=(u,y,t)=>carrier?[portal.x+u,y,portal.z-t]:[portal.x-t,y,portal.z-u];
  const trim=(mat,u,y,width,height,depth)=>{
    const p=at(u,y,0);box(model,mat,...p,carrier?width:depth,height,carrier?depth:width);
  };
  for(const side of [-1,1]) {
    trim("dispatchJamb",side*(half+jamb/2),1.276,jamb,2.552,.283);
    trim("dispatchIron",side*(half+jamb/2+.011),.125,jamb+.02,.25,.294);
  }
  const min=portal.height;
  trim("dispatchPine",0,(3.18+min)/2,portal.width,3.18-min,.24);
  trim("dispatchIron",0,min+.067,portal.width+2*jamb,.134,.293);
  for(const out of [1,-1]){
    const label=out===1?"DISPATCH":carrier?"CARRIER":"WINCH";
    const glyphAt=(u,v,t)=>at(out*u,2.887+v,out*(.126+t));
    enamelSign(model,glyphAt,label);
    const side=carrier?half+.97:-half-1.03;
    const eyeSign=(u,v,t)=>at(side+out*u,1.53+v,out*(.145+t));
    enamelSign(model,eyeSign,label);
  }
}

function roof(model,l,r,s,n) {
  const ridge=(l+r)/2, rise=x=>3.24+.71*(1-Math.abs((x-ridge)/((r-l)/2)));
  for(const [a,b] of [[l,ridge],[ridge,r]]){
    const verts=(y)=>[[a,rise(a)+y,s],[a,rise(a)+y,n],[b,rise(b)+y,n],[b,rise(b)+y,s]];
    face(model,"dispatchPine",verts(-.064).reverse());
    face(model,"dispatchRoof",verts(.035));
    for(const z of [s,n]){
      const e=[[a,rise(a)-.065,z],[b,rise(b)-.065,z],[b,rise(b)+.035,z],[a,rise(a)+.035,z]];
      face(model,"dispatchLip",z===s?e.reverse():e);
    }
    for(let z=s+.16;z<n;z+=.72)strut(model,"dispatchLip",[a,rise(a)+.039,z],[b,rise(b)+.039,z],.028,.024);
  }
  for(const x of [l,r,ridge])box(model,"dispatchLip",x,rise(x), (s+n)/2,.075,.087,n-s);
  for(let z=s+.61;z<n-.32;z+=1.47){
    strut(model,"dispatchTrim",[l+.29,rise(l+.29)-.115,z],[ridge,rise(ridge)-.115,z],.076,.109);
    strut(model,"dispatchTrim",[ridge,rise(ridge)-.115,z],[r-.29,rise(r-.29)-.115,z],.076,.109);
  }
  for(const z of [s+.25,n-.25]) {
    const p=[[l+.25,3.171,z],[ridge,3.872,z],[r-.25,3.171,z]];
    face(model,"dispatchWeatherboard",p);face(model,"dispatchWeatherboard",[...p].reverse().map(v=>[v[0],v[1],v[2]+.025]));
    for(const side of [-1,1])strut(model,"dispatchPine",[ridge+side*.06,3.25,z],[ridge+side*1.95,3.53,z],.066);
  }
}

export function buildDispatchShell(walls,doors) {
  const model=mesh("kestrel-dispatch-office");
  const l=Math.min(...walls.map(b=>b.x-b.w/2)), r=Math.max(...walls.map(b=>b.x+b.w/2));
  const s=Math.min(...walls.map(b=>b.z-b.d/2)), n=Math.max(...walls.map(b=>b.z+b.d/2));
  const width=(r-l)/15;
  for(let i=0;i<15;i++)box(model,"dispatchFloor",l+(i+.5)*width,-.011,(s+n)/2,width-.009,.040,n-s);
  for(const wall of walls)shellWall(model,wall);
  for(const portal of doors)door(model,portal);
  roof(model,l-.23,r+.23,s-.23,n+.23);
  return model;
}
