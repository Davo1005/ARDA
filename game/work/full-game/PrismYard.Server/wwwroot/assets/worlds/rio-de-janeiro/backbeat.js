import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber",sea="beatOcean",brass="beatBrass",amber="beatAmber";
const milk="beatIvory",red="beatHull",jade="beatTeal",copper="flCopper";

// Work in metres on the lower half of the existing cases. From either side
// the same five notes read left to right. The count lamps above stay clear.
function cabinet(m,x,z,side){
  return panel(m,([u,y,d])=>[x-side*u,y,z+side*d],side);
}

function rail(p){
  p.rect(ink,0,.671,.363,3.216,.752);
  p.rect(brass,0,.671,.365,3.161,.708);
  p.rect(sea,0,.671,.367,3.111,.664);
  for(const s of [-1,1]){
    for(const y of [.389,.951])p.disk(milk,s*1.497,y,.369,.023,6);
  }
}

function chimes(p,notes){
  rail(p);
  for(const [i,n] of notes.entries()){
    const u=(i-2)*.55,h=.515*n+.048;
    p.rect("flIron",u,.67,.368,.462,.61);
    p.rect(ink,u,.67,.369,.414,.581);
    for(const side of [-1,1]){
      p.brace(copper,u+side*.136,.954,u+side*.076,.911,.019,.37);
    }
    // The tubes share a top rail. A dark lip and a reflected stripe show
    // which end is open even with the sound and shadows turned off.
    p.rect(brass,u,.94-h/2,.37,.211,h);
    p.rect(amber,u-.017,.94-h/2,.371,.139,h);
    p.rect(milk,u-.059,.94-h/2,.372,.026,h);
    for(const y of [.925,.953-h])p.rect(copper,u,y,.373,.225,.029);
    p.rect(ink,u,.949-h,.374,.167,.009);
    p.disk(red,u,.84,.373,.043,10);
    p.disk(milk,u,.84,.374,.017,8);
  }
  p.brace(brass,.976,.415,1.26,.669,.033,.373);
  p.disk(red,1.262,.683,.3737,.101,12);
  p.disk(milk,1.237,.706,.3747,.034,8);
}

// A raised chart in the kiosk repeats the trawler's wheelhouse and five
// unequal marks. The thin red keel and pennants survive the software view.
function launch(p,notes){
  rail(p);
  const sail=(mat,d,...pts)=>p.patch(mat,pts.map(([u,v])=>[u,v,d]));
  p.disk(brass,-1.061,.752,.368,.192,18);
  p.disk(amber,-1.061,.752,.369,.161,18);
  for(let i=0;i<3;i++)p.rect(sea,-1.062,.661+i*.047,.37,.415,.018);
  for(const s of [-1,1]){
    p.brace(milk,.09,.948,s*1.18,.604,.014,.37);
    for(let j=1;j<=4;j++){
      const x=.09+(s*1.18-.09)*j/5,y=.948-.344*j/5;
      sail(j%2?red:amber,.371,[x-.048,y+.013*s],[x+.048,y-.013*s],[x,y-.094]);
    }
  }
  p.rect(jade,.047,.682,.371,1.22,.276);
  p.rect(milk,.047,.826,.372,1.284,.038);
  p.rect(red,.047,.85,.373,1.314,.028);
  p.rect(red,.09,.91,.373,.177,.112);
  p.rect(ink,.09,.968,.374,.212,.028);
  p.rect(ink,.047,.681,.372,1.098,.24);
  notes.forEach((n,i)=>p.rect(amber,.047+(i-2)*.207,.701,.373,.114,n*.180));
  sail(red,.371,[-1.305,.611],[1.343,.611],[1.04,.424],[-1.098,.424]);
  sail(jade,.372,[-1.305,.611],[1.343,.611],[1.158,.484],[-1.166,.484]);
  p.rect(milk,.011,.587,.374,2.594,.019);
  for(let i=-3;i<=3;i++){
    p.brace("wakeFoam",i*.352-.152,.419,i*.352,.38,.022,.373);
    p.brace("wakeFoam",i*.352,.38,i*.352+.152,.419,.022,.373);
  }
}

function patchCord(p){
  // Leave the automatic clamp and its two leads visible. The players can
  // trace the musicians' bypass under it, from the note to the aerial.
  for(const s of [-1,1]){
    const x=.977*s;
    p.disk(ink,x,.755,.364,.255,20);
    p.disk(brass,x,.755,.366,.227,20);
    p.disk(sea,x,.755,.368,.201,20);
    p.brace(copper,x,.541,.601*s,.373,.052,.366);
    p.brace(amber,x,.541,.601*s,.373,.017,.369);
    p.disk(milk,x,.529,.37,.041,8);
    p.disk(copper,x,.529,.371,.022,8);
  }
  p.rect(copper,0,.373,.366,1.224,.052);
  p.rect(amber,0,.373,.369,1.22,.017);
  p.rect(red,0,.373,.37,.239,.095);
  for(const u of [-.081,.081])p.rect(milk,u,.373,.372,.017,.094);
  p.disk(amber,-1.028,.685,.371,.079,14);
  p.rect(amber,-.966,.791,.37,.034,.232);
  p.brace(amber,-.976,.883,-.844,.836,.054,.37);
  p.disk(milk,.977,.724,.37,.037,8);
  for(const s of [-1,1]){
    p.brace(amber,.977,.72,.977+s*.084,.627,.026,.37);
    for(const r of [.086,.153]){
      p.brace(milk,.977+s*r*.73,.725,.977+s*r,.813,.019,.371);
      p.brace(milk,.977+s*r,.813,.977+s*r*.649,.874,.019,.371);
    }
  }
}

export function fitBackbeat(m,notes){
  // Give the two distant cases separate bounds for frustum culling.
  const tubes=mesh("backbeat-chimes"),chart=mesh("backbeat-chart");
  for(const side of [-1,1]){
    chimes(cabinet(tubes,5,-9,side),notes);
    patchCord(cabinet(m,-.125,21,side));
    launch(cabinet(chart,-3,13.5,side),notes);
  }
  return [tubes,chart];
}
