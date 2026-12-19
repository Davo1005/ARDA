// Pilot marks and two murals on the net loft. Work in the
// picture plane, then turn it onto the east wall as one piece.
import {panel} from "../../depot/panel.js";

const ink="quayRubber",sea="quayChart",gold="quayPin",cream="quayEnamel";
const red="quayAlarm",ice="quayLens",night="quayRim",steel="quayCase";
const coral="keelDusk",mint="keelWater",shadow="keelWake";
export const keelPaint={
  [coral]:{color:"#f27b48"},[mint]:{color:"#49c4b5"},[shadow]:{color:"#073042"}
};

function picture(m,centre,front,pitch){
  const p=panel(m,([x,y,z])=>[x+centre,y,front+pitch*z],1);
  const cut=(mat,z,...points)=>p.patch(mat,points.map(([x,y])=>[x,y,z]));
  return {...p,cut};
}

function seaFrame(p,patrol){
  const rim=patrol?ice:gold;
  p.rect(ink,0,.968,0,2.44,.894);
  p.rect(rim,0,.968,1,2.376,.83);
  p.rect(patrol?night:coral,0,.968,2,2.34,.792);
  p.disk(patrol?sea:gold,-.52,1.062,3,.262,28);
  for(const x of [-1.192,1.192])for(const y of [.56,1.376])p.disk(steel,x,y,3,.016,6);
  // Islands descend into the channel from both headlands.
  for(const s of [-1,1]){
    p.cut(sea,4,[s*1.17,1.19],[s*.78,1.02],[s*.46,.855],[s*1.17,.855]);
    p.cut(shadow,5,[s*1.17,1.032],[s*.92,.967],[s*.71,.84],[s*1.17,.84]);
  }
  p.rect(sea,0,.723,6,2.34,.302);
  for(let i=0;i<7;i++){
    const x=-1.16+i*.33;
    p.cut(shadow,7,[x,.654],[x+.22,.735],[x+.082,.61],[x,.61]);
    p.brace(patrol?ice:mint,x,.745,x+.197,.803,.017,8);
  }
  for(let j=0;j<3;j++)p.rect(patrol?mint:gold,-.52+.044*(j%2),.831-.069*j,9,.235-.044*j,.019);
}

function tug(p){
  seaFrame(p,false);
  // The crew carry water in two blue barrels under the stern pennant.
  p.cut(ink,10,[-.42,.932],[.727,.93],[.521,.752],[-.254,.752]);
  p.cut(red,11,[-.335,.829],[.596,.829],[.521,.752],[-.254,.752]);
  p.brace(cream,-.37,.896,.679,.896,.022,12);
  p.rect(cream,.234,1.017,12,.36,.192);
  p.rect(ink,.234,1.126,13,.424,.04);
  for(let i=0;i<3;i++)p.rect(sea,.132+i*.102,1.041,14,.076,.082);
  p.rect(ink,.262,1.22,12,.086,.15);
  p.rect(gold,.262,1.23,13,.086,.051);
  p.rect(ink,-.214,1.128,10,.021,.412);
  p.cut(cream,11,[-.208,1.324],[-.208,1.222],[-.005,1.27]);
  for(const x of [-.269,-.094]){
    p.rect(ink,x,.992,12,.157,.147);
    p.rect(mint,x,.999,13,.133,.129);
    p.rect(sea,x,1.027,14,.132,.021);
    p.disk(cream,x,.983,14,.025,8);
    p.cut(cream,14,[x-.023,.993],[x+.023,.993],[x,1.031]);
  }
  for(const x of [.092,.379]){
    p.disk(ink,x,.877,15,.058,10);
    p.disk(gold,x,.877,16,.026,8);
  }
  for(const [x,y] of [[-.68,1.227],[-.475,1.158],[-.877,1.276]]){
    p.cut(ink,10,[x-.079,y+.028],[x,y],[x,y-.028]);
    p.cut(ink,10,[x,y-.028],[x,y],[x+.101,y+.049]);
  }
  p.cut(cream,16,[-.411,.753],[.565,.753],[.692,.779],[.424,.714]);
}

function patrol(p){
  seaFrame(p,true);
  // The sensor has locked onto a folded paper boat instead of the tug.
  p.cut(mint,10,[.328,1.157],[-.106,.812],[-.913,.812]);
  p.cut(ice,11,[.328,1.157],[-.418,.812],[-.723,.812]);
  p.cut(cream,12,[-.85,.927],[-.29,.927],[-.414,.81],[-.727,.81]);
  p.cut(gold,13,[-.73,.927],[-.538,1.086],[-.538,.927]);
  p.cut(coral,13,[-.538,1.086],[-.371,.927],[-.538,.927]);
  p.cut(coral,13,[-.29,.927],[-.414,.81],[-.55,.81]);
  p.brace(red,.32,1.15,-.417,.9,.011,14);
  for(const s of [-1,1]){
    p.brace(ink,.321,1.11,.32+s*.381,1.229,.067,12);
    p.rect(ice,.32+s*.381,1.255,13,.262,.028);
    p.rect(ink,.32+s*.381,1.196,13,.19,.067);
    p.rect(red,.32+s*.381,1.165,14,.109,.017);
  }
  for(const [i,mat] of [ink,steel,shadow,red,cream].entries())
    p.disk(mat,.32,1.123,14+i,.183-i*.041,16);
  for(let i=0;i<6;i++)p.rect(i===2?red:ice,.759+.057*i,.937,13,.027,i%2?.114:.06);
}

function seal(p,watch){
  // A forked tail and a brass key repeat the pilots' hand-painted seal.
  for(const [i,mat] of [ink,gold,shadow,sea].entries())
    p.disk(watch && i===1 ? ice : mat,0,1.33,i,[.571,.536,.507,.433][i],32);
  for(let i=0;i<12;i++){
    const a=i*Math.PI/6;
    p.disk(watch?ice:cream,.467*Math.cos(a),1.33+.467*Math.sin(a),4,.016,6);
  }
  if(watch){
    for(const side of [-1,1]){
      for(let j=0;j<3;j++)p.rect(j===1?red:cream,side*(.255+.048*j),1.33,5,.022,.18-.042*j);
      p.brace(ice,side*.19,1.337,0,1.662,.033,5);
      p.brace(ice,side*.19,1.337,0,1.009,.033,5);
    }
    for(const [i,mat] of [ink,steel,shadow,red,cream].entries())
      p.disk(mat,0,1.33,6+i,.243-i*.054,16);
    for(const s of [-1,1])for(let i=0;i<6;i++)
      p.rect(i===3?red:ice,(i-2.5)*.139,1.325+s*.719,4,.078,i%2?.14:.087);
    return;
  }
  p.disk(gold,-.067,1.436,5,.222,24);
  p.cut(mint,6,[-.35,1.265],[-.077,1.55],[.099,1.28]);
  p.cut(cream,7,[-.326,1.263],[.128,1.386],[.236,1.302],[-.046,1.204]);
  p.cut(cream,7,[-.17,1.268],[-.418,1.374],[-.293,1.238]);
  p.cut(cream,7,[-.174,1.244],[-.381,1.147],[-.274,1.269]);
  p.cut(cream,8,[-.106,1.293],[-.255,1.654],[.035,1.504],[.114,1.345]);
  p.cut(ink,9,[-.255,1.654],[-.082,1.487],[-.171,1.451]);
  p.cut(mint,9,[-.171,1.451],[-.082,1.487],[.092,1.351]);
  p.disk(cream,.164,1.352,9,.079,12);
  p.disk(ink,.181,1.373,10,.017,8);
  p.cut(red,10,[.232,1.368],[.362,1.317],[.227,1.315]);
  p.disk(gold,.284,1.276,11,.049,12);
  p.disk(shadow,.284,1.276,12,.027,10);
  p.brace(gold,.262,1.241,.154,1.081,.026,12);
  p.brace(gold,.164,1.1,.11,1.136,.029,13);
  for(const y of [1.05,1.107])p.brace(mint,-.197,y,-.025,y+.032,.017,9);
  for(const s of [-1,1]){
    p.rect(ink,0,1.325+s*.719,1,1.008,.071);
    for(let i=0;i<5;i++)p.rect(i===2?red:gold,(i-2)*.192,1.325+s*.719,2,.142,.027);
  }
}

export function paintLoft(m){
  for(const side of [-1,1]){
    // Mount the two panoramas below the sash windows, between the wall
    // at 3.46 m and the granite sill at 3.50 m.
    let first=m.vertices.length;
    const p=picture(m,0,3.469,.0015);
    if(side<0)tug(p);
    else patrol(p);
    for(let i=first;i<m.vertices.length;i++){
      const [x,y,z]=m.vertices[i];
      m.vertices[i]=[side*x*1.24,.892+.86*(y-.968),side*z];
    }
    // The hand-painted bird and the scanner flank the existing gauge.
    first=m.vertices.length;
    seal(picture(m,0,2.998,.00052),side>0);
    for(let i=first;i<m.vertices.length;i++){
      const [x,y,z]=m.vertices[i];
      m.vertices[i]=[z,1.475+.752*(y-1.33),side*1.228-.752*x];
    }
  }
}
