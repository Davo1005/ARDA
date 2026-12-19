import {panel} from "../../depot/panel.js";

const paint="hoistRed", rope="hoistCord", hub="hoistWheel", enamel="hoistLight", iron="opSlate";
export const winchFinishes={
  [paint]:{color:"#ed4829"},[rope]:{color:"#ffb940"},
  [hub]:{color:"#f89a28"},[enamel]:{color:"#fff4ce"}
};

// The same striped cradle appears on the crew's pinned drawing and below
// the last carriage. The two attachment lines follow the scale of each mount.
function cradle(p){
  for(const s of [-1,1]){
    p.brace(iron,s*.38,.21,s*.87,1.24,.074,.01);
    p.brace(rope,s*.38,.21,s*.87,1.24,.039,.04);
    p.disk(iron,s*.83,1.19,.045,.127,10);
    p.disk(hub,s*.83,1.19,.055,.089,10);
    p.disk(iron,s*.83,1.19,.065,.039,7);
    p.rect(iron,s*.38,.154,.08,.043,.362);
  }
  p.rect(iron,0,.304,.081,.869,.082);
  p.rect(enamel,0,.306,.09,.842,.029);
  p.rect(iron,0,.118,.085,.048,.354);
  p.patch(iron,[[-.55,.075,.1],[.55,.075,.1],[.417,-.28,.1],[-.417,-.28,.1]]);
  p.patch(paint,[[-.507,.044,.11],[.507,.044,.11],[.389,-.227,.11],[-.389,-.227,.11]]);
  for(const x of [-.31,0,.31])p.brace(enamel,x-.05,-.22,x+.05,.04,.093,.12);
}

export function markCradle(m){
  // Keep all three detour pins and the scanner's upper dashed line exposed.
  cradle(panel(m,([x,y,d])=>[4.602+.445*x,1.452+.237*y,-14.305-.05*d],-1));
}

export function hangCradle(m){
  // The fall lines end at the beam below the car, inside the arcade bounds.
  cradle(panel(m,([x,y,d])=>[-15.8+5.38*x,7.53+4.15*y,-.13+2.2*d],1));
}
