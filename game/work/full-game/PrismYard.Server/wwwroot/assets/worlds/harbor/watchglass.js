import {fitSounding,semaphorePaint} from "./sounding.js";
import {panel} from "../../depot/panel.js";

export const watchFinishes={
  ...semaphorePaint,
  wgBrass:{color:"#efb65c"},wgSand:{color:"#fff1b7"},
  wgTap:{color:"#e59ac2"},wgFlow:{color:"#9dffec"},wgGlass:{color:"#346f85"}
};

// Two blown bulbs meet at a pinhole. The hand timer holds its lower pile;
// the controller empties the waist sideways through a copper pickup.
function timer(m,project,side,tapped=false){
  const p=panel(m,project,side),rail=tapped?"wgTap":"wgBrass",sand=tapped?"wgFlow":"wgSand";
  for(const sign of [-1,1]){
    const bulb=(mat,profile,z)=>p.patch(mat,profile.map(([u,v])=>[u,sign*v,z]));
    bulb("foInk",[[-.238,.37],[.238,.37],[.233,.26],[.169,.153],[.036,0],[-.036,0],[-.169,.153],[-.233,.26]],.2);
    bulb("wgGlass",[[-.205,.341],[.205,.341],[.196,.258],[.139,.169],[.018,.019],[-.018,.019],[-.139,.169],[-.196,.258]],.32);
    bulb("flAluminium",[[-.189,.303],[-.168,.303],[-.132,.212],[-.11,.182],[-.143,.196]],.45);
    const y=sign*.396;
    p.patch(rail,[[-.332,y,.3],[-.287,y+sign*.054,.55],[.287,y+sign*.054,.55],[.332,y,.3],
                  [.27,y-sign*.034,.44],[-.27,y-sign*.034,.44]]);
    p.rect("foInk",0,y+sign*.023,.62,.363,.015);
  }
  for(const k of [-1,1]){
    p.brace(rail,k*.277,-.366,k*.277,.362,.039,.41);
    p.rect("flAluminium",k*.277,.184,.52,.064,.045);
    p.rect("flAluminium",k*.277,-.184,.52,.064,.045);
  }
  p.patch(sand,[[-.173,.255,.48],[.166,.255,.48],[.124,.172,.48],[.014,.033,.48],[-.014,.033,.48],[-.123,.168,.48]]);
  if(tapped){
    p.brace("wgTap",-.02,.013,.244,.013,.104,.60);
    p.brace("wgTap",.244,.013,.372,-.075,.084,.61);
    p.brace(sand,.017,.015,.239,.015,.035,.72);
    p.brace(sand,.239,.015,.373,-.077,.03,.73);
    p.rect("wgTap",.37,-.083,.75,.06,.139);
    for(const u of [.124,.178])p.rect("foInk",u,.014,.78,.012,.08);
  }else{
    p.patch(sand,[[-.178,-.323,.5],[.18,-.323,.5],[.113,-.259,.5],[.013,-.172,.5],[-.105,-.265,.5]]);
    for(const [u,v] of [[0,-.038],[.007,-.09],[-.004,-.137]])p.disk(sand,u,v,.54,.013,5);
  }
}

export function fitWatchglass(folio,models){
  fitSounding(folio,models);
  const unit=id=>models.find(m=>m.id===id);
  for(const side of [-1,1]){
    const mount=(id,w,h,d,x,y,z,sw,sh,tapped)=>{
      timer(unit(id),([u,v,r])=>[(x-side*u*sw)/w,(y+v*sh)/h,side*(z+r*.0014)/d],side,tapped);
    };
    // Both timers sit within solid case skins. The low one is visible under
    // the working gauges when the guide stoops; the upper one flanks a gauge.
    mount("frontline-salvage",2.1,1.65,.95,.764,.664,.4289,.297,.351,false);
    mount("frontline-salvage",2.1,1.65,.95,.655,1.247,.3401,.148,.361,false);
    mount("frontline-screen-1",3.4,1.85,.72,0,1.006,.2923,.353,.383,false);
    for(const k of [-1,1])
      mount("frontline-foundry",2.45,2,.95,k*.3479,1.483,.3581,.226,.605,true);
    mount("frontline-foundry",2.45,2,.95,0,1.900,.4081,.589,.191,true);
    // The seized watch lies on its side in the continuous lower sill. A
    // separate lead carries grains from its waist into three pickup contacts.
    const sill=([x,y,r])=>[-side*x/2.45,(1.030+y)/2,side*(.3857+r*.0014)/.95];
    const bank=unit("frontline-foundry"),rail=panel(bank,sill,side);
    timer(bank,([u,v,r])=>sill([-.205+v*.594,-u*.17,r]),side,true);
    rail.brace("wgTap",-.205,-.057,-.039,-.057,.031,.59);
    rail.brace("wgTap",-.04,-.057,.015,.028,.031,.59);
    rail.brace("wgTap",.015,.028,.356,.028,.031,.59);
    rail.brace("wgFlow",.013,.028,.35,.028,.012,.75);
    for(const x of [.185,.269,.352]){
      rail.rect("wgTap",x,.007,.56,.047,.078);
      rail.rect("wgFlow",x,-.009,.75,.027,.032);
    }
    // The unpowered instrument has been wired onto the tank face beside the drop.
    timer(folio,([u,v,r])=>[-10.05-.786+u*.76,6.045+v*1.32,side*(1.799+.003*r)],side,true);
  }
  // The watch hangs inside the wheelhouse on its raked stern pane.
  timer(folio,([u,v,r])=>{
    const y=2.201+v*.932;
    return [-12.08+u*.882,y,-18.462+1.411+(y-1.72)*.149/.997+.003+r*.002];
  },1);
}
