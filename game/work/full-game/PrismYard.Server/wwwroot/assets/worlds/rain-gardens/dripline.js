import {box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const dark="rgInk", copper="rgCopper", light="rgHem", wet="rgWater", foam="rgFoam";
const rim="cwBrass", steel="flAluminium", boot="flRubber", iron="flIron";
const valve="drValve", enamel="drEnamel", glow="drCell", lock="drLock";

export const irrigationMaterials={
  [valve]:{color:"#ea502e"}, [enamel]:{color:"#12564f"},
  [glow]:{color:"#aef883"}, [lock]:{color:"#ffbc32"}
};

// All dimensions in metres. The growers have spliced a hand valve into
// the line below the meter. There is still water behind the shutoff.
// Copper risers join the existing hand tap to both gauge columns.
// The stamp between the dial and the rim survives when the pump is idle.
function risers({rect,brace,patch,disk}){
  for(const s of [-1,1]){
    for(const [material,width,depth] of [[boot,.096,.362],[copper,.067,.365],[light,.012,.368]]){
      const x=s*.744;
      brace(material,x,.573,x,.981,width,depth);
      brace(material,x,.96,s*.578,1.123,width,depth);
      brace(material,s*.60,1.113,s*.496,1.113,width,depth);
    }
    rect(boot,s*.743,.759,.371,.164,.211);
    rect(steel,s*.743,.759,.373,.139,.198);
    rect(dark,s*.743,.759,.375,.111,.116);
    for(let j=-1;j<=1;j++)rect(wet,s*.743,.759+j*.03,.379,.077,.013);
    for(const y of [.687,.829])disk(iron,s*.744,y,.377,.012,6);
    disk(boot,s*.743,.565,.394,.068,10);
    disk(copper,s*.743,.565,.396,.053,8);
    disk(light,s*.743,.565,.398,.032,6);
  }
  brace(boot,-.151,.846,.099,.846,.053,.402);
  brace("cwBrass",-.117,.846,.071,.846,.022,.404);
  patch("cwBrass",[[.068,.89,.405],[.143,.846,.405],[.068,.802,.405]]);
}

function bypass(p){
  const {rect,disk,brace,patch,band}=p;
  rect(boot,0,.948,.371,1.063,1.239);
  rect(rim,0,.956,.374,1.032,1.209);
  rect(enamel,0,.956,.376,.983,1.157);
  for(const s of [-1,1]){
    for(const y of [.438,1.478])disk(steel,s*.434,y,.379,.022,6);
    rect(boot,s*.408,1.12,.38,.088,.48);
    rect(dark,s*.408,1.12,.382,.062,.434);
    rect(wet,s*.408,1.073,.384,.045,.306);
    for(let i=0;i<4;i++)rect(light,s*.396,.97+i*.09,.386,.042,.01);
  }

  // Recess the dial behind a bevel and sweep the needle into the blue arc.
  disk(boot,0,1.152,.379,.32,24);
  band(copper,0,1.152,.307,.277,.381,.394,24);
  disk(light,0,1.152,.395,.277,24);
  for(let i=-6;i<=6;i++){
    const a=i*.355,x=Math.sin(a),y=Math.cos(a),r=i%3===0?.165:.19;
    brace(i>3?enamel:i<-3?valve:dark,r*x,1.152+r*y,.234*x,1.152+.234*y,.021,.397);
  }
  patch(valve,[[-.063,1.116,.399],[.202,1.19,.399],[-.052,1.162,.399]]);
  disk(iron,0,1.152,.402,.041);
  disk(copper,0,1.152,.404,.021,6);
  rect(dark,0,1.022,.398,.203,.066);
  for(const x of [-.058,0,.058])rect(wet,x,1.022,.4,.03,.04);

  for(const [mat,y,d,w] of [[boot,.558,.38,.155],[copper,.565,.385,.107],[light,.596,.388,.016]]){
    rect(mat,0,y,d,2.65,w);
    for(const s of [-1,1])brace(mat,s*1.285,y,s*1.425,y+.16,w,d);
  }
  for(const s of [-1,1]){
    for(const x of [.615,1.182]){
      rect(boot,s*x,.563,.391,.113,.165);
      rect(steel,s*x,.568,.393,.067,.149);
    }
    disk(boot,s*1.417,.726,.391,.096,10);
    disk(rim,s*1.417,.726,.393,.072,10);
    disk(wet,s*1.417,.726,.395,.036,8);
  }
  // Open spokes leave the copper line visible behind the wheel.
  band(boot,0,.593,.231,.163,.393,.395,16);
  band(valve,0,.593,.22,.173,.396,.404,16);
  for(const a of [0,2*Math.PI/3,-2*Math.PI/3])
    brace(valve,0,.593,.193*Math.sin(a),.593+.193*Math.cos(a),.041,.406);
  disk(boot,0,.593,.407,.067,10);
  disk(rim,0,.593,.409,.047,6);
}

// The back repeats the inventory on the survey array. Eight lit contacts
// and one sealed outlet correspond to the nine nursery cells.
function regulator({rect,disk,brace,patch}){
  rect(boot,0,.941,.352,1.056,1.24);
  rect(steel,0,.948,.354,1.023,1.205);
  rect(dark,0,.948,.356,.977,1.162);
  for(const s of [-1,1]){
    for(const y of [.438,1.462])disk(rim,s*.428,y,.36,.021,6);
    rect(steel,s*.401,.929,.36,.041,.813);
    for(const y of [.604,.92,1.236])rect(boot,s*.401,y,.362,.052,.075);
  }
  patch(boot,[[-.33,1.36,.358],[-.24,1.235,.358],[.24,1.235,.358],[.33,1.36,.358],[.25,1.45,.358],[-.25,1.45,.358]]);
  disk(steel,0,1.346,.36,.105,12);
  disk(boot,0,1.346,.362,.085,12);
  disk(wet,0,1.346,.364,.058,12);
  disk(foam,-.018,1.368,.367,.017,6);
  for(let i=0;i<9;i++){
    const x=(i%3-1)*.217,y=1.105-Math.floor(i/3)*.195;
    rect(iron,x,y,.36,.188,.159);
    rect(boot,x,y,.362,.151,.119);
    if(i===8){
      for(const sign of [-1,1])brace(lock,x-.052,y+sign*.048,x+.052,y-sign*.048,.025,.366);
    }else{
      rect(glow,x,y,.364,.113,.071);
      rect(enamel,x,y-.021,.366,.075,.01);
    }
  }
  rect(boot,0,.494,.361,.616,.094);
  for(let i=0;i<6;i++)rect(i===5?lock:steel,.23-i*.092,.494,.365,.052,.035);
}

export function fitDripline(m,block){
  const {w,h,d}=block, extra=d-.75;
  // Anchor the nursery to its original north face. The new steel intake
  // sits on the south edge and fills the extension up to the server bounds.
  for(const v of m.vertices)v[2]=(.75*v[2]+extra/2)/d;
  const trim=(mat,x,y,width,height)=>box(m,mat,x/w,y/h,-.375/d,width/w,height/h,extra/d);
  trim(iron,0,.127,w,.254);
  trim(enamel,0,1.743,w,.214);
  for(const side of [-1,1])trim(iron,side*1.805,.945,.19,1.382);
  const front=panel(m,([x,y,z])=>[x/w,y/h,(extra/2-z)/d],-1);
  const rear=panel(m,([x,y,z])=>[x/w,y/h,(extra/2+z)/d],1);
  bypass(front);
  risers(front);
  regulator(rear);
}
