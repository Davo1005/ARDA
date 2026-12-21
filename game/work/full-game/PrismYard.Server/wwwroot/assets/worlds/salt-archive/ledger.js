import {threadwell} from "./threadwell.js";
import {watermarkFinishes,foldedCopy,scanningDie} from "./watermark.js";
import {box,instance,mesh,strut} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";
import {bindCase,fitDrawer} from "./counterfoil.js";
import lines from "../../frontlines.json" with {type:"json"};

const ink="lgInk",sand="lgSalt",paper="lgPaper",ochre="lgOchre",binding="lgRed";
const glass="lgGlass",blue="lgRead",amber="lgGap",fold="lgFold",brass="lgLatch";
const finishes={...watermarkFinishes,
  cfSeal:{color:"#bd3020"},cfLens:{color:"#fbf3c8"},
  cfReject:{color:"#ff971b"},cfPunch:{color:"#53f1ff"},
  [ink]:{color:"#101e29"},[glass]:{color:"#284052"},[sand]:{color:"#fff5ce"},
  [paper]:{color:"#fff2bc"},[ochre]:{color:"#dc9342"},[binding]:{color:"#bd3923"},
  [blue]:{color:"#54efff"},[amber]:{color:"#ffac23"},[fold]:{color:"#ffe3a1"},
  [brass]:{color:"#e4a251"}
};

// The same slot is absent on both readers and both sides of the case.
// Count from the observer's left, even on the reverse face.
const missing=(col,row)=>col===2 && row===1;
function readout(p,pitch,step,d,fraction=.74){
  for(let row=0;row<3;row++)for(let col=0;col<4;col++){
    const x=(col-1.5)*pitch,y=(1-row)*step;
    if(missing(col,row)){
      p.rect(amber,x,y,d,pitch*(fraction+.04),step*.8);
      p.rect(ink,x,y,d+.004,pitch*fraction*.566,step*.42);
    }else{
      p.rect(blue,x,y,d,pitch*fraction,step*.72);
    }
  }
}

// Inset into the octagonal drum caps on the field radio, clear of the copy.
function tuneRadio(m,side){
  for(const [x,angle] of [[.045,-.86],[.12,.24],[.27,1.16]]){
    const p=panel(m,([u,v,d])=>[x+u*.021,.632+v*.033,side*d],side);
    p.disk("flCopper",0,0,.3996,.89,8);
    p.patch(brass,[[-.89,0,.4004],[-.629,.629,.4004],[0,.89,.4004],[.629,.629,.4004],[.89,0,.4004]]);
    p.disk(ink,0,0,.4012,.65,8);
    p.brace(sand,0,0,.73*Math.sin(angle),.73*Math.cos(angle),.24,.4021);
    p.disk(brass,0,0,.403,.18,8);
  }
}

function peaks(m){
  // A cloth patch between the radio straps. The red register rests in a
  // cut between the salt heaps, with a ribbon hanging out of its pages.
  for(const side of [-1,1]){
    tuneRadio(m,side);
    // At the signed close view the front strap is out of frame. A smaller
    // label sits to the right of the three tuning bands on that side.
    const copyAt=(x,y,z,w,h)=>foldedCopy(m,([u,v,d])=>
      [x-side*u*w,y+v*h,side*(z+d*.0014)],side,Math.min(1,h*1.85/(w*2.75)));
    // The first sheet lies under the dial. Its full-size carbon copy is
    // fastened to the solid service box, clear of the painted chevrons.
    copyAt(.17,.679,.37025,.257,.109);
    copyAt(.372,.398,.45125,.126,.221);
    const p=panel(m,([u,v,d])=>side>0
      ? [-.272-u/2.75,.76+v/1.85,d/1.2]
      : [.294+u*.116,.775+v*.215,-.401-(d-.515)*.39],side);
    p.rect(ink,0,0,.515,.615,.547);
    for(const s of [-1,1]){
      p.rect(ochre,0,s*.247,.52,.59,.019);
      p.rect(ochre,s*.282,0,.52,.013,.485);
      const tip=s*.15;
      p.patch(sand,[[tip,.18,.526],[tip-.124,-.057,.526],[tip+.124,-.057,.526]]);
      p.patch(ochre,[[tip,.18,.529],[tip+.045,-.057,.529],[tip+.124,-.057,.529]]);
    }
    p.rect(binding,0,-.089,.534,.32,.145);
    p.rect(paper,.02,-.09,.536,.254,.083);
    p.rect(ochre,.02,-.089,.539,.243,.013);
    p.rect(binding,-.052,-.132,.541,.034,.155);
    p.patch(ink,[[-.072,-.21,.543],[-.032,-.21,.543],[-.052,-.182,.543]]);
    for(const s of [-1,1])p.rect(sand,.211*s,-.137,.528,.063,.024);
  }
}

function drawers(m){
  // The scanner occupies the column at the end of this five-bay case.
  // Preserve its handwriting and keep every fitting inside the handle depth.
  const pitch=.85/5;
  for(const side of [-1,1]){
    const p=panel(m,([x,y,d])=>[x,y,side*d],side);
    // A folded proof sits under the cabinet cap, directly above the one
    // dark drawer. Its full-size impression follows it onto a drawer front.
    const proofAt=(x,y,z,w,h)=>foldedCopy(m,([u,v,d])=>
      [x-side*u*w,y+v*h,side*(z+d*.0015)],side,Math.min(1,h*1.85/(w*3.35)));
    proofAt(side*.029,.949,.49125,.262,.09);
    const leftBay=side<0?1:3;
    const leaf=-.425+(leftBay+.50)*pitch;
    proofAt(leaf-side*.051,.482,.450,.064,.191);
    for(let col=0;col<4;col++)for(let row=0;row<3;row++){
      const bay=side<0?col:4-col;
      const x=-.425+(bay+.48)*pitch,y=.16+row*.235;
      if(!missing(col,row)){
        // Two short slanting pen strokes complete the existing ruled tag.
        const l=x-.052+(row%2)*.004;
        p.brace(ink,l,y+.129,l+.006,y+.151,.004,.462);
        p.brace(ink,l+.048,y+.132,l+.055,y+.148,.003,.462);
        continue;
      }
      p.rect(glass,x,y+.108,.459,.157,.207);
      p.rect(ink,x,y+.108,.461,.143,.178);
      p.rect(brass,x,y+.185,.464,.139,.009);
      p.rect(brass,x,y+.03,.464,.139,.009);
      // A folded corner is trapped under the old pull. The wax seal
      // matches the cloth register stitched to the field radio.
      const u=(a,b,d)=>[x-side*a,y+b,d];
      p.patch(paper,[u(-.05,.072,.466),u(.043,.072,.466),u(.054,.163,.466),
        u(-.025,.157,.466),u(-.047,.121,.466)]);
      p.patch(fold,[u(-.047,.121,.468),u(-.025,.157,.468),u(-.025,.121,.468)]);
      for(let i=0;i<3;i++)p.rect(glass,x+side*.007,y+.093+.018*i,.47,.035-.004*i,.005);
      p.rect(binding,x-side*.029,y+.115,.472,.012,.088);
      p.rect(brass,x,y+.057,.488,.088,.026);
      p.rect(ink,x,y+.057,.49,.064,.009);
      for(const s of [-1,1])p.rect(brass,x+s*.058,y+.132,.466,.004,.013);
    }
  }
}

function chargeBank(m){
  // Paint each return on a separate cell stack so the air gaps in the
  // original case still show players passing behind it. One stack stays live.
  for(const s of [-1,1]){
    const p=panel(m,([u,v,d])=>[-s*(.0765+u/3.1),.752+v/1.3,s*d/1.2],s);
    const pitch=.153*3.1;
    for(let col=0;col<4;col++){
      const x=(col-1.5)*pitch;
      p.rect(glass,x,0,.462,.351,.49);
      p.rect(ink,x,0,.465,.327,.465);
    }
    readout(p,pitch,.146,.468,.586);
    // The central header is a continuous rail; the equipment below it
    // remains open between stacks. The split dies never bridge those gaps.
    for(const j of [-1,1]){
      scanningDie(m,([u,v,d])=>[-s*(j*.069+u*.112),.951+v*.131,s*(.4293+d*.0014)],s,j);
    }
    for(const [col,hand] of [[1,-1],[3,1]]){
      const x=(col-1.5)*pitch;
      scanningDie(m,([u,v,d])=>[-s*(.0765+(x+u*.236)/3.1),.752+v*.129/1.3,s*(.4686+d*.0014)/1.2],s,hand);
    }
  }
}

function receiver(m){
  // The optical pickup is untouched. Two clamps carry a separate readout
  // below it. The instance turns toward the archive lane on the east.
  box(m,"flSteel",0,0,0,4.034,2.092,.24);
  for(const s of [-1,1]){
    strut(m,"flIron",[s*1.55,-.849,-.113],[s*1.3,-1.24,-.72],.146);
    strut(m,"flIron",[s*1.55,.854,-.113],[s*.926,1.373,-1.455],.132);
    box(m,"flCopper",s*1.874,0,.128,.08,1.903,.056);
    m.faces.splice(m.faces.length-6,1); // Back of the strip sits inside the steel plate.
  }
  const p=panel(m,([x,y,d])=>[-x,y,d],1);
  p.rect(ink,0,0,.125,3.602,1.929);
  readout(p,.89,.611,.132);
  for(const [col,hand] of [[1,-1],[3,1]]){
    const x=(col-1.5)*.89;
    scanningDie(m,([u,v,d])=>[-x-u*.603,v*.515,.133+d*.003],1,hand);
  }
  // The dish has a solid brass pickup mount behind its sight. Its face
  // carries the matched pair, well inside the existing roof silhouette.
  for(const hand of [-1,1]){
    scanningDie(m,([u,v,d])=>[hand*.253+u*.47,1.488+v*.84,-1.509+d*.002],1,hand);
  }
  for(const s of [-1,1])for(const t of [-1,1])
    p.rect(sand,s*1.873,t*.838,.159,.122,.081);
}

export function withLedger(scene){
  const meshes=[...scene.meshes],instances=[...scene.instances];
  const cover=lines["salt-archive"].cover;
  const mount=({x,z,w,h,d})=>[x,0,z,0,[w,h,d]];
  // Keep the bank and cabinet together in the static material ranges.
  for(const [id,build,placement] of [
    ["bank",chargeBank,mount(cover[1])],["case",drawers,mount(cover[6])],
    ["reader",receiver,[10.36,6.19,2.58,Math.PI/2]],["radio",peaks,mount(cover[0])]
  ]){
    const m=mesh("archive-register-"+id);
    build(m);
    if(id==="case")fitDrawer(m,cover[6].w);
    meshes.push(m);
    instances.push(instance(m.id,...placement));
  }
  return {...scene,bindCase,threadwell,meshes,instances,materials:{...scene.materials,...finishes}};
}
