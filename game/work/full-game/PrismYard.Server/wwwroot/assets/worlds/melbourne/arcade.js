import {box, face, mesh, strut} from "../../depot/geometry.js";

// Enamel shop lettering is laid out in the sign plane so each side reads from its own approach.
const letters = {
  A:["010","101","111","101","101"], B:["110","101","110","101","110"],
  C:["011","100","100","100","011"], D:["110","101","101","101","110"],
  E:["111","100","110","100","111"], G:["111","100","101","101","111"],
  H:["101","101","111","101","101"], M:["10001","11011","10101","10001","10001"],
  X:["101","101","010","101","101"], Y:["101","101","010","010","010"], " ":["0","0","0","0","0"],
  I:["111","010","010","010","111"], K:["101","101","110","101","101"],
  L:["100","100","100","100","111"], N:["1001","1101","1011","1001","1001"],
  O:["010","101","101","101","010"], P:["110","101","110","100","100"],
  R:["110","101","110","101","101"], S:["011","100","010","001","110"],
  T:["111","010","010","010","010"], W:["10001","10001","10101","10101","01010"]
};
export function sign(model,word,pitch,point) {
  const patterns=[...word].map(c=>letters[c]);
  let start=-(patterns.reduce((sum,rows)=>sum+rows[0].length+1,0)-1)*pitch/2;
  for(const rows of patterns) {
    rows.forEach((bits,row)=>{
      for(const run of bits.matchAll(/1+/g)) {
        const left=start+run.index*pitch, right=left+run[0].length*pitch;
        const top=(2.5-row)*pitch;
        face(model,"ecru",[[left,top],[right,top],[right,top-pitch],[left,top-pitch]].map(([u,v])=>point(u,v)));
      }
    });
    start+=(rows[0].length+1)*pitch;
  }
}

export function glasswingArcade() {
  const hall = mesh("melbourne-glasswing-arcade");
  const center = -9, span = 3.08;
  function archPoint(angle, z) {
    return [center + span * Math.cos(angle), 4.25 + 1.9 * Math.sin(angle), z];
  }

  // Six glazed bays. The slim open ridge and rooflights leave bright bands between the ribs.
  for (let bay = 0; bay < 6; bay++) {
    const south = -10 + bay * (20 / 6), north = south + 20 / 6;
    for (let section = 0; section < 10; section++) {
      const a = Math.PI * section / 10, b = Math.PI * (section + 1) / 10;
      if (section !== 4 && section !== 5) {
        face(hall, (bay + section) % 4 === 0 ? "glint" : "skylight",
          [archPoint(a, south), archPoint(b, south), archPoint(b, north), archPoint(a, north)]);
      }
      strut(hall, "green", archPoint(a, south), archPoint(b, south), .13, .17);
      if (bay === 5) strut(hall, "green", archPoint(a, north), archPoint(b, north), .13, .17);
      if (bay === 0 && section < 10) {
        strut(hall, "mint", archPoint(a, -10.14), archPoint(b, -10.14), .10);
      }
    }
    for (const side of [-1, 1]) {
      const x = center + side * 3, front = x - side * .045, mid = (south + north) / 2;
      // Display glazing, a lined backing panel and a shallow shop awning between each cast column.
      // The open counters of three east shops reveal the lower floor from
      // the raised street gallery. Their end panes still frame the displays.
      const openCounter=side===1 && [1,3,4].includes(bay);
      if(openCounter){
        for(const edge of [-1,1]){
          box(hall,"pane",front,1.68,mid+edge*1.19,.06,2.48,.31);
        }
      }else{
        box(hall,"ink",front,1.68,mid,.08,2.83,2.93);
        box(hall,"pane",front-side*.06,1.68,mid,.03,2.48,2.67);
      }
      const shop=(bay+(side===1?1:0))%3;
      const panelX=front-side*.119;
      const title=["BOOKS","TEA","INK"][shop];
      box(hall,"green",panelX,3.49,mid,.045,.44,2.42);
      sign(hall,title,.051,(u,v)=>[panelX-side*.029,3.49+v,mid-side*u]);
      // Shelves, book jackets, tea tins and paper prints break up the reflected glazing.
      for(let shelf=0;shelf<2;shelf++) {
        const base=.89+shelf*.64;
        box(hall,"copper",panelX,base,mid,.13,.055,2.59);
        for(let item=0;item<5;item++) {
          const offset=mid+(item-2)*.44;
          const colour=["coral","pollen","jade","chalk","plum"][(item+bay+shelf)%5];
          const height=(shop===1?.24:.34)+((item+bay)%3)*.045;
          box(hall,colour,panelX-side*.065,base+height/2+.028,offset,.05,height,shop===0?.16:.29);
          box(hall,shop===1?"gold":"ecru",panelX-side*.095,base+height*.72,offset,.018,.027,shop===0?.15:.26);
        }
      }
      for (const offset of [-.87, 0, .87]) {
        box(hall, "copper", front - side * .09, 1.68, mid + offset, .035, 2.46, .045);
      }
      box(hall, "shell", front - side * .1, .52, mid, .14, .26, 2.78);
      box(hall, bay % 2 ? "green" : "copper", front - side * .22, 3.07, mid, .39, .18, 2.98);
      box(hall, "ecru", front - side * .03, 3.52, mid, .09, .58, 2.92);
      box(hall, "green", x, 2.1, south + .12, .16, 4.2, .19);
      box(hall, "gold", x, 3.98, south + .12, .29, .16, .32);
      strut(hall, "green", [x,3.63,south], [x-side*.61,4.61,south], .075);
    }
    // Long, raking pools of skylight cross the original terrazzo inlay. The
    // shallow penumbra and rib shadow share the roof's six-bay spacing.
    const shaft=(material,y,left,right,lead,trail)=>{
      const x1=center+left,x2=center+right;
      face(hall,material,[[x1,y,south+lead],[x1,y,south+trail],
        [x2,y,south+trail+.94],[x2,y,south+lead+.94]]);
    };
    shaft("softFloor",.017,-2.94,2.46,.31,1.91);
    shaft("warmFloor",.019,-2.94,2.39,.45,1.78);
    shaft("softFloor",.021,-2.94,2.39,1.14,1.20);
    // Brass diamonds inlaid into the sheltered terrazzo floor.
    const mid = (south + north) / 2;
    face(hall, "umber", [[center-.68,.032,mid],[center,.032,mid+.96],[center+.68,.032,mid],[center,.032,mid-.96]]);
    face(hall, "gold", [[center-.37,.036,mid],[center,.036,mid+.54],[center+.37,.036,mid],[center,.036,mid-.54]]);
  }
  for (const side of [-1,1]) {
    const z = side * 10.06;
    // A masonry archivolt stands proud of the glass shell. The inset soffit
    // is visible from the pavement and disappears overhead at the threshold.
    const arch=(a,height,radius,offset)=>[center+radius*Math.cos(a),
      4.25+height*Math.sin(a),z+side*offset];
    for(let segment=0;segment<17;segment++){
      const a=segment*Math.PI/17,b=(segment+1)*Math.PI/17;
      const key=segment===8, depth=key?.36:.27;
      face(hall,key?"ecru":"sandstone",[arch(a,1.9,3.08,depth),arch(b,1.9,3.08,depth),
        arch(b,key?2.34:2.23,3.41,depth),arch(a,key?2.34:2.23,3.41,depth)]);
      face(hall,"jambShade",[arch(a,1.9,3.08,-.29),arch(b,1.9,3.08,-.29),
        arch(b,1.9,3.08,depth),arch(a,1.9,3.08,depth)]);
      strut(hall,"patina",arch(a,2.26,3.44,.17),arch(b,2.26,3.44,.17),.09);
    }
    for(const edge of [-1,1]){
      const x=center+edge*3.32;
      box(hall,"blueTile",x,.52,z,.53,1.04,.63);
      box(hall,"sandstone",x,2.55,z,.50,3.02,.56);
      for(const y of [1.03,3.87,4.16]) box(hall,"cornice",x,y,z,.64,.15,.73);
    }
    box(hall,"green", center,4.36,z,6.16,.23,.18);
    box(hall,"green",center,4.57,z+side*.09,3.46,.48,.10);
    sign(hall,"GLASSWING",.081,(u,v)=>[center-side*u,4.57+v,z+side*.154]);
    // A pair of wing-shaped ceramic tympanum panels above each open threshold.
    for (const wing of [-1,1]) {
      const panel = [[.08,4.57],[2.56,4.57],[2.30,5.14],[1.46,5.60],[.46,5.81]];
      face(hall,"ecru",panel.map(([u,y])=>[center+wing*u,y,z+side*.06]));
      for (let i=0;i<3;i++) {
        const x = center + wing * (.46 + i*.46);
        strut(hall,"copper",[center+wing*.14,4.64,z+side*.09],[x,5.44-i*.17,z+side*.09],.055);
      }
    }
  }
  return hall;
}
