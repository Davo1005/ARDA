import {box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="foInk", paper="bmPaper", brass="foBrass", cloth="erCloth", wine="foWine";
const fold="erFold", eyes="erEyes", lens="erLens", scan="erScan", fault="erFault";
export const errataMaterials={
  erBar:{color:"#8bfbff"},erTie:{color:"#ffce69"},[cloth]:{color:"#105053"},[fold]:{color:"#f1a63e"},[eyes]:{color:"#ba3d25"},
  [lens]:{color:"#fff7bc"},[scan]:{color:"#51e5f7"},[fault]:{color:"#ff6726"}
};

// The binders mark the missing fifth book with a moth folded from its endpaper.
function paperMoth(p){
  p.rect(ink,0,.96,.394,.827,1.365);
  p.rect(brass,0,.973,.4,.763,1.295);
  p.rect(wine,0,.973,.406,.728,1.255);
  for(const s of [-1,1]){
    p.rect(brass,s*.309,.97,.41,.012,1.146);
    p.rect(brass,0,.97+s*.553,.41,.625,.012);
    const triangle=(mat,d,a,b,c)=>p.patch(mat,[a,b,c].map(([x,y])=>[s*x,y,d]));
    // Kite-shaped folds meet at the thorax. A rust spot and a cream
    // glint distinguish each wing from the gold border in the ash.
    triangle(paper,.416,[.015,1.144],[.289,1.357],[.242,1.075]);
    triangle(fold,.418,[.015,1.144],[.242,1.075],[.03,.98]);
    triangle(paper,.419,[.024,1.01],[.24,1.055],[.197,.786]);
    triangle(brass,.421,[.024,1.01],[.197,.786],[.044,.91]);
    p.disk(eyes,s*.189,1.194,.425,.051,12);
    p.disk(paper,s*.18,1.199,.427,.019,8);
    p.brace(paper,0,1.206,s*.079,1.36,.014,.424);
    p.disk(fold,s*.081,1.36,.426,.019,8);
  }
  p.patch(ink,[[0,1.268,.429],[-.036,1.15,.429],[0,.832,.429],[.036,1.15,.429]]);
  p.disk(fold,0,1.191,.433,.021,8);
  for(let i=0;i<5;i++){
    const x=(i-2)*.099;
    p.rect(ink,x,.616,.421,.081,.193);
    if(i<4)p.rect(paper,x,.616,.426,.043,.145);
    else p.brace(fold,x-.026,.573,x+.026,.658,.023,.428);
  }
}

// The machine identifies the four bound volumes but flags the paper substitute.
function opticalIndex(p){
  p.rect(ink,0,.993,.335,.742,1.229);
  p.rect(cloth,0,1.149,.34,.653,.829);
  for(const s of [-1,1]){
    p.rect(brass,s*.302,1.151,.344,.017,.73);
    for(const k of [-1,1]){
      const x=s*.247,y=1.146+k*.297;
      p.rect(paper,x-s*.043,y,.346,.095,.019);
      p.rect(paper,x,y-k*.046,.346,.019,.093);
    }
  }
  p.disk(ink,0,1.149,.344,.236,24);
  p.band(brass,0,1.149,.205,.224,.345,.347,24);
  p.band(scan,0,1.149,.139,.159,.348,.35,24);
  for(let i=0;i<6;i++){
    const a=i*Math.PI/3;
    const v=(r,b)=>[Math.cos(a+b)*r,1.149+Math.sin(a+b)*r,.349];
    p.patch("foBlue",[v(.121,0),v(.121,.87),v(.049,.45)]);
  }
  p.disk(lens,0,1.149,.352,.055,12);
  for(let i=0;i<5;i++){
    const x=(2-i)*.117;
    p.rect(cloth,x,.565,.341,.101,.229);
    if(i<4)p.rect("erBar",x,.565,.348,.061,.168);
    else for(const s of [-1,1])p.brace(fault,x-.033,.565-s*.068,x+.033,.565+s*.068,.02,.352);
  }
}

function lacing(p){
  // Two crossed linen ties secure the outer bays. The four spines and the
  // vacant slot in the middle stay visible from the signed approach.
  for(const s of [-1,1]){
    const x=s*1.266;
    for(const k of [-1,1]){
      p.brace(ink,x-.34,.899+k*.542,x+.34,.899-k*.542,.069,.407);
      p.brace("erTie",x-.34,.899+k*.542,x+.34,.899-k*.542,.039,.41+k*.002);
      for(const l of [-1,1]){
        const u=x+l*.34,v=.899-l*k*.542;
        p.disk(ink,u,v,.419,.066,10);
        p.disk(brass,u,v,.423,.036,10);
      }
    }
    p.disk(wine,x,.899,.423,.122,16);
    p.band(brass,x,.899,.091,.109,.425,.428,16);
    for(const k of [-1,1])p.patch(paper,[[x,.899,.431],[x+k*.069,.955,.431],[x+k*.052,.862,.431]]);
  }
}

export function fitErrata(models,cover){
  for(const [index,depth] of [[3,.75],[4,.72]]){
    const {w,h,d}=cover[index],extra=d-depth;
    const m=models.find(m=>m.id==="frontline-screen-"+(index-2));
    // Hold the north face and all existing books in place. Seat the new
    // rails flush with the south, top and side planes of the wider solid.
    for(const v of m.vertices)v[2]=(depth*v[2]+extra/2)/d;
    const rail=(mat,x,y,width,height)=>box(m,mat,x/w,y/h,-depth/(2*d),width/w,height/h,extra/d);
    rail("flIron",0,.101,w,.202);
    rail(cloth,0,h-.082,w,.164);
    rail(brass,0,h-.178,w,.028);
    rail(brass,0,.217,w,.03);
    for(const s of [-1,1]){
      rail(cloth,s*(w/2-.055),.945,.11,1.322);
      for(const y of [.258,1.632])rail(brass,s*(w/2-.055),y,.11,.052);
    }
    const plane=side=>panel(m,([x,y,z])=>[x/w,y/h,(extra/2+side*z)/d],side);
    if(index===3)lacing(plane(-1));
    else{
      paperMoth(plane(-1));
      opticalIndex(plane(1));
    }
  }
}
