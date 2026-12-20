import {panel} from "../../depot/panel.js";

const paint={
  hbNight:{color:"#102836"},hbBell:{color:"#f8b348"},hbEdge:{color:"#af6138"},
  hbSnow:{color:"#fff0bf"},hbStar:{color:"#fff296"},hbCold:{color:"#61ebfb"},
  hbLead:{color:"#31869b"},hbRay:{color:"#ffb334"},hbFocus:{color:"#b1fafa"}
};

// The hand-cut badge is shared by the transmitter, the powered rescue
// case and the stranded cabin. Two snow crests frame a four-point star.
function badge(p){
  function blank(mat,w,h,d){
    const r=.133;
    p.patch(mat,[[-w,-h+r,d],[-w+r,-h,d],[w-r,-h,d],[w,-h+r,d],
      [w,h-r,d],[w-r,h,d],[-w+r,h,d],[-w,h-r,d]]);
  }
  blank("hbBell",1,.49,0);
  blank("hbNight",.952,.437,.1);
  for(const s of [-1,1]){
    const at=(x,y,d)=>[s*x,y,d];
    p.patch("hbBell",[at(.11,-.214,.2),at(.50,.215,.2),at(.87,-.214,.2)]);
    p.patch("hbEdge",[at(.50,.214,.3),at(.87,-.214,.3),at(.55,-.214,.3)]);
    p.patch("hbSnow",[at(.338,.039,.4),at(.50,.237,.4),at(.52,.101,.4)]);
    p.patch("hbSnow",[at(.50,.237,.4),at(.672,.016,.4),at(.52,.101,.4)]);
    p.patch("hbStar",[at(0,.377,.4),at(.083,.156,.4),at(.256,.083,.4),at(0,.083,.4)]);
    p.patch("hbStar",[at(0,.083,.4),at(.256,.083,.4),at(.083,.001,.4),at(0,-.181,.4)]);
  }
  for(const n of [-1,0,1])p.rect("hbRay",n*.492,-.324,.4,n?.18:.48,.091);
}

function fieldSet(radio,battery,side){
  // Fit both dies to the actual gaps between the radio knobs and above
  // the lit blue case. Depth is in metres before the cover is scaled.
  badge(panel(radio,([u,v,d])=>[(.636+u*.151)/3.25,(.915+v*.136)/1.45,
    side*(.439+d*.005)/1.15],side));
  badge(panel(battery,([u,v,d])=>[(-1.14+u*.176)/3.8,(1.578+v*.117)/1.85,
    side*(.353+d*.005)/.75],side));
  const p=panel(battery,([x,y,z])=>[x/3.8,y/1.85,side*z/.75],side);
  for(const s of [-1,1]){
    const x=-1.14+s*.267;
    for(const y of [.746,.791,.837])p.brace("hbBell",x-.033,y,x+.033,y+.02,.019,.373);
    p.disk("hbBell",x,.671,.373,.03,8);
    p.brace("hbNight",x-.016,.663,x+.016,.679,.01,.374);
  }
}

function reader(m,side){
  const p=panel(m,([x,y,z])=>[x/3.6,y/1.9,side*z/1.15],side);
  // Below the preserved amber readout the automatic circuit requests
  // three even pulses. Cold leads run back to the iris on either side.
  for(const s of [-1,1]){
    const x=s*.889;
    p.rect("hbNight",x,1.158,.466,.433,.119);
    for(const n of [-1,0,1])p.rect("hbCold",x+.126*n,1.158,.468,.069,.061);
    p.brace("hbLead",x-s*.216,1.158,s*.554,1.158,.028,.464);
    p.brace("hbLead",s*.554,1.158,s*.357,1.311,.028,.464);
    for(const y of [-1,1]){
      p.brace("hbFocus",s*.375,1.389+y*.049,s*.355,1.389+y*.133,.026,.497);
    }
  }
}

function carriage(m,side,x,foot,z){
  const wall=([u,v,d])=>[x+u,foot+v,z+side*d];
  badge(panel(m,([u,v,d])=>wall([-.896+u*.531,.751+v*.399,1.156+d*.009]),side));
  const p=panel(m,wall,side);
  // A red cuff holds the coiled lamp lead against the end window.
  const loop=[[.9,1.79],[1.13,1.663],[1.186,1.454],[1.404,1.317],
    [1.644,1.424],[1.653,1.644],[1.5,1.757],[1.327,1.666],[1.331,1.497],[1.474,1.46]];
  for(let i=1;i<loop.length;i++)p.brace("hbBell",...loop[i-1],...loop[i],.034,1.187);
  p.brace("hbEdge",1.345,1.301,1.51,1.403,.104,1.188);
  p.brace("hbSnow",1.386,1.32,1.412,1.405,.032,1.19);
  p.brace("hbSnow",1.436,1.293,1.46,1.374,.032,1.19);
}

export function withHighbeam(scene){
  function fitLantern(m,models,x,foot,z){
    // The relay mesh is built in order, ending with the car and its fittings.
    m.carStart=m.faces.length;
    scene.fitLantern(m,models,x,foot,z);
    const fixture=id=>models.find(model=>model.id===id);
    for(const side of [-1,1]){
      fieldSet(fixture("frontline-salvage"),fixture("frontline-screen-1"),side);
      reader(fixture("frontline-foundry"),side);
      carriage(m,side,x,foot,z);
    }
  }
  return {...scene,fitLantern,materials:{...scene.materials,...paint}};
}
