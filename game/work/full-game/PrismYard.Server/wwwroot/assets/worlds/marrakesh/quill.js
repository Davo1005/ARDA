import {panel} from "../../depot/panel.js";

export const quillFinishes={
  qlQuill:{color:"#d48a30"},qlBarb:{color:"#fff0bc"},
  qlCopy:{color:"#82ffe5"},qlComb:{color:"#dda4df"},qlEdge:{color:"#675049"}
};

// The dyers used two metals on the jar. Broader bands flank the notch
// and stop at its lip, leaving the blue ground open down to the stem.
function inlayBarb(p,sign,index,a,b,c,e){
  if(sign===1 && (index===2 || index===4)){
    const [u,v]=index===2 ? b : a;
    const [x,y]=index===2 ? c : e;
    const d=index===2 ? -1 : 1;
    p.patch("flSignal",[[u,v,.87],[u+d*.046,v+d*.006,.87],
                        [x+d*.062,y,.82],[x,y,.82]]);
  }else if(sign===-1){
    const [u,v]=a,[x,y]=e;
    p.patch("flLamp",[[u,v,.86],[u+.028,v+.004,.86],
                      [x+.018,y,.79],[x,y,.79]]);
  }else if(index<2 || index===6){
    const [u,v]=a,[x,y]=e;
    p.patch("flSignal",[[u,v,.84],[u+.014,v+.002,.84],
                        [x+.015,y,.8],[x,y,.8]]);
  }
}

// Each vane is cut separately from one tapered strip. On the archivist's
// token a missing upper vane exposes the mount all the way to the rib.
function feather(m,project,side,counterfeit=false,jug=false){
  const p=panel(m,project,side);
  const bright=counterfeit?"qlCopy":"qlBarb",body=counterfeit?"qlComb":"qlQuill";
  if(jug){
    p.patch("dcFold",[[-.49,-.17,.08],[.22,-.24,.08],[.43,-.12,.08],
                      [.45,.21,.08],[-.26,.198,.08],[-.49,.13,.08]]);
    // The two copper ties stop short of the eye in the carved binding.
    for(const y of [-.133,.073])p.rect("flLamp",-.409,y,.39,.087,.022);
  }
  const spine=x=>.17*x+.14*x*x;
  const width=[.056,.117,.175,.209,.189,.144,.081,0];
  for(const sign of [-1,1]){
    for(let i=0;i<width.length-1;i++){
      if(!counterfeit && sign===1 && i===3)continue;
      const x=-.337+i*.101,xx=x+.101,tilt=sign===1?.081:.053;
      const a=[x,spine(x),.65],b=[xx,spine(xx),.65];
      const c=[xx+tilt,spine(xx)+sign*width[i+1],.34];
      const e=[x+tilt,spine(x)+sign*width[i],.34];
      if(counterfeit){
        p.patch(sign===1?bright:body,[a,b,c,e]);
      }else{
        const inset=[x+tilt+.022,e[1]+sign*.009,.52];
        p.patch(sign===1?bright:body,[a,b,c,inset]);
        p.patch(sign===1?body:"qlEdge",[a,inset,e]);
        if(jug)inlayBarb(p,sign,i,a,b,c,e);
      }
    }
  }
  if(jug){
    p.brace("flSignal",-.45,-.069,-.17,spine(-.17),.029,.96);
    p.brace("flSignal",-.176,spine(-.176),.366,spine(.366),.023,.96);
    p.disk("flSignal",-.442,-.065,1.02,.045,10);
    p.disk("dcInk",-.442,-.065,1.21,.022,10);
  }else{
    p.brace(bright,-.486,-.071,-.176,spine(-.176),.026,.71);
    p.brace(bright,-.181,spine(-.181),.379,spine(.379),.02,.72);
  }
  if(counterfeit){
    for(const sign of [-1,1]){
      p.rect("qlComb",sign*.459,.017,.52,.046,.338);
      for(const y of [-.105,0,.105])p.rect("qlCopy",sign*.404,y+.017,.56,.10,.032);
    }
  }else if(!jug){
    p.disk(body,-.442,-.065,.42,.042,8);
    p.disk("dcInk",-.442,-.065,.75,.019,8);
  }
}

export function fitQuills(cart,screen,meter,line,[x,y,z]){
  for(const s of [-1,1]){
    const fit=(m,cx,cy,cz,w,h,copy=false)=>feather(m,([u,v,r])=>
      [cx-s*u*w,cy+v*h,s*(cz+.00028+r*.0008)],s,copy);
    // Carry the token next to the signed water-cart crest, below the three
    // drop seals. A second impression is cut into the strapped field case.
    fit(cart,.369,.392,.451,.139,.354);
    fit(cart,-.276,.786,.425,.234,.397);
    // Both copies lie on continuous fascia plates, between the fasteners.
    fit(meter,0,.937,.3875,.322,.18,true);
    fit(meter,0,.516,.4055,.248,.141,true);
    // The trolley's two overhead rollers flank this full-size comparison die.
    feather(line,([u,v,r])=>[x-s*u*1.03,y-.027+v*.63,z+s*(.3155+r*.002)],s,true);
  }
  // Split the long feather across the blue binding, above all nine lozenges.
  feather(screen,([u,v,r])=>[u*.35,.945+v*.16,-.4904-r*.0007],-1);
  // The jar's lower belly is a twelve-sided throwing. Its forward facet
  // runs from -.259r to +.259r. Keep the feather within that one plane.
  const token={vertices:[],faces:[]};
  feather(token,point=>point,1,false,true);
  const area=panel(screen,([u,v,r])=>{
    const h=.326+u*.419;
    const radius=h<.326?.197+(h-.116)*.083/.21:h<.442?.28+(h-.326)*.012/.116:.292;
    return [(.833+v*.292)/3.5,(.278+h*.871)/1.85,(radius*.9659258263+.00055+r*.0015)/.72];
  },1);
  // Fold the facing at both changes of slope. Connecting the token ends
  // with a single flat polygon would bury the quill in the rounded belly.
  for(const f of token.faces){
    let pieces=[f.indices.map(i=>token.vertices[i])];
    for(const edge of [0,(.442-.326)/.419]){
      const next=[];
      for(const points of pieces){
        const left=[],right=[];
        for(let i=0;i<points.length;i++){
          const a=points[i],b=points[(i+1)%points.length];
          if(a[0]<=edge)left.push(a);
          if(a[0]>=edge)right.push(a);
          if((a[0]-edge)*(b[0]-edge)<0){
            const t=(edge-a[0])/(b[0]-a[0]);
            const cut=a.map((v,j)=>v+(b[j]-v)*t);
            left.push(cut);right.push(cut);
          }
        }
        if(left.length>=3)next.push(left);
        if(right.length>=3)next.push(right);
      }
      pieces=next;
    }
    for(const points of pieces)area.patch(f.material,points);
  }
}
