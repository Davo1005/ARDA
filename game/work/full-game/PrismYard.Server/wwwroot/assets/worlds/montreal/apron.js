import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const iron="darkIron",teal="enamel",steel="canopyEdge",ink="spInk",gold="spGold",ice="spIce",snow="spSnow",red="spRed";
const tau=Math.PI*2;

// A punched stock wheel, snipped wire and a red splice. Enamel is in
// millimetres above the folded panels. All decoration lives on the stand.
function motif(p,r,w,center=0){
  const {disk,brace,rect}=p;
  for(const s of [-1,1]){
    for(let j=-1;j<=1;j++){
      brace(j===0?snow:ice,center+r*1.19*s,j*.034,(w-.085*Math.abs(j))*s,j*.034,.013,1);
    }
    rect(gold,(w-.055)*s,0,2,.077,.022);
    brace(gold,(w-.075)*s,-.02,(w-.058)*s,.02,.013,3);
    for(const y of [-1,1])disk(gold,w*s,.111*y,2,.013,7);
  }
  for(let i=0;i<5;i++){
    const u=r*Math.cos(i*tau/10),v=r*Math.sin(i*tau/10);
    brace(gold,center-u,-v,center+u,v,r*.26,2);
  }
  disk(gold,center,0,3,r*.85,20);
  disk(ink,center,0,4,r*.64,20);
  for(let i=0;i<3;i++){
    const u=r*.62*Math.cos(i*tau/6),v=r*.62*Math.sin(i*tau/6);
    brace(snow,center-u,-v,center+u,v,r*.10,5);
  }
  disk(red,center,0,6,r*.34,12);
  disk(snow,center,0,7,r*.155,10);
}
function repair(m){
  // The rotating wheels stay in front of a wire stock rack, with open
  // space between its rails. The low splash apron catches chain oil.
  const x=20.5,z=10.499;
  for(const s of [-1,1]){
    const u=x+s*1.003;
    box(m,steel,u,.66,z,.072,1.236,.080);
    box(m,iron,u,.076,z,.084,.098,.43);
    for(const h of [.24,.59,.87,1.06,1.25]){
      box(m,"brass",u,h,z,.082,.057,.09);
      if(s>0){
        const cap=panel(m,([a,b,d])=>[u+.041+d*.0004,h+b,z+a],-1);
        cap.disk(iron,0,0,1,.017,6);
        cap.disk(gold,0,0,2,.008,6);
      }
    }
  }
  box(m,teal,x,.415,z,2.02,.36,.069);
  for(const h of [.235,.595])box(m,iron,x,h,z,2.02,.032,.074);
  for(const h of [.87,1.06,1.25]){
    box(m,h===1.06?"brass":steel,x,h,z,2.025,h===1.06 ? .048 : .031,.043);
  }
  for(const side of [-1,1]){
    const p=panel(m,([u,v,d])=>[x-u*side,.415+v,z+side*(.0345+.00038*d)],-1);
    motif(p,.134,.89,side>0?-.268:0);
    for(const v of [-1,1])p.rect(gold,0,v*.147,1,1.87,.009);
  }
}

function tray(m){
  // Portable tool case on the free end of the bench. Shallow front lip,
  // deep enamel back and a line of upright spoke keys inside the tray.
  const x=24.45,z=10.677;
  box(m,steel,x,.974,z,.96,.041,.278);
  box(m,teal,x,1.13,z-.106,.962,.327,.04);
  box(m,iron,x,1.294,z-.106,.965,.022,.046);
  box(m,"brass",x,1.271,z-.129,.937,.009,.007);
  box(m,teal,x,1.04,z+.115,.963,.13,.042);
  for(const s of [-1,1]){
    box(m,steel,x+.462*s,1.13,z,.042,.336,.22);
    box(m,"brass",x+.462*s,1.3,z,.045,.018,.24);
    for(const v of [-1,1])box(m,iron,x+.45*s,1.055,z+v*.08,.044,.16,.044);
  }
  for(let i=-3;i<=3;i++){
    const height=.14+.025*((i+3)%3);
    box(m,iron,x+.108*i,1.074,z,.016,.158,.016);
    box(m,i===0?red:"timber",x+.108*i,1.05+height*.5,z,.042,height,.073);
    box(m,"brass",x+.108*i,1.04+height,z,.044,.022,.074);
  }
  const p=panel(m,([u,v,d])=>[x+u,1.127+v,z-.126-.00048*d],-1);
  motif(p,.112,.40);
  const badge=panel(m,([u,v,d])=>[x-.483-d*.00048,1.127+v,z-u],-1);
  badge.disk(ink,0,0,1,.092,18);
  badge.disk("spBlue",0,0,2,.076,18);
  badge.rect(snow,0,0,3,.097,.032);
  badge.rect(snow,0,0,4,.032,.097);
}

export function apron(){
  const m=mesh("frostwheel-apron");
  m.decoration=true;
  repair(m);
  tray(m);
  return m;
}
