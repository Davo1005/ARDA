import {markSnowRoute} from "./snowline.js";
import {box,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const gold="fwGold", red="fwEnamel", ice="flFrost", steel="flSteel", black="flRubber",
  silver="flAluminium", copper="flCopper", alarm="flLamp", die="fwDie", mould="fwMould";

export const recoveryMaterials={
  [gold]:{color:"#ffc345"}, [red]:{color:"#cd3929"},
  [die]:{color:"#97c6cb"}, [mould]:{color:"#578395"}
};

// The medics repurpose the brass handwheel as a clasp on the wrapped blankets.
function clasp({rect,brace,disk,band}){
  const x=.67,y=1.23;
  disk(black,x,y,.49,.25,16);
  band(silver,x,y,.217,.253,.524,.49,16);
  band(red,x,y,.193,.217,.526,.524,16);
  for(let i=0;i<6;i++){
    const a=i*Math.PI/6,u=.196*Math.cos(a),v=.196*Math.sin(a);
    brace(gold,x-u,y-v,x+u,y+v,.018,.517);
  }
  disk(gold,x,y,.526,.112,12);
  disk(red,x,y,.532,.099,12);
  rect(ice,x,y,.537,.148,.044);
  rect(ice,x,y,.538,.044,.148);
  for(const u of [.2485,1.085]){
    rect(black,u,1.239,.486,.081,.488);
    rect(gold,u,1.22,.491,.137,.116);
    rect(black,u,1.22,.496,.103,.073);
    rect(copper,u,1.242,.501,.036,.087);
    for(const v of [1.09,1.36,1.44])disk(silver,u,v,.49,.014,6);
  }
  for(const u of [-1.262,-.705]){
    rect(gold,u,1.26,.544,.014,.397);
    for(const v of [1.09,1.43])disk(black,u,v,.548,.016,6);
  }
}

// The broken die is caught at an angle. The empty sockets below it still
// sit in the feed rail. Keep both faces inside the server's cover extents.
function haltedPress({patch,rect,brace,disk,band}){
  rect(black,0,.966,.478,3.37,.161);
  for(const x of [-1.21,-.6,.01,.62]){
    rect(mould,x,.968,.484,.505,.133);
    rect(black,x,.979,.491,.412,.091);
    for(const d of [-1,1])rect(die,x+d*.216,.968,.495,.024,.107);
  }
  rect(copper,0,.875,.482,3.37,.024);
  brace(black,-.71,1.711,.62,1.45,.194,.468);
  brace(die,-.71,1.711,.62,1.45,.141,.473);
  brace(steel,-.65,1.7,.62,1.45,.068,.478);
  for(let i=0;i<4;i++)brace(black,-.31+.115*i,1.72-.023*i,-.352+.115*i,1.596-.023*i,.046,.483);
  band(copper,-.705,1.712,.199,.256,.523,.502,12);
  disk(silver,-.705,1.712,.532,.074,6);
  disk(black,-.705,1.712,.535,.04,6);
  patch(black,[[.211,1.21,.492],[.303,1.427,.492],[.993,1.328,.492],[.931,1.123,.492]]);
  patch(die,[[.237,1.234,.5],[.318,1.398,.5],[.967,1.307,.5],[.911,1.148,.5]]);
  for(let i=0;i<5;i++)brace(black,.295+i*.125,1.229-i*.016,.381+i*.125,1.373-i*.017,.057,.508);
  disk(black,.62,1.45,.512,.171,12);
  band(silver,.62,1.45,.124,.158,.531,.516,12);
  disk(copper,.62,1.45,.532,.09,8);
  disk(black,.62,1.45,.535,.058,6);
  rect(alarm,.62,1.45,.54,.083,.023);
  brace(alarm,.847,1.114,.953,1.183,.036,.523);
  brace(alarm,.913,1.091,1.061,1.101,.026,.51);
}

export function fitPressRecovery(relief,machine){
  for(const s of [-1,1]){
    clasp(panel(relief,([x,y,z])=>[x/3.5,y/1.65,s*z/1.15],s));
    haltedPress(panel(machine,([x,y,z])=>[x/3.85,y/2,s*z/1.15],s));
  }
}

// The two window walls have no openings. Leave the end doors, walk
// surfaces and the view through the hall untouched.
export function winterMarket(){
  const m=mesh("frostwheel-market");
  for(const s of [-1,1]){
    const {rect,brace}=panel(m,([x,y,z])=>[x,y,s*z],s);
    rect("wine",7,1.37,7.26,14.4,1.133);
    rect("cream",7,1.941,7.27,14.4,.084);
    const cornice=m.faces.length;
    box(m,"copper",7,4.5,s*7.269,14.4,.116,.162);
    m.faces.splice(cornice+(s<0?1:0),1); // Inner side embedded in the market wall.
    for(let i=0;i<6;i++){
      const x=1.3+i*2.3;
      rect("cream",x,3.24,7.258,1.284,1.948);
      rect(i===1||i===4?"warm":"glassGreen",x,3.737,7.31,.79,.348);
      rect("windowDark",x,3.537,7.319,.8,.055);
      rect("windowDark",x,3.26,7.322,.055,1.32);
      box(m,"canopyEdge",x,2.31,s*7.31,1.45,.138,.184);
      rect(ice,x,2.375,7.411,1.49,.075);
      rect(black,x,1.341,7.271,1.345,.638);
      // At the northeast corner the cycle-shop direction sign encloses the upper louvre.
      const slats=s>0 && i===5?3:4;
      for(let j=0;j<slats;j++)rect("copper",x,1.18+j*.116,7.283,1.23,.046);
      for(const k of [-1,1]){
        const u=x+k*.501;
        rect("darkIron",u,1.341,7.292,.067,.638);
        if(i===0||i===5)brace(gold,x+.871*k,1.19,x+.871*k+(i===0?-.14:.14),1.51,.068,7.28);
      }
    }
    for(const x of [.11,13.89]){
      box(m,"canopyEdge",x,2.436,s*7.294,.143,4.19,.148);
      for(const y of [.98,2.09,4.165])rect("brass",x,y,7.38,.201,.081);
    }
  }
  markSnowRoute(m);
  return m;
}

// Beyond the end of the raised crossing is the shuttered fourth loading bay.
// Set the entire facade outside the arena, in front of the old brick row.
export function bayFour(){
  const m=mesh("frostwheel-shutter"),cx=15.75,back=-27.69;
  const {rect,brace}=panel(m,([x,y,z])=>[cx+x,y,back+z],1);
  const block=(mat,x,y,z,w,h,d)=>box(m,mat,cx+x,y,back+z,w,h,d);
  block("brick",0,3.36,-.25,13.8,6.72,.5);
  block(steel,0,6.72,.09,14,.21,.49);
  block(ice,0,6.862,.103,14.05,.11,.516);
  rect("slate",0,1.02,.017,13.8,2.04);
  rect(black,0,2.2,.045,6.78,4.4);
  for(let i=0;i<12;i++){
    const y=.198+i*.355;
    rect(i%3?"iron":"canopyEdge",0,y,.062,6.33,.327);
    rect(steel,0,y+.134,.075,6.33,.053);
  }
  for(const s of [-1,1]){
    const u=4.992*s;
    rect("darkIron",u,3.32,.073,2.36,2.15);
    for(let i=0;i<3;i++)for(let j=0;j<2;j++)
      rect(i+j===2?"warm":"pane",u+(i-1)*.739,2.84+j*.97,.084,.669,.878);
    block(ice,u,2.22,.109,2.621,.117,.302);
    block("darkIron",3.461*s,2.545,.18,.285,5.09,.442);
    for(let j=0;j<6;j++)brace(gold,3.331*s,.354+j*.342,3.591*s,.531+j*.342,.145,.413);
    rect("canopyEdge",u,1.215,.051,2.54,1.57);
    for(let j=0;j<6;j++)rect(black,u,.631+j*.215,.069,2.278,.119);
    block("flCopper",s*6.54,2.925,.19,.182,5.85,.234);
    strut(m,"flCopper",[cx+6.54*s,5.85,back+.19],[cx+6.112*s,6.27,back+.19],.182);
    block("flCopper",s*4.83,6.27,.19,2.67,.182,.234);
    block(black,s*2.685,4.313,.408,.726,.226,.536);
    rect("flSignal",s*2.685,4.313,.681,.593,.136);
  }
  block("darkIron",0,4.632,.49,13.94,.212,1.247);
  m.faces.pop(); // The snow cap covers this top face.
  block(ice,0,4.786,.487,13.97,.125,1.263);
  rect("wine",0,5.665,.098,5.941,1.466);
  for(const v of [5.012,6.318])rect("cream",0,v,.119,5.825,.057);
  // A player facing negative Z sees decreasing X to the right.
  for(const x of [.835,.192,-.781])rect("cream",x,5.674,.14,.149,1.041);
  for(const y of [5.223,6.126])rect("cream",.516,y,.145,.626,.142);
  rect("cream",-.584,5.574,.145,.937,.143);
  brace("cream",-.17,5.548,-.663,6.146,.151,.143);
  for(const s of [-1,1])for(const h of [1.56,2.067]){
    brace(gold,s*h,5.675,s*(h+.357),6.037,.111,.138);
    brace(gold,s*h,5.675,s*(h+.357),5.313,.111,.138);
  }
  return m;
}
