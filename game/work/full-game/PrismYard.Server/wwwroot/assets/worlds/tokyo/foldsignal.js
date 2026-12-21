import {box} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="postShadow", blue="postBlue", cream="postIvory", sand="postFlap";
const gold="postGold", red="postReject", wax="postWax", light="postClear";
const rim="flSteel", dark="flIron", edge="flAluminium";

// One sheet over the western chain drive. The direction of the folded
// bird follows the hand-delivery drawer on both sides of the railway.
function flight(p, inbound) {
  p.rect(blue,0,0,.275,3.91,.838);
  p.disk(red,.46,.035,.28,.35,24);
  if (!inbound) p.disk(blue,.355,.094,.283,.27,20);

  // Postmark waves run under the tail, with gaps where the ink ran out.
  for (let i=-1; i<=1; i++) {
    const y=i*.167;
    p.brace(sand,-1.87,y-.06,-1.49,y+.041,.047,.281);
    p.brace(sand,-1.49,y+.041,-1.24,y,.047,.281);
    if (i!==1) p.brace(sand,-1.18,y-.012,-.79,y+.014,.047,.281);
  }
  // Set the tail behind the far wing and lift the near wing at the crease.
  // Separate the overlapping paper layers even at an oblique angle.
  const fold=(material,...vertices)=>p.patch(material,vertices.map(([x,y])=>[x,y,.29]));
  const tail=[-1.33,.277], back=[-.45,.089], body=[-.104,-.232];
  const knee=[.078,-.052], wing=inbound ? [-.677,.395] : [-.925,.344];
  const neck=[.295,-.105], head=[.644,.242], beak=[.996,.142];
  p.patch(sand,[tail,back,body].map(([x,y])=>[x,y,.284]));
  p.patch(gold,[back,[-.204,.336],knee].map(([x,y])=>[x,y,.287]));
  fold(cream,wing,knee,body);
  fold(sand,body,knee,neck);
  fold(gold,body,neck,[.145,-.32]);
  fold(cream,neck,head,[.741,.119]);
  fold(gold,head,beak,[.741,.119]);
  fold(cream,neck,[.741,.119],[.145,-.32]);
  p.brace(ink,wing[0],wing[1],knee[0],knee[1],.024,.295);

  // The V on the wax matches the seal clipped to the courier truck.
  p.brace(gold,.984,.142,1.159,-.045,.025,.299);
  p.rect(ink,1.27,-.096,.3,.645,.414);
  p.rect(sand,1.27,-.096,.303,.574,.35);
  p.patch(cream,[[.983,.079,.31],[1.557,.079,.31],[1.27,-.151,.31]]);
  p.disk(wax,1.27,-.131,.314,.118,12);
  p.disk(gold,1.27,-.115,.317,.101,12);
  for (const s of [-1,1]) p.brace(ink,1.27,-.157,1.27+s*.072,-.092,.032,.32);
}

function inspection(p, inbound) {
  p.rect(ink,0,0,.275,3.91,.838);
  for (const s of [-1,1]) {
    // Scanner jaws carry their own plates and a vertical light strip.
    p.patch(blue,[[s*.48,.01,.279],[s*.811,.342,.279],[s*1.84,.342,.279],
      [s*1.84,-.342,.279],[s*.811,-.342,.279]]);
    for (let i=0; i<8; i++) {
      const u=s*(.902+i*.116);
      p.rect(ink,u,0,.284,i%3===0?.087:.047,.496);
      p.rect(i===3?red:light,u,s*.061,.289,i%3===0?.075:.035,i===3?.416:.183);
    }
    p.brace(edge,s*.405,.278,s*.751,.278,.037,.293);
    p.brace(edge,s*.751,.278,s*.751,-.278,.037,.293);
    p.brace(edge,s*.751,-.278,s*.405,-.278,.037,.293);
  }
  // Faceted lens and iris echo the physical scanner directly below it.
  const eye=inbound ? light : red;
  p.disk(dark,0,0,.283,.4,12);
  p.band(edge,0,0,.387,.304,.285,.314,12);
  p.disk(blue,0,0,.315,.304,12);
  p.disk(eye,0,0,.318,.228,12);
  p.disk(ink,0,0,.321,.13,10);
  p.disk(cream,-.056,.075,.324,.045,8);
  for (const s of [-1,1]) p.rect(eye,s*.493,0,.296,.43,.041);
}

// Match the overhead sign at walking height. Both stencils sit between the
// existing column flanges, above the western parcel manifest.
function pier(m, side, manual) {
  const x=manual ? -8.6 : 8.6;
  const p=panel(m,([u,v,d])=>[x-side*u,3.135+v,3+side*(3.27+d)],side);
  p.rect(ink,0,0,.012,.754,1.07);
  p.rect(manual?gold:light,0,.431,.016,.671,.099);
  p.rect(manual?blue:dark,0,-.041,.017,.668,.758);
  if (manual) {
    p.rect(sand,0,.016,.021,.561,.387);
    p.patch(cream,[[-.28,.209,.026],[.28,.209,.026],[0,-.006,.026]]);
    p.disk(wax,0,-.021,.031,.126,12);
    p.disk(gold,0,-.009,.034,.108,12);
    for (const k of [-1,1]) p.brace(ink,0,-.053,k*.074,.018,.036,.04);
  } else {
    p.disk(edge,0,.018,.022,.249,12);
    p.disk(blue,0,.018,.025,.211,12);
    p.disk(light,0,.018,.028,.127,12);
    p.disk(ink,0,.018,.03,.065,10);
    p.rect(light,0,-.274,.035,.531,.036);
  }
}

export function foldsignal(m, side) {
  const z=3+side*3.57;
  for (const x of [-5.49,5.49]) {
    const manual=x<0;
    const p=panel(m,([u,v,d])=>[x-side*u,4.984+v,z+side*d],side);
    // Bolt to the existing chain drive, behind the trolley's wheel rims.
    // Keep the lamps, the 07 sign and the entire train window line exposed.
    box(m,dark,x,4.984,z+side*.218,4.08,.962,.096);
    p.rect(manual?gold:edge,0,0,.271,3.988,.906);
    if (manual) flight(p,side<0);
    else inspection(p,side<0);
    for (const s of [-1,1]) {
      p.rect(rim,s*1.955,0,.302,.083,.956);
      for (const v of [-.32,.32]) p.rect(edge,s*1.955,v,.307,.04,.045);
    }
    pier(m,side,manual);
  }
}
