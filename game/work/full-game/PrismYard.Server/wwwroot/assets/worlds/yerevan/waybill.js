import {box,face} from "../../depot/geometry.js";

// The departure clock and optical gate stay in place. Both bindings face west
// so porters can follow the paired lights from the house to the platform.
export function bindWestEdge(m,width,originalWidth){
  const margin=(width-originalWidth)/width;
  if(margin<=0)return;
  for(const v of m.vertices)v[0]=.5-(.5-v[0])*(1-margin);
  box(m,"clock-deepgreen",-.5+margin/2,.5,0,margin,1,1);
  m.faces.splice(-4,1); // replace the outer face with flush enamel and inlays
  const at=(y,z)=>[-.5,y,z];
  let lower=0;
  for(const [top,mat] of [[.19,"flIron"],[.21,"districtBrass"],[.61,"clock-deepgreen"],
      [.68,"flLamp"],[.72,"clock-lacquer"],[.79,"flLamp"],[.87,"clock-deepgreen"],[1,"districtBrass"]]){
    const rise=y=>y===0 || y===1?0:.105;
    face(m,mat,[at(lower,-.5),at(lower+rise(lower),.5),at(top+rise(top),.5),at(top,-.5)]);
    lower=top;
  }
}

// The same bag travels both ways. Porters tie on a ridge stamp and a
// punched stub. The sorting arm reads a cyan aperture and thermal bars.
export function stampWaybill({strip,stroke,stamp,disk},side){
  const paper="flChalk",ink="clock-deepgreen",wax="clock-lacquer",rubber="flRubber";
  if(side<0){
    stroke("flCopper",.423,1.6,21,76,29,69);
    stroke("districtBrass",.425,1,31,76,27,67);
    stamp(rubber,.427,16,40,33,38,36,64,29,70,19,66);
    stamp(paper,.43,16,42,32,40,35,65,28,71,19,67);
    disk("districtBrass",.432,27,66,2.6);
    disk(ink,.434,27,66,1.3);
    disk(wax,.436,29,58,3.5,12);
    stamp(ink,.438,17,49,22,62,29,48);
    stamp(ink,.44,24,48,29,55,32,47);
    stroke(wax,.442,1.5,19,45,30,43.6);
    strip(ink,.425,66,41,15,19);
    strip("districtBrass",.428,66,56,15,4);
    for(const [x,y] of [[69,51],[74,51],[74,46],[79,46]])disk(paper,.43,x,y,1.45,6);
    return;
  }
  stamp(rubber,.424,15,52,21,45,31,45,37,52,31,62,21,62);
  disk("flAluminium",.427,26,53,7.5,12);
  disk("flGlass",.43,26,53,6,12);
  disk("flGlow",.433,26,53,4.1,8);
  strip(ink,.437,25,49,2,8);
  strip(rubber,.423,64,57,19,5);
  strip(paper,.426,66,39,15,21);
  strip(wax,.429,66,54,15,4);
  for(const [x,w] of [[67,1],[69,2],[72,.8],[74,1.6],[77,.8],[79,1.2]])
    strip(rubber,.429,x,43,w,10);
  strip("flGlow",.432,65,46,17,1.5);
}
