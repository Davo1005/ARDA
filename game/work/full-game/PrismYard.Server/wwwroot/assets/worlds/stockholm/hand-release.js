import {panel} from "../../depot/panel.js";
import lines from "../../frontlines.json" with {type:"json"};

// Both props face across the canal. Measure the fittings in metres on each
// face so the missing handle on the nursery has the same size as the real one.
const [nursery,lock]=lines.stockholm.cover;
const ink="flRubber", bronze="flCopper", rim="rimeBrass", cloth="rimeTwine", light="rimeLeaf";

function front(m,body,side,offset=0){
  return panel(m,([x,y,d])=>[offset-side*x/body.d,y/body.h,side*d],side);
}

export function emptyClips(m,side){
  const {rect,disk,brace}=front(m,nursery,side,-.243);
  // Paint left unfaded under the ratchet and grip. A strip of the green
  // binding is still caught under the right clip.
  rect(ink,0,.696,.457,.853,.257);
  rect("flIron",0,.696,.46,.828,.23);
  disk("flSteel",-.284,.696,.463,.089,12);
  rect("flSteel",0,.696,.463,.57,.044);
  rect("flSteel",.22,.696,.464,.246,.077);
  for(const x of [-.156,.23]){
    rect(ink,x,.686,.466,.071,.151);
    rect(bronze,x,.679,.47,.054,.13);
    rect(rim,x,.64,.474,.064,.046);
    disk(ink,x,.715,.474,.011,6);
    rect("flFrost",x,.663,.477,.065,.011);
  }
  brace(cloth,.242,.664,.289,.594,.031,.48);
  brace(light,.251,.661,.277,.64,.011,.483);
  brace(cloth,.241,.669,.234,.578,.019,.482);
}

export function handRelease(m,side){
  const {rect,disk,band,brace,patch}=front(m,lock,side);
  // The keeper still pins both gates. Only the first tooth has moved.
  const x=-.657,y=.681;
  rect(ink,x,.743,.409,.067,.104);
  rect(bronze,x,.743,.412,.039,.104);
  rect(rim,x-.008,.743,.414,.009,.104);
  band("flSteel",x,y,.072,.075,.405,.432,12);
  disk(ink,x,y,.433,.076,12);
  for(let j=0;j<12;j++){
    const a=j*Math.PI/6,c=Math.cos(a),s=Math.sin(a);
    brace(bronze,x+.051*c,y+.051*s,x+.085*c,y+.085*s,.021,.435);
  }
  band(rim,x,y,.067,.049,.437,.447,12);
  disk("flIron",x,y,.448,.047);
  // A forged arm with a bound grip slopes up from the socket. Keep the
  // top below the shortest pulse and the bottom clear of the status strip.
  const arm=(mat,u,v,w,d)=>brace(mat,x+u,y+.117*u,x+v,y+.117*v,w,d);
  arm(ink,.035,.632,.074,.45);
  arm(bronze,0,.574,.049,.453);
  arm(rim,.018,.424,.021,.456);
  disk(bronze,x,y,.457,.039,8);
  disk(rim,x,y,.46,.028,6);
  rect(ink,x,y,.463,.026,.009);
  arm(ink,.364,.65,.095,.459);
  arm(cloth,.383,.634,.075,.463);
  for(const u of [.376,.633])arm(rim,u,u+.018,.079,.466);
  for(let j=0;j<6;j++){
    const u=x+.39+.036*j,v=y+.117*(u-x);
    brace(light,u,v-.032,u+.024,v+.037,.011,.468);
  }
  patch(cloth,[[-.066,.72,.47],[-.032,.726,.47],[-.003,.63,.47],[-.045,.655,.47]]);
  brace(light,-.047,.708,-.032,.656,.01,.472);
}
