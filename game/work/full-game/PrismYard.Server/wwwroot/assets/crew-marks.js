import {face} from "./depot/geometry.js";

// Local crews salvaged enamel destination plates. The printer takes convex
// patches in 24 by 16 artwork units, with the origin at the lower left.
// Each colour has one print depth. No transparent fragments or extra passes.
const designs={
  depot({ivory,gold,cut}){
    ivory(4,5, 4,12, 7,14, 17,14, 20,12, 20,5);
    cut(6,9, 6,12, 11,12, 11,9);
    cut(13,9, 13,12, 18,12, 18,9);
    gold(7,5, 10,5, 7,1, 3,1);
    gold(14,5, 17,5, 21,1, 17,1);
    cut(10,7, 14,7, 14,6, 10,6);
  },
  observatory({ivory,gold}){
    ivory(2,13, 16,5, 10,5, 5,7);
    ivory(8,3, 10,7, 13,3);
    ivory(5,2, 16,2, 16,3, 5,3);
    gold(11,10, 15,14, 17,13, 13,9);
    gold(17,9, 21,11, 22,9, 18,7);
  },
  harbor({ivory,gold,cut}){
    ivory(2,8, 22,8, 18,4, 6,4);
    ivory(6,8, 8,12, 15,12, 16,8);
    cut(9,9, 9,11, 13,11, 13,9);
    gold(15,9, 16,14, 19,14, 18,9);
    gold(4,2, 10,3, 14,2, 9,1);
    gold(13,2, 18,3, 21,2, 17,1);
  },
  "kiln-arcade"({ivory,gold,cut}){
    ivory(3,3, 4,12, 8,12, 9,3);
    ivory(10,3, 11,14, 15,14, 16,3);
    ivory(2,2, 2,5, 21,5, 21,2);
    cut(5,4, 7,4, 7,2, 5,2);
    cut(12,4, 14,4, 14,2, 12,2);
    gold(17,8, 19,13, 22,9, 20,6);
  },
  "rain-gardens"({ivory,gold}){
    ivory(11,2, 11,6, 18,11, 22,11, 19,6);
    ivory(9,4, 4,6, 2,11, 7,10, 10,7);
    gold(10,11, 13,15, 15,11, 13,8);
    gold(3,2, 9,2, 8,3, 4,3);
  },
  "salt-archive"({ivory,gold}){
    ivory(1,4, 8,13, 12,8, 9,4);
    ivory(11,4, 16,12, 22,4);
    gold(2,3, 10,3, 9,1, 2,1);
    gold(12,3, 22,3, 22,1, 11,1);
    gold(17,13, 19,15, 21,13, 19,11);
  },
  "tideglass-works"({ivory,gold,cut}){
    ivory(3,4, 3,13, 21,13, 21,4);
    cut(6,4, 6,11, 11,11, 11,4);
    cut(13,4, 13,8, 18,8, 18,4);
    gold(1,3, 11,6, 11,4, 1,1);
    gold(13,5, 23,3, 23,1, 13,3);
  },
  "reedline-conservatory"({ivory,gold}){
    ivory(3,9, 7,8, 11,2, 7,3);
    ivory(13,2, 17,8, 22,9, 17,3);
    ivory(11,2, 11,13, 13,13, 13,2);
    gold(10,9, 10,14, 14,14, 14,9);
    gold(5,10, 4,13, 7,14, 8,10);
    gold(16,10, 17,14, 20,13, 19,10);
  },
  "opal-viaduct"({ivory,gold,cut}){
    ivory(2,2, 2,10, 22,10, 22,2);
    cut(4,2, 4,6, 7,8, 10,6, 10,2);
    cut(14,2, 14,6, 17,8, 20,6, 20,2);
    gold(2,11, 12,11, 10,13, 2,13);
    gold(14,11, 22,11, 22,13, 12,13);
  },
  "cinder-library"({ivory,gold,cut}){
    ivory(2,5, 2,13, 11,10, 11,2);
    ivory(13,2, 13,10, 22,13, 22,5);
    cut(4,9, 4,10, 9,8, 9,7);
    cut(4,6, 4,7, 9,5, 9,4);
    gold(16,10, 16,14, 19,15, 19,8);
  },
  "saffron-tideworks"({ivory,gold,cut}){
    ivory(4,2, 4,12, 20,12, 20,2);
    gold(8,13, 9,15, 15,15, 16,13);
    cut(7,6, 7,8, 17,8, 17,6);
    cut(11,3, 11,11, 13,11, 13,3);
  },
  "cloudbell-conservatory"({ivory,gold,cut}){
    ivory(2,5, 4,10, 10,14, 14,14, 20,10, 22,5);
    cut(5,5, 7,9, 10,11, 9,5);
    cut(15,5, 14,11, 17,9, 19,5);
    gold(2,4, 22,4, 22,2, 2,2);
  },
  "kestrel-cableway"({ivory,gold,cut}){
    gold(1,10, 22,15, 23,13, 1,8);
    ivory(7,2, 6,7, 8,10, 16,10, 18,7, 17,2);
    cut(9,6, 9,8, 15,8, 15,6);
    ivory(11,10, 11,12, 13,12, 13,10);
  },
  "cape-town"({ivory,gold}){
    ivory(3,6, 12,15, 12,6);
    ivory(14,6, 14,12, 20,6);
    gold(2,5, 22,5, 18,2, 6,2);
  },
  gyumri({ivory,gold,cut}){
    ivory(7,2, 4,9, 9,12, 15,12, 20,9, 17,2);
    ivory(8,12, 8,14, 16,14, 16,12);
    cut(5,7, 19,7, 18,5, 6,5);
    gold(12,2, 9,6, 11,7, 14,2);
    gold(9,6, 14,12, 16,12, 11,6);
  },
  lisbon({ivory,gold}){
    ivory(2,2, 2,5, 7,5, 7,2);
    ivory(8,2, 8,8, 13,8, 13,2);
    ivory(14,2, 14,11, 19,11, 19,2);
    gold(3,7, 18,14, 22,14, 4,5);
  },
  marrakesh({ivory,gold}){
    ivory(3,13, 11,9, 9,5);
    ivory(10,5, 17,12, 15,6);
    ivory(14,10, 16,14, 18,14, 17,11);
    gold(18,14, 23,12, 18,12);
    gold(9,4, 13,5, 16,1, 13,1);
    gold(4,1, 7,4, 9,4, 7,1);
  },
  melbourne({ivory,gold,cut}){
    ivory(3,3, 3,11, 16,14, 16,6);
    ivory(18,6, 18,12, 21,12, 21,4, 6,1);
    cut(5,9, 13,11, 13,9, 5,7);
    cut(5,6, 10,7, 10,6, 5,5);
    gold(18,6, 18,12, 21,12, 21,6);
  },
  montreal({ivory,gold,cut}){
    ivory(5,5, 5,11, 9,14, 15,14, 19,11, 19,5, 15,2, 9,2);
    cut(8,6, 8,10, 11,12, 14,12, 16,10, 16,6, 14,4, 10,4);
    gold(4,7, 4,9, 20,9, 20,7);
    gold(11,1, 11,15, 13,15, 13,1);
  },
  "rio-de-janeiro"({ivory,gold}){
    ivory(2,7, 2,9, 5,9, 5,7);
    ivory(6,4, 6,12, 9,12, 9,4);
    gold(11,1, 11,15, 13,15, 13,1);
    ivory(15,5, 15,11, 18,11, 18,5);
    ivory(19,7, 19,9, 22,9, 22,7);
  },
  seoul({ivory,gold,cut}){
    ivory(3,9, 21,9, 16,3, 8,3);
    ivory(7,2, 17,2, 17,1, 7,1);
    cut(6,7, 18,7, 17,6, 7,6);
    gold(6,14, 11,14, 13,10, 10,10);
    gold(14,10, 16,14, 20,14, 17,10);
  },
  stockholm({ivory,gold}){
    ivory(3,8, 21,8, 17,3, 7,3);
    ivory(6,9, 6,12, 18,12, 18,9);
    gold(2,1, 7,2, 12,1);
    gold(13,1, 17,2, 22,1);
    gold(7,13, 7,15, 10,15, 10,13);
    gold(14,13, 14,15, 17,15, 17,13);
  },
  tokyo({ivory,gold,cut}){
    ivory(2,2, 2,13, 22,13, 22,2);
    cut(2,13, 12,8, 12,5, 2,11);
    cut(12,5, 12,8, 22,13, 22,11);
    gold(10,6, 12,8, 14,6, 12,4);
  },
  yerevan({ivory,gold,cut}){
    ivory(5,5, 5,11, 9,14, 15,14, 19,11, 19,5, 15,2, 9,2);
    cut(7,6, 7,10, 10,12, 14,12, 17,10, 17,6, 14,4, 10,4);
    gold(11,7, 11,13, 13,13, 13,7);
    gold(11,7, 16,4, 17,6, 13,8);
    ivory(1,7, 1,9, 4,9, 4,7);
    ivory(20,7, 20,9, 23,9, 23,7);
  }
};

// The aid van, survey van and courier have their own door and trim heights.
// Each plate sits between existing straps or below a handle inside the solid.
// Values are local centre X, centre Y, skin depth and available width/height.
const doors={
  depot:[.033,.39,.463,.16,.157],
  gyumri:[-.285,.396,.453,.206,.153],
  melbourne:[-.285,.396,.453,.206,.153],
  tokyo:[.268,.462,.443,.132,.144],
  "opal-viaduct":[.184,.441,.441,.123,.109]
};
const chest=[.22,.378,.453,.263,.181];

export function markPosition(key,body,side) {
  const [x,,z]=doors[key]??chest;
  const [u,v]=body.w<body.d ? [side*z,-x] : [x,side*z];
  return {x:body.x+body.w*u,z:body.z+body.d*v};
}

export function enamelPlate(model,key,body){
  const [cx,cy,z,w,h]=doors[key]??chest;
  const aspect=Math.max(body.w,body.d)/body.h;
  // Match the physical dimensions of the artwork on deep and shallow boxes.
  const unit=Math.min(w*aspect/26,h/18);
  for(const side of [-1,1]){
    const patch=(material,layer)=>(...xy)=>{
      const pts=[];
      for(let i=0;i<xy.length;i+=2)
        pts.push([cx-side*(xy[i]-12)*unit/aspect,cy+(xy[i+1]-8)*unit,side*(z+.002*layer)]);
      // The two paint masks face opposite lanes. Read both from the street.
      const [[a,b],[c,d],[e,f]]=pts;
      if(((c-a)*(f-b)-(d-b)*(e-a))*side<0)pts.reverse();
      face(model,material,pts);
    };
    const steel=patch("flAluminium",0),base=patch("flRubber",1);
    steel(-1,1, 1,-1, 23,-1, 25,1, 25,15, 23,17, 1,17, -1,15);
    base(0,1, 1,0, 23,0, 24,1, 24,15, 23,16, 1,16, 0,15);
    designs[key]({ivory:patch("flPlaster",2),cut:patch("flRubber",3),gold:patch("flChalk",4)});
  }
}
