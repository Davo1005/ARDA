import {box, face, mesh, strut} from "../../depot/geometry.js";
import {sign} from "./arcade.js";

export const bookExchangeMaterials={
  bookOak:{color:"#a85e37"}, bookGrain:{color:"#d48e57"}, bookSpine:{color:"#5f453a"},
  bookPages:{color:"#eddfba"}, riverPaper:{color:"#c95335"}, wattleCloth:{color:"#27604f"},
  nightCloth:{color:"#284054"}, bookLinen:{color:"#f9e7c5"}, leafLight:{color:"#95c6a1"},
  goldenWattle:{color:"#ffca59"}, riverInk:{color:"#65353a"}
};

export function bookExchange(layout){
  const m=mesh("melbourne-tram-lane-book-exchange");
  const piece=(color,x,y,z,w,h,d)=>box(m,color,x,y,z,w,h,d);
  const rail=(color,a,b,w,d=w)=>strut(m,color,a,b,w,d);
  const solid=id=>layout.blocks.find(b=>b.id===id);
  const shelf=solid("book-exchange-shelf"),seat=solid("book-exchange-seat"),flag=solid("book-exchange-tram-flag");
  const cabinetFace=shelf.x+shelf.w/2;
  const north=5.48,south=-2.45,wall=-24,eave=-20.9;
  // A cantilever keeps the tram-side aisle open. The gutter and ties follow the roof pitch.
  face(m,"patina",[[wall,3.21,south],[wall,3.21,north],[eave,2.92,north],[eave,2.92,south]]);
  face(m,"jambSun",[[wall,3.15,north],[wall,3.15,south],[eave,2.86,south],[eave,2.86,north]]);
  for(let z=south;z<=north+.01;z+=(north-south)/12){
    rail("copper",[wall,3.225,z],[eave,2.935,z],.040);
  }
  piece("green",eave,2.90,(north+south)/2,.11,.19,north-south+.09);
  piece("gold",eave+.059,2.85,(north+south)/2,.025,.026,north-south+.09);
  for(const z of [south+.08,.26,2.75,north-.08]){
    rail("green",[wall,3.13,z],[eave+.01,2.84,z],.092);
    rail("green",[wall,2.18,z],[eave-.45,2.89,z],.074);
    rail("copper",[wall+.09,2.44,z],[wall+.83,3.02,z],.041);
    piece("frame",wall+.035,2.65,z,.085,1.09,.17);
  }
  for(const z of [-.84,3.35]){
    piece("ink",-22.55,2.94,z,.57,.10,.40);
    piece("bookLinen",-22.55,2.873,z,.46,.042,.31);
  }
  // The existing stone lane and the timber shelf meet at grade under the awning.
  const flat=(color,x0,x1,z0,z1,h)=>face(m,color,[[x0,h,z0],[x0,h,z1],[x1,h,z1],[x1,h,z0]]);
  flat("shadedFloor",wall+.015,eave+.18,south,north,.001);
  for(let z=south+.39;z<north;z+=.68)flat("border",wall+.015,eave+.12,z,z+.020,.009);
  for(let x=wall+.61;x<eave;x+=.67)flat("grout",x,x+.016,south,north,.012);

  // Open walnut cabinet, with a face-out gallery above the circulating stock.
  const z0=shelf.z-shelf.d/2,z1=shelf.z+shelf.d/2;
  piece("bookSpine",shelf.x-.23,1.13,shelf.z,.15,2.18,shelf.d);
  for(const z of [z0+.045,z1-.045])piece("bookOak",shelf.x,1.11,z,shelf.w,2.22,.09);
  for(const y of [.22,.76,1.12,2.115]){
    piece("bookOak",shelf.x,y,shelf.z,shelf.w,.071,shelf.d);
    piece("bookGrain",cabinetFace+.004,y+.003,shelf.z,.017,.042,shelf.d-.054);
  }
  piece("green",shelf.x,1.24,shelf.z,.09,.22,shelf.d-.18);
  piece("ink",cabinetFace+.012,2.13,shelf.z,.055,.215,shelf.d-.08);
  sign(m,"BOOK EXCHANGE",.040,(u,v)=>[cabinetFace+.043,2.13+v,shelf.z+u]);
  const jackets=["wattleCloth","nightCloth","riverPaper","bookGrain","muralInk","jade","coral"];
  for(const [level,floor] of [.257,.794].entries()){
    for(let i=0;i<19;i++){
      if((level===0 && i>=9 && i<=11) || (level===1 && i>=4 && i<=6))continue;
      const z=z0+.20+i*.144, h=level===0?.29+.033*((i+2)%4):.20+.022*(i%4);
      piece(jackets[(i+3*level)%jackets.length],shelf.x+.07,floor+h/2,z,.36,h,.121);
      piece("bookLinen",shelf.x+.254,floor+h*.71,z,.012,.016,.086);
      if(i%3===0)piece("gold",shelf.x+.255,floor+h*.61,z,.014,.008,.086);
    }
  }

  const displayX=cabinetFace-.075;
  function cover(z,title,cloth,illustration){
    const bottom=1.168,w=.565,h=.77;
    piece("bookPages",displayX-.055,bottom+h/2,z,.069,h-.034,w-.022);
    for(const x of [displayX-.098,displayX]){
      piece(cloth,x,bottom+h/2,z,.016,h,w);
    }
    piece(cloth,displayX-.052,bottom+h/2,z-w/2,.108,h,.027);
    const point=(u,v,layer)=>[displayX+.011+layer*.0008,bottom+v,z+u];
    function shape(color,vertices,layer=1){
      face(m,color,vertices.map(([u,v])=>point(u,v,layer)));
    }
    function line(color,points,weight,layer=1){
      for(let k=1;k<points.length;k++){
        const [a,b]=[points[k-1],points[k]];
        const dx=b[0]-a[0],dy=b[1]-a[1],scale=weight/(2*Math.hypot(dx,dy));
        const nx=-dy*scale,ny=dx*scale;
        shape(color,[[a[0]-nx,a[1]-ny],[a[0]+nx,a[1]+ny],[b[0]+nx,b[1]+ny],[b[0]-nx,b[1]-ny]],layer);
      }
    }
    function disk(color,x,y,r,layer){
      shape(color,Array.from({length:16},(_,i)=>[x+r*Math.cos(i*Math.PI/8),y+r*Math.sin(i*Math.PI/8)]),layer);
    }
    function lettering(word,v,pitch){
      sign(m,word,pitch,(u,dy)=>point(u,v+dy,8));
    }
    illustration({shape,line,disk,lettering});
    lettering(title,.665,.0185);
    line("bookLinen",[[-.213,.588],[.213,.588]],.009,4);
    // A tiny colophon appears on each edition from the local press.
    line("bookLinen",[[-.058,.064],[.058,.064]],.010,6);
    piece("copper",displayX+.052,bottom+.027,z,.040,.038,w+.04);
  }
  cover(shelf.z-.89,"YARRA","riverPaper",({shape,line,disk})=>{
    disk("goldenWattle",.115,.457,.068,1);
    shape("riverInk",[[-.26,.385],[-.16,.425],[-.06,.402],[.06,.453],[.16,.433],[.26,.465],[.26,.327],[-.26,.312]],2);
    const river=[[.263,.352,.013],[.124,.337,.016],[-.040,.301,.021],[.083,.282,.029],
      [.158,.262,.033],[.104,.231,.041],[-.045,.196,.047],[-.176,.155,.052],[-.261,.130,.056]];
    for(let i=1;i<river.length;i++){
      const [x0,y0,w0]=river[i-1],[x1,y1,w1]=river[i];
      shape("bookLinen",[[x0,y0+w0/2],[x1,y1+w1/2],[x1,y1-w1/2],[x0,y0-w0/2]],3);
    }
    line("nightCloth",[[-.216,.304],[.20,.351]],.018,5);
    for(const u of [-.146,-.033,.085])line("nightCloth",[[u,.31+(u+.15)*.11],[u,.276+(u+.15)*.11]],.014,6);
  });
  cover(shelf.z,"NIGHT","nightCloth",({shape,line,disk,lettering})=>{
    lettering("TRAM",.524,.012);
    disk("bookLinen",.139,.421,.050,2);
    line("bookLinen",[[-.238,.427],[.234,.465]],.008,3);
    line("goldenWattle",[[-.086,.318],[.051,.438]],.011,4);
    shape("goldenWattle",[[-.191,.176],[-.191,.301],[-.14,.327],[.147,.327],[.186,.301],[.186,.176]],4);
    for(const u of [-.162,-.073,.016,.105]){
      shape("nightCloth",[[u,.241],[u,.299],[u+.063,.299],[u+.063,.241]],5);
    }
    line("bookLinen",[[-.179,.217],[.178,.217]],.010,6);
    disk("bookLinen",.155,.195,.012,6);
    disk("bookSpine",-.106,.168,.032,5);disk("bookSpine",.101,.168,.032,5);
    line("bookLinen",[[-.22,.129],[.226,.129]],.015,6);
  });
  cover(shelf.z+.89,"WATTLE","wattleCloth",({shape,line,disk})=>{
    line("leafLight",[[-.17,.119],[-.083,.252],[.012,.342],[.134,.48]],.016,2);
    for(const [u,v,s] of [[-.103,.238,-1],[-.046,.288,1],[.013,.347,-1],[.063,.414,1]]){
      shape("leafLight",[[u,v],[u+s*.039,v+.074],[u+s*.139,v+.116],[u+s*.086,v+.041]],3);
    }
    for(const [u,v,r] of [[-.14,.323,.033],[-.17,.369,.031],[-.11,.377,.033],
      [.117,.328,.034],[.17,.355,.032],[.12,.384,.031],[.085,.47,.033],[.135,.513,.033]]){
      disk("goldenWattle",u,v,r,5);
      disk("bookLinen",u-.006,v+.009,r*.25,6);
    }
  });

  // A commuter can pass behind the backrest as well as around each end.
  const {x,z}=seat;
  for(const end of [-1,1]){
    const leg=z+end*.80;
    for(const dx of [-.246,.232])piece("green",x+dx,.237,leg,.070,.473,.084);
    rail("green",[x-.242,.24,leg],[x+.226,.43,leg],.074);
    rail("green",[x-.229,.43,leg],[x-.30,.954,leg],.068);
    rail("gold",[x-.264,.687,leg],[x+.237,.687,leg],.052);
    piece("green",x+.23,.557,leg,.053,.217,.062);
  }
  for(const dx of [-.206,-.053,.100,.246])piece("bookOak",x+dx,.457,z,.131,.066,seat.d);
  for(const h of [.637,.799,.926])piece("bookOak",x-.243-(h-.637)*.20,h,z,.058,.115,seat.d);
  // A folded chapbook on the arm-end slat gives the seat a human scale.
  piece("nightCloth",x+.037,.510,z+.575,.234,.025,.303);
  piece("bookPages",x+.037,.531,z+.575,.223,.018,.297);
  piece("riverPaper",x+.037,.547,z+.575,.232,.012,.302);
  piece("pollen",x+.037,.555,z+.576,.113,.005,.044);

  // The tram already stands on the line; the narrow stop flag marks its boarding point.
  piece("bluestone",flag.x,.055,flag.z,flag.w,.11,flag.d);
  piece("green",flag.x,1.38,flag.z,.091,2.68,.091);
  piece("gold",flag.x,2.77,flag.z,.126,.046,.126);
  piece("green",flag.x,2.28,flag.z,.105,.64,.53);
  for(const side of [-1,1]){
    const point=(u,v)=>[flag.x+side*.058,2.23+v,flag.z+side*u];
    sign(m,"STOP",.025,point);
    face(m,"pollen",[[-.192,.20],[-.192,.237],[.192,.237],[.192,.20]].map(([u,v])=>point(u,v)));
    face(m,"mint",[[-.141,-.15],[-.141,-.133],[.141,-.133],[.141,-.15]].map(([u,v])=>point(u,v)));
  }
  return m;
}
