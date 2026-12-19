import {panel} from "../../depot/panel.js";

const ink="flRubber", blue="windowDark", gold="fwGold", snow="flFrost", red="fwEnamel";
const teal="enamel", steel="fwMould", light="fwDie", hot="flLamp";

// Two enamel signs bolted to the blind brick bays on the street side.
// Across the doorway the medics' wheel becomes the pivot of the press.
function frame(m,z){
  const p=panel(m,([u,y,d])=>[-.24-d,1.51+y,z-u],-1);
  p.rect(ink,0,0,.015,2.066,1.718);
  p.rect(gold,0,0,.019,2.016,1.664);
  p.rect(blue,0,0,.023,1.978,1.626);
  for(const s of [-1,1]){
    p.rect("flSteel",s*.954,0,.026,.032,1.61);
    for(const t of [-1,1]){
      p.disk(ink,s*.939,t*.746,.03,.047,8);
      p.disk(light,s*.939,t*.746,.034,.023,6);
    }
  }
  p.rect(snow,0,.86,.032,2.1,.052);
  p.rect("flSteel",0,-.706,.028,1.7,.092);
  for(let i=-3;i<=3;i++)p.rect(gold,i*.224,-.706,.032,.129,.035);
  return p;
}

function courier(p){
  const {disk,rect,brace,patch}=p;
  disk(gold,.477,.371,.029,.316,20);
  disk("amberFruit",.477,.371,.031,.269,20);
  for(let i=0;i<3;i++)rect(blue,.48,.215+i*.067,.033,.648,.024);
  for(const [x,y,r] of [[-.89,.015,.494],[-.42,-.084,.606],[.04,.02,.431]]){
    patch(teal,[[x,y,.036],[x+r*.48,y+r,.036],[x+r,y,.036]]);
    patch(light,[[x+.32*r,y+.65*r,.039],[x+.48*r,y+r,.039],[x+.66*r,y+.65*r,.039]]);
  }
  for(const [x,y] of [[-.79,.49],[-.338,.613],[.017,.581],[-.082,.297],[.832,.577]]){
    rect(snow,x,y,.042,.076,.018);
    rect(snow,x,y,.043,.018,.076);
  }
  rect(light,0,-.555,.048,1.735,.024);
  for(const u of [-.465,.465]){
    disk(ink,u,-.229,.05,.331,20);
    disk(gold,u,-.229,.053,.3,20);
    disk(blue,u,-.229,.056,.264,20);
    for(let j=0;j<6;j++){
      const a=j*Math.PI/6,x=.268*Math.cos(a),y=.268*Math.sin(a);
      brace(gold,u-x,-.229-y,u+x,-.229+y,.014,.059);
    }
    disk(ink,u,-.229,.062,.076,10);
  }
  // Two triangles share the seat post. The parcel sits on the back rack.
  for(const [x,y,u,v] of [
    [-.465,-.229,-.187,.156],[-.465,-.229,-.037,-.229],
    [-.037,-.229,-.22,.24],[-.188,.15,.309,.15],
    [-.037,-.229,.333,.09],[.465,-.229,.255,.304],[.255,.304,.411,.345]
  ]){
    brace(ink,x,y,u,v,.078,.065);
    brace(snow,x,y,u,v,.043,.068);
  }
  rect(ink,-.23,.24,.071,.23,.067);
  rect(gold,-.23,.254,.073,.214,.027);
  disk(red,-.037,-.229,.073,.098,12);
  disk(snow,-.037,-.229,.077,.044,8);
  rect(ink,-.569,.263,.071,.449,.376);
  rect(red,-.569,.269,.074,.407,.323);
  rect(snow,-.569,.264,.077,.192,.058);
  rect(snow,-.569,.264,.078,.058,.193);
}

function press(p){
  const {rect,brace,disk}=p;
  for(const s of [-1,1]){
    rect(ink,s*.749,.049,.035,.18,1.215);
    rect(steel,s*.749,.056,.039,.12,1.152);
    rect(light,s*.778,.056,.041,.023,1.152);
    for(let j=0;j<4;j++)brace(ink,s*.81,-.263+j*.15,s*.691,-.194+j*.15,.051,.044);
  }
  rect(ink,0,.562,.047,1.677,.203);
  rect(teal,0,.568,.05,1.62,.107);
  for(let i=-4;i<=4;i++)rect(light,.171*i,.564,.054,.092,.038);
  brace(ink,-.438,.325,.384,.072,.267,.055);
  brace(light,-.438,.325,.384,.072,.173,.06);
  for(let i=0;i<4;i++)brace(blue,-.169+i*.092,.331-i*.028,-.218+i*.092,.164-i*.028,.044,.063);
  disk(ink,-.438,.325,.064,.208,16);
  disk(gold,-.438,.325,.069,.164,16);
  disk(blue,-.438,.325,.072,.107,12);
  disk(hot,-.438,.325,.074,.044,8);
  brace(ink,.011,-.058,.581,-.241,.214,.065);
  brace(steel,.011,-.058,.581,-.241,.162,.068);
  for(let i=0;i<5;i++)brace(ink,.045+.112*i,.015-.036*i,.104+.112*i,-.126-.036*i,.051,.071);
  disk(ink,.384,.072,.075,.128,12);
  disk(red,.384,.072,.079,.083,10);
  rect(snow,.384,.072,.082,.113,.032);
  for(const [x,y] of [[.72,-.209],[.631,-.065],[.676,-.355]])
    brace(hot,.515,-.284,x,y,.038,.075);
  rect(ink,0,-.476,.078,1.692,.217);
  for(const x of [-.573,-.191,.191,.573]){
    rect(light,x,-.476,.081,.324,.152);
    rect(ink,x,-.476,.084,.261,.094);
  }
}

// The painted marks follow the existing paving, then climb the first flight.
// Draw the two edges on each riser so the centre remains plain in the snow.
export function markSnowRoute(m){
  courier(frame(m,-5.72));
  press(frame(m,3.64));
  const p=panel(m,([x,z,y])=>[x,y,z],-1);
  for(let i=0;i<18;i++){
    const z=-10.55+i;
    if(i%8===0){
      p.disk(ink,-7.407,z,.017,.588,16);
      p.disk(gold,-7.407,z,.021,.517,16);
      p.disk(teal,-7.407,z,.025,.407,16);
      p.rect(snow,-7.407,z,.029,.53,.151);
      p.rect(snow,-7.407,z,.03,.151,.53);
    }else{
      for(const s of [-1,1]){
        p.brace(ink,-7.407+s*.34,z-.135,-7.407,z+.111,.185,.016);
        p.brace(gold,-7.407+s*.32,z-.117,-7.407,z+.111,.094,.021);
      }
    }
  }
  const face=panel(m,([z,y,x])=>[x,y,z],1);
  for(let i=0;i<10;i++){
    const x=-7+i*.8,y=.08+.16*i;
    for(const z of [8.618,10.782]){
      p.rect(teal,x+.4,z,y+.036,.789,.325);
      p.rect(gold,x+.156,z,y+.04,.139,.325);
      face.rect(gold,z,y-.024,x-.006,.325,.081);
    }
  }
}
