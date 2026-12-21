import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

export const drumPaint={
  dbPeg:"#ffeac0",dbCrank:"#ff6946",dbTooth:"#9affec",dbSocket:"#f6a26f",
  dbWood:"#a25b31",dbLip:"#e6b75a",dbSteel:"#748b97",dbViolet:"#665b85"
};

// Axle, hoops and a shallow faceted barrel bed fit entirely against the host
// case. Peg heads follow the recording heights; the far end carries the crank.
function barrel(p,notes,reverse){
  p.rect("beatOcean",0,-.007,.03,.92,.617);
  for(const s of [-1,1]){
    p.rect("flRubber",s*.387,-.003,.10,.15,.664);
    p.rect("dbLip",s*.39,.012,.24,.105,.597);
    p.rect("dbWood",s*.392,-.265,.33,.168,.052);
    p.disk("flSteel",s*.392,-.266,.41,.016,6);
  }
  // Two edge rails hold the barrel between the existing side plates.
  for(const sign of [-1,1]){
    p.rect("flRubber",0,sign*.271,.132,.692,.048);
    p.rect("dbWood",0,sign*.271,.16,.675,.031);
    p.rect("dbLip",0,sign*.278,.194,.641,.008);
    for(const x of [-.291,.291]){
      p.disk("flRubber",x,sign*.27,.217,.018,8);
      p.disk("flAluminium",x,sign*.268,.243,.009,6);
    }
  }
  const rim=[[-.235,.32],[-.137,.64],[.092,.68],[.222,.46],[.247,.29]];
  const mats=["dbWood","beatHull","dbWood","dbLip"];
  for(let j=1;j<rim.length;j++){
    const [v,a]=rim[j-1],[w,b]=rim[j];
    p.patch(mats[j-1],[[-.376,v,a],[.376,v,a],[.376,w,b],[-.376,w,b]]);
  }
  // The oblique hoop shows the barrel's round end and the pinion on its axle.
  const hoop=(x,y,w,h,z)=>Array.from({length:12},(_,i)=>{
    const a=i*Math.PI/6;return [x+w*Math.cos(a),y+h*Math.sin(a),z];
  });
  for(const sign of [-1,1]){
    p.patch("dbLip",hoop(sign*.356,.005,.046,.239,.709));
    p.patch("dbWood",hoop(sign*.356,.005,.029,.21,.716));
  }
  for(let i=0;i<4;i++){
    const x=-.343+i*.154;
    p.brace("flRubber",x-.007,-.15,x+.107,.171,.021,.698);
    p.brace("dbLip",x,-.15,x+.114,.171,.012,.71);
  }
  notes.forEach((n,i)=>{
    const x=(i-2)*.136,base=-.167+.417*(n-.43);
    p.rect("flRubber",x,base,.735,.078,.091);
    p.rect("dbLip",x+.009,base+.022,.78,.065,.096);
    // Dark sockets separate the five heads from the brass windings.
    // Keep the centre of each inlay on its original recorded pitch.
    const y=base+.048;
    p.disk("flRubber",x,y,.812,.065,12);
    p.disk("dbPeg",x,y,.86,.049,12);
    p.brace("beatIvory",x-.023,y+.018,x-.005,y+.032,.011,.89);
  });
  // The second crank parks upright so its grip clears the raised station plaque.
  const pivot=reverse ? .356 : .39,tip=reverse ? .321 : .482,end=reverse ? .178 : -.13;
  p.disk("dbLip",pivot,.019,.72,.073,12);
  p.disk("flRubber",pivot,.019,.754,.058,12);
  p.brace("flRubber",pivot,.019,tip,end,.074,.785);
  p.brace("dbCrank",pivot,.019,tip,end,.045,.81);
  p.disk("flRubber",tip,end,.846,.073,12);
  p.disk("dbCrank",tip,end,.90,.059,12);
  p.brace("beatAmber",tip-.031,end+.002,tip-.01,end+.031,.011,.94);
  p.disk("flAluminium",pivot,.019,.82,.024,8);
  p.brace("flRubber",pivot-.009,.013,pivot+.009,.025,.008,.845);
}

function comb(p){
  p.patch("flRubber",[[-.48,-.227,.09],[.45,-.227,.09],[.488,-.156,.09],
                       [.488,.205,.09],[-.435,.205,.09],[-.48,.146,.09]]);
  p.rect("dbSteel",0,-.105,.22,.885,.133);
  p.rect("dbViolet",0,-.059,.36,.861,.02);
  for(let i=0;i<4;i++){
    const x=-.347+.17*i;
    p.rect("dbSteel",x,0,.32,.104,.296);
    p.patch("dbTooth",[[x-.049,.057,.52],[x+.048,.057,.52],[x+.048,.132,.46],[x-.049,.132,.46]]);
    p.rect("dbViolet",x,-.052,.43,.056,.027);
  }
  const x=.333;
  p.rect("dbSocket",x,0,.47,.118,.215);
  p.rect("flRubber",x,0,.6,.074,.158);
}

export function fitBarrel(m,notes){
  for(const s of [-1,1]){
    const fit=(x,y,z,w,h)=>barrel(panel(m,([u,v,r])=>[x-s*u*w,y+v*h,s*(z+.00024+r*.0017)],s),notes,s>0);
    fit(.368,.397,.451,.136,.267);
  }
}

export function fitComb(m){
  for(const s of [-1,1]){
    const fit=(x,y,z,w,h)=>comb(panel(m,([u,v,r])=>[x-s*u*w,y+v*h,s*(z+.00028+r*.0014)],s));
    fit(0,.514,.4055,.263,.155);
  }
}

export function speakerComb(){
  const m=mesh("downbeat-speaker");
  for(const s of [-1,1]){
    comb(panel(m,([u,v,r])=>[-.125-s*u*1.21,1.749+v*.345,21+s*(.3645+r*.0012)],s));
  }
  return m;
}
