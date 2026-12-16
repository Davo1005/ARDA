import {box, face, mesh, strut} from "../../depot/geometry.js";

export const inspectionFittingsMaterials={
  logTar:{color:"#334442"},logEnamel:{color:"#596a61"},logSheet:{color:"#eedbb2"},logRule:{color:"#a59477"},
  logRed:{color:"#af4f3d"},logBrass:{color:"#c79c59"},logTin:{color:"#a3ada5"},
  logWire:{color:"#778780"},logGlint:{color:"#d4d0b7"},logRope:{color:"#a98255"},logFibre:{color:"#e3c38b"}
};
const tau=2*Math.PI;

// u runs right along the east wall when standing in the aisle. The mounting
// brackets and paper thickness project towards the visitor.
const wall=(u,y,out)=>[29.89-out,y,14.20-u];

function foldingSeat(m){
  const hingeX=29.64;
  for(const z of [13.64,14.76]){
    box(m,"logTar",hingeX,.506,z,.076,.408,.122);
    box(m,"logTin",hingeX-.016,.30,z,.095,.043,.157);
    box(m,"logEnamel",29.36,.638,z,.65,.057,.078);
    strut(m,"logEnamel",[hingeX-.044,.341,z],[29.132,.618,z],.038);
    strut(m,"logTin",[29.132,.618,z],[29.263,.552,z],.046);
    for(const [x,y] of [[hingeX-.032,.353],[29.13,.624],[29.265,.555]]){
      box(m,"logBrass",x,y,z-.046,.038,.035,.030);
    }
    box(m,"iron",29.62,.704,z,.121,.064,.17);
  }
  // Four rounded front edges remain individually readable above the folding arms.
  for(let i=0;i<4;i++){
    const x=29.087+i*.161;
    box(m,i===0?"agedOak":"heartwood",x,.686,14.20,.145,.073,1.54);
    box(m,"agedOak",x,.729,14.2,.143,.013,1.535);
    for(const z of [13.66,14.74])box(m,"iron",x,.737,z,.016,.006,.017);
  }
  // The fixed back slats fasten to the wall, above and behind the seat pan.
  for(const u of [-.55,.55])box(m,"iron",...wall(u,1.015,.047),.049,.54,.074);
  for(const y of [.995,1.162])box(m,"agedOak",...wall(0,y,.091),.07,.126,1.51);
  for(const u of [-.55,.55])for(const y of [.995,1.162])
    box(m,"logBrass",...wall(u,y,.132),.012,.026,.026);
}

function record(m){
  const P=(u,y,v)=>wall(u,y,v);
  const rect=(mat,u,y,w,h,d)=>face(m,mat,[P(u,y,d),P(u,y+h,d),P(u+w,y+h,d),P(u+w,y,d)]);
  const disk=(mat,u,y,r,d,n=16)=>face(m,mat,Array.from({length:n},(_,i)=>P(u+r*Math.cos(i*tau/n),y-r*Math.sin(i*tau/n),d)));
  const boxOn=(mat,u,y,w,h,d,depth)=>box(m,mat,...P(u,y,d),depth,h,w);
  boxOn("logEnamel",-.545,1.818,.914,1.04,.034,.059);
  boxOn("logTar",-.545,1.818,.853,.964,.066,.014);
  // The surrounding paper is cut around a one-piece punch grid. Pierced cells
  // have real openings through to the dark underlay.
  const left=-.939,right=-.153,low=1.387,high=2.259;
  const mx=-.790,my=1.655,cw=.096,ch=.094,nx=6,ny=3,depth=.086;
  rect("logSheet",left,low,right-left,my-low,depth);
  rect("logSheet",left,my,mx-left,ch*ny,depth);
  rect("logSheet",mx+cw*nx,my,right-mx-cw*nx,ch*ny,depth);
  rect("logSheet",left,my+ch*ny,right-left,high-my-ch*ny,depth);
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){
    const x=mx+i*cw,y=my+j*ch,cx=x+cw/2,cy=y+ch/2;
    const punched=[0,3,4,8,11,13,17].includes(j*nx+i);
    if(punched){
      const rim=[],border=[];
      for(let n=0;n<8;n++){
        const a=n*tau/8,dx=Math.cos(a),dy=Math.sin(a),den=Math.max(Math.abs(dx),Math.abs(dy));
        border.push(P(cx+cw*.5*dx/den,cy+ch*.5*dy/den,depth));
        rim.push(P(cx+.025*dx,cy+.025*dy,depth));
      }
      for(let n=0;n<8;n++){const k=(n+1)%8;face(m,"logSheet",[rim[n],rim[k],border[k],border[n]]);}
    }else{
      rect("logSheet",x,y,cw,ch,depth);
      disk("logRule",cx,cy,.008,depth+.002,8);
    }
    rect("logRule",x,y,cw,.003,depth+.001);
    rect("logRule",x,y,.003,ch,depth+.001);
  }
  const glyph={
    L:["100","100","100","100","111"],O:["111","101","101","101","111"],
    G:["111","100","101","101","111"],"1":["010","110","010","010","111"],"7":["111","001","010","010","100"],
    A:["010","101","111","101","101"],B:["110","101","110","101","110"],C:["111","100","100","100","111"]
  };
  function type(word,u,y,unit,mat){
    for(const ch of word){
      if(glyph[ch])glyph[ch].forEach((bits,row)=>{for(let i=0;i<3;i++)
        if(bits[i]==="1")rect(mat,u+i*unit,y+(4-row)*unit,unit+.0002,unit+.0002,depth+.004);});
      u+=unit*4.15;
    }
  }
  rect("logRed",left+.029,2.063,.724,.126,depth+.002);
  type("LOG 17",left+.049,2.085,.0157,"logSheet");
  rect("logTar",left+.035,1.997,.46,.013,depth+.002);
  rect("logRule",left+.035,1.963,.60,.008,depth+.002);
  for(let i=0;i<3;i++)type(["C","B","A"][i],left+.048,my+i*ch+.023,.009,"logRed");
  for(let i=0;i<6;i++)rect("logRed",mx+.031+i*cw,my+ny*ch+.007,.032,.013,depth+.002);
  rect("logRule",left+.055,1.485,.444,.009,depth+.002);
  const signature=[[-.864,1.49],[-.82,1.536],[-.84,1.495],[-.78,1.542],[-.789,1.508],[-.69,1.532],[-.62,1.515],[-.548,1.539]];
  for(let i=1;i<signature.length;i++)strut(m,"logTar",P(...signature[i-1],.091),P(...signature[i],.091),.008);
  disk("logRed",-.278,1.512,.066,.090);
  disk("logSheet",-.278,1.512,.053,.093);
  for(const [a,b] of [[[ -.312,1.511],[-.289,1.488]],[[-.289,1.488],[-.244,1.539]]])
    strut(m,"logRed",P(...a,.096),P(...b,.096),.012);
  // A sprung tin clip captures this sheet and a new card underneath.
  boxOn("logTar",-.546,2.252,.257,.10,.081,.027);
  boxOn("logTin",-.546,2.246,.211,.093,.106,.038);
  boxOn("logGlint",-.546,2.215,.237,.026,.127,.017);
  for(const u of [-.964,-.125])for(const y of [1.342,2.294])disk("logBrass",u,y,.016,.067,10);
}

function samples(m){
  const at=wall;
  const rim=(color,u,y,r0,r1,d)=>{
    const p=(r,i)=>at(u+r*Math.cos(tau*i/24),y+r*Math.sin(tau*i/24),d);
    for(let i=0;i<24;i++)face(m,color,[p(r0,i+1),p(r1,i+1),p(r1,i),p(r0,i)]);
  };
  box(m,"logTar",...at(.542,1.81,.038),.061,.891,.985);
  box(m,"logEnamel",...at(.542,1.81,.074),.018,.842,.947);
  // Specimen ends run nearly vertically. A loose strand and a whipped rope
  // ferrule distinguish the two working materials even from the opposite seat.
  for(const [u,core,highlight,turns] of [[.245,"logWire","logGlint",3.5],[.497,"logRope","logFibre",2.7]]){
    const y0=1.575,y1=2.066;
    strut(m,core,at(u,y0,.144),at(u,y1,.144),.066);
    for(let s=0;s<3;s++){
      let prev;
      for(let i=0;i<=26;i++){
        const t=i/26,a=turns*t*tau+s*tau/3;
        const p=at(u+.032*Math.cos(a),y0+(y1-y0)*t,.144+.032*Math.sin(a));
        if(prev)strut(m,s===1?highlight:core,prev,p,.022);
        prev=p;
      }
    }
    for(const y of [y0+.036,y1-.035]){
      box(m,"logTar",...at(u,y,.120),.064,.094,.134);
      box(m,"logBrass",...at(u,y,.174),.042,.040,.105);
    }
  }
  const u=.814,y=1.83;
  rim("logBrass",u,y,.122,.154,.137);
  rim("logTar",u,y,.094,.122,.141);
  function cutEnd(cx,cy){
    const pts=Array.from({length:12},(_,i)=>at(cx+.030*Math.cos(i*tau/12),cy+.030*Math.sin(i*tau/12),.147));
    face(m,"logGlint",pts.reverse());
    rim("logWire",cx,cy,.020,.028,.150);
  }
  cutEnd(u,y);
  for(let i=0;i<6;i++)cutEnd(u+.063*Math.cos(tau*i/6),y+.063*Math.sin(tau*i/6));
  for(const u of [.245,.497,.814]){
    box(m,"logSheet",...at(u,1.477,.091),.01,.054,.130);
    box(m,"logRed",...at(u-.023,1.477,.100),.008,.009,.052);
  }
  for(const u of [.107,.980])for(const y of [1.408,2.196])
    box(m,"logBrass",...at(u,y,.097),.018,.027,.027);
}

export function buildInspectionFittings(){
  const m=mesh("kestrel-inspection-cabin-fittings");
  foldingSeat(m);record(m);samples(m);
  return m;
}
