import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const teal="enamel", steel="canopyEdge", brass="brass", gold="spGold", ink="spInk", snow="spSnow";

function rack(m){
  // The narrow return locks into the original upright. Open slots leave
  // the front wheel visible from the aisle on both sides of the stand.
  for(const s of [-1,1]){
    const z=10.35+s*.49;
    box(m,teal,21.53,1.06,z,.04,.424,.04);
    for(const h of [.87,1.25])box(m,brass,21.504,h,z,.026,.043,.038);
  }
  for(const h of [.87,1.25])box(m,steel,21.544,h,10.35,.012,.018,.94);
  // A short saddle bridges the tip of the original mudguard.
  box(m,steel,21.5415,1.06,10.03,.012,.094,.30);
  box(m,steel,21.5415,1.06,10.535,.012,.094,.57);
  box(m,steel,21.544,1.112,10.215,.010,.016,.12);
  for(const z of [10.16,10.27])box(m,brass,21.543,1.06,z,.014,.10,.035);
  box(m,brass,21.49,1.06,10.808,.11,.135,.104);
  const p=panel(m,([u,v,d])=>[21.5475+d*.00038,1.06+v,10.35+u],-1);
  p.rect(brass,-.32,0,1,.30,.027);
  p.rect(brass,.185,0,1,.57,.027);
  for(const u of [-.39,-.33,-.27,.27,.33,.39])p.brace(snow,u-.016,-.032,u+.016,.032,.019,2);
  for(const u of [-.206,.19]){
    p.disk(ink,u,0,2,.033,6);
    p.disk(gold,u,0,3,.019,6);
    p.rect(ink,u,0,4,.023,.005);
  }
}

function sockets(m){
  // Replaceable outer cheek on the tool tray and a folded gauge socket
  // clamped to the northern end of the bench, both inside its timber lip.
  box(m,teal,23.976,1.11,10.68,.027,.32,.30);
  const badge=panel(m,([u,v,d])=>[23.9625-d*.0004,1.127+v,10.677-u],-1);
  badge.disk(ink,0,0,1,.094,18);
  badge.disk("spBlue",0,0,2,.078,18);
  badge.rect(snow,0,0,3,.10,.032);
  badge.rect(snow,0,0,4,.032,.10);
  for(const u of [-.125,.125])badge.rect(brass,u,0,1,.021,.27);
  box(m,teal,24.085,1.11,13.216,.25,.32,.028);
  box(m,steel,23.975,1.111,13.119,.03,.318,.166);
  box(m,steel,24.195,1.111,13.119,.03,.318,.166);
  box(m,teal,24.085,1.036,13.046,.19,.165,.020);
  for(let i=0;i<3;i++){
    const x=24.022+i*.062,h=1.19+i*.042;
    box(m,"iron",x,(1+h)/2,13.118,.018,h-1,.034);
    box(m,brass,x,h,13.118,.042,.066,.055);
  }
  box(m,brass,23.971,1.11,10.539,.022,.324,.018);
  for(const z of [10.69,13.133]){
    box(m,brass,23.975,.996,z,.029,.023,z<11 ? .28 : .193);
    box(m,brass,23.975,1.261,z,.029,.023,z<11 ? .28 : .193);
  }
}

export function ferrule(){
  const m=mesh("frostwheel-ferrule");
  m.decoration=true;
  rack(m);
  sockets(m);
  return m;
}
