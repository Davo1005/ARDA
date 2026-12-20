import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

// Fired ceramic panels in the nine concrete recesses below the kilns.
// The bird flies toward the restored fire. Read the panels from left to right
// while looking east from the deck. The winter light comes from the left.
const ink="qfNight", jade="qfJade", blue="qfBlue", sky="qfSky", red="qfOxide",
      sand="qfBrass", gold="qfHoney", cream="qfIvory", coal="qfCoal";
export const glazes = Object.fromEntries(Object.entries({
  [ink]:"#102839", [blue]:"#15516a", [jade]:"#258488", [sky]:"#97dfce",
  [coal]:"#201e2c", [red]:"#ba4830", [sand]:"#db8135", [gold]:"#ffc45d", [cream]:"#fff0bf"
}).map(([id,color])=>[id,{color}]));

function relief(m, bay){
  const p=panel(m,([x,y,d])=>[-4.8*bay-x,y-3.68,2.115+d*.006],1);
  const {rect,disk,brace}=p;
  const shape=(c,d,points)=>p.patch(c,points.map(([x,y])=>[x,y,d]));
  const lozenge=(c,x,y,r,d)=>shape(c,d,[[x-r,y],[x,y+r],[x+r,y],[x,y-r]]);
  // The enamel sits just above the steel rail. Four pins secure the folded lip.
  rect(ink,0,0,9,4.03,4.12);
  rect(sand,0,0,10,3.84,3.92);
  rect(bay<0?blue:jade,0,0,11,3.73,3.8);
  for(const s of [-1,1])for(const t of [-1,1])lozenge(cream,s*1.785,t*1.816,.067,13);

  const summit=[-.82,-.53,.91,-.65,.24,-.84,.8,-.58,-.14][bay+4];
  const high=bay%2===0 ? .42 : .18;
  shape(ink,14,[[-1.855,-1.87],[-1.855,-.78],[summit,high],[1.855,-.93],[1.855,-1.87]]);
  shape(sky,15,[[summit-.46*(1.85+summit),high-.46*(high+.78)],[summit,high],
    [summit+.38*(1.85-summit),high-.38*(high+.93)],[summit-.04,high-.23]]);
  for(let i=0;i<3;i++) {
    const x=-1.49+i*.33, y=1.25+Math.sin(i+bay)*.18;
    lozenge(cream,x,y,i===1?.103:.052,16);
  }
  for(const s of [-1,1]){
    rect(sky,s*1.26,-1.54,17,.94,.045);
    lozenge(sand,s*.57,-1.54,.085,17);
  }

  if(bay===-4 || bay===4){
    // Matching endstones. The last chimney is relit.
    for(let j=-1;j<=1;j++){
      const x=j*.97, y=j===0?.74:.03;
      rect(coal,x,(y-1.27)/2,19,.83,1.27+y);
      rect(red,x-.07,(y-1.27)/2,20,.58,1.27+y);
      rect(cream,x,y,21,.93,.115);
      rect(ink,x,y+.32,19,.27,.64);
      rect(sand,x,y+.61,20,.36,.13);
      rect(bay>0?gold:ink,x,-.88,21,.37,.62);
    }
  }else if(bay===-3){
    // The sorter locks the line. Two cold rays reach for the next panel.
    disk(ink,0,.28,18,1.29,12);
    shape(coal,19,[[-1.72,.28],[-.74,1.08],[.71,1.08],[1.72,.28],[.71,-.54],[-.71,-.54]]);
    shape(sky,20,[[-1.46,.28],[0,.96],[1.46,.28],[0,-.4]]);
    disk(blue,0,.28,21,.6,12);
    disk(ink,0,.28,22,.43,10);
    lozenge(cream,0,.28,.21,23);
    for(const s of [-1,1]){
      brace(sky,s*.82,1.1,s*1.12,1.41,.083,20);
      brace(sky,s*.71,-.56,s*1.18,-1.14,.086,20);
    }
  }else if(bay===-2){
    for(const s of [-1,1]){
      for(let i=-1;i<=1;i++){
        const y=i*.315-.03;
        brace(ink,s*1.86,y,s*.54,y,.255,18);
        brace(sand,s*1.86,y,s*.58,y,.137,19);
        brace(cream,s*.58,y,s*.38,y-s*.17,.096,19);
      }
      rect(coal,s*1.1,0,20,.34,1.43);
      rect(sky,s*1.18,0,21,.095,1.37);
      shape(red,22,[[s*1.09,s*1.47],[s*.31,s*1.26],[-s*.11,s*.23],[s*.58,s*.66]]);
      brace(gold,s*.75,s*1.27,s*.03,s*.31,.113,23);
    }
  }else if(bay===-1){
    // Two hands support the broken bowl. The split becomes a gold seam.
    shape(coal,18,[[-1.52,.51],[1.52,.51],[.83,-.77],[0,-1.05],[-.83,-.77]]);
    shape(cream,19,[[-1.4,.46],[1.4,.46],[.74,-.64],[-.76,-.64]]);
    rect(red,0,.44,20,3.07,.22);
    for(const s of [-1,1]){
      shape(sand,21,[[s*1.8,-.5],[s*.48,-.86],[s*.26,-1.22],[s*1.48,-1.13]]);
      for(const x of [.48,.91])lozenge(blue,x*s,-.012,.164,21);
      brace(cream,s*.16,.85,s*.51,1.39,.091,23);
    }
    brace(ink,-.18,.56,.14,-.1,.184,22);
    brace(ink,.14,-.08,-.1,-.71,.163,22);
    brace(gold,-.18,.56,.14,-.1,.101,23);
    brace(gold,.14,-.08,-.1,-.71,.092,23);
  }else if(bay===0){
    // Hoopoe, with a curved beak, raised crest and striped flight feathers.
    disk(red,.04,.25,17,1.34,20);
    disk(gold,.04,.25,18,1.14,20);
    shape(coal,20,[[-1.66,-.63],[-.16,.23],[.31,-.43],[-1.33,-1.23]]);
    brace(cream,-1.16,-.35,-.86,-1.04,.196,21);
    for(let i=0;i<4;i++){
      const x=-1.67+i*.32,y=.57+i*.29;
      shape(ink,22+i,[[.33,.06],[-.3,-.16],[x,y-.28],[x-.06,y],[x+.16,y+.11]]);
      brace(cream,x*.77+.018,y*.77,x*.77+.225,y*.77+.087,.099,26);
    }
    shape(sand,27,[[-.97,-.27],[.29,.27],[.93,.23],[.75,-.4],[.07,-.74],[-.56,-.57]]);
    shape(cream,28,[[-.74,-.39],[.26,-.43],[.71,-.32],[.15,-.699]]);
    for(let i=0;i<3;i++){
      const x=-.21+i*.348,y=1.04+.36*Math.sin(i*.95);
      brace(red,.74,.41,x,y,.196,28);
      disk(coal,x,y,29,.129,7);
    }
    disk(sand,.733,.35,30,.41,13);
    disk(ink,.86,.42,31,.117,9);
    disk(cream,.884,.45,32,.049,7);
    shape(ink,31,[[1,.45],[1.38,.32],[1.72,.012],[1.26,.172],[.93,.235]]);
    lozenge(gold,1.54,-.355,.174,32);
  }else if(bay===1){
    // A cut wire becomes three stitches on a fired jar.
    shape(coal,19,[[-.58,1.04],[.58,1.04],[1.16,.03],[.93,-.94],[.52,-1.26],
      [-.52,-1.26],[-.93,-.94],[-1.16,.03]]);
    shape(cream,20,[[-.46,1],[.46,1],[1.035,.03],[.81,-.87],[.44,-1.15],
      [-.44,-1.15],[-.81,-.87],[-1.035,.03]]);
    rect(red,0,1.073,21,1.35,.24);
    rect(blue,0,-.135,21,1.91,.69);
    for(const x of [-.5,0,.5])brace(gold,x-.08,-.37,x+.08,.097,.126,22);
    for(const s of [-1,1])lozenge(sky,s*1.456,.23,.153,23);
  }else if(bay===2){
    for(const s of [-1,1]){
      brace(ink,s*1.73,-1.29,s*.55,.07,.18,21);
      for(let j=0;j<3;j++){
        const x=s*(1.52-j*.324),y=-.89+j*.4;
        shape(cream,22,[[x,y],[x+s*.205,y+.63],[x+s*.378,y+.49]]);
        shape(sand,22,[[x,y],[x-s*.61,y+.08],[x-s*.42,y-.19]]);
      }
    }
    disk(red,0,.695,19,.71,14);
    disk(gold,0,.695,20,.511,14);
    lozenge(cream,0,.695,.315,21);
  }else{
    // The potters carry a coal home.
    disk(sand,0,-.3,19,1.05,14);
    shape(red,20,[[-.97,-.55],[-.65,.736],[.02,1.59],[.62,.68],[1,-.31],[.49,-.97],[-.62,-1]]);
    shape(gold,21,[[-.51,-.57],[.13,.97],[.54,-.32],[.17,-.86],[-.23,-.86]]);
    shape(cream,22,[[-.34,-.67],[.18,.17],[.31,-.61],[.05,-.83]]);
    rect(ink,0,-1.084,24,2.6,.349);
    rect(sand,0,-.934,25,2.95,.145);
  }
}

export function hangFrieze(){
  const m=mesh("quillfire-inlays");
  for(let bay=-4;bay<=4;bay++)relief(m,bay);
  // Same orientation, scale and origin as winterKilns in outer-works.js.
  m.vertices=m.vertices.map(([u,y,z])=>[43-.88*z,.88*y,-21+.88*u]);
  return m;
}
