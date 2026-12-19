// Two prints occupy the lowest drawer. The bar-code sticker, pull and lock
// sit above the ink, like hardware screwed through a printed cabinet door.
import {panel} from "../../depot/panel.js";

const paper="postIvory", light="postFlap", gold="postGold";
const ink="postShadow", blue="postBlue", signal="mailOptic";

function foldedUmbrella(print,x,y,lean,height){
  const tip=[x+lean,y+height],hem=[x+.006,y];
  print(ink,[[x-.028,y+.024],tip,hem]);
  print(gold,[hem,tip,[x+.028,y+.017]]);
}

function crane(print){
  const tail=[-.285,.665],back=[-.088,.603],keel=[-.005,.476];
  const wing=[-.046,.692],crease=[.010,.573],breast=[.070,.545];
  print(light,[tail,back,keel]);
  print(paper,[back,[-.104,.681],keel]);
  print(paper,[wing,crease,keel]);
  print(gold,[wing,breast,crease]);
  print(light,[crease,breast,keel]);
  print(paper,[keel,breast,[.037,.470]]);
  print(paper,[[.037,.470],breast,[.122,.627]]);
  print(paper,[breast,[.102,.650],[.122,.627]]);
  print(gold,[[.102,.650],[.158,.616],[.122,.627]]);

  // The little envelope hangs from one corner of the beak. All four paper
  // facets share edges, so the gold fold is legible at a grazing angle.
  const a=[.158,.616],b=[.163,.560],c=[.106,.515],d=[.093,.553],fold=[.122,.554];
  print(light,[a,fold,d]);print(paper,[d,fold,c]);print(light,[b,c,fold]);print(gold,[a,b,fold]);
  foldedUmbrella(print,-.303,.325,.045,.128);
  foldedUmbrella(print,-.228,.322,.032,.112);
  foldedUmbrella(print,.110,.323,-.031,.119);
}

function sortingDiagram(print){
  // Register the sampled wing above the old barcode. The arrow bypasses
  // the empty ivory envelope and drops the diagonal ticket into the bin.
  const bars=[[-.313,.026,.027],[-.266,.043,.012],[-.232,.062,.021],[-.190,.078,.014],
    [-.155,.064,.026],[-.109,.043,.012],[-.080,.028,.020]];
  for(const [x,h,w] of bars)
    print(paper,[[x,.623],[x+w,.623],[x+w,.623+h],[x,.623+h]]);

  print(signal,[[-.052,.626],[.001,.685],[.001,.665]]);
  print(signal,[[.001,.685],[.085,.655],[.001,.665]]);
  print(paper,[[.046,.630],[.158,.630],[.102,.589]]);
  print(light,[[.046,.617],[.095,.580],[.046,.565]]);
  print(light,[[.158,.617],[.158,.565],[.109,.580]]);
  print(blue,[[.046,.558],[.102,.575],[.158,.558]]);

  print(signal,[[-.053,.550],[-.030,.550],[-.030,.460],[-.053,.460]]);
  print(signal,[[-.053,.460],[.064,.460],[.064,.438],[-.053,.438]]);
  print(signal,[[.064,.482],[.108,.449],[.064,.418]]);
  print(paper,[[.162,.362],[.181,.362],[.181,.331],[.162,.331]]);
  print(paper,[[.298,.362],[.317,.362],[.317,.331],[.298,.331]]);
  print(paper,[[.162,.331],[.317,.331],[.317,.313],[.162,.313]]);
  print(gold,[[.194,.366],[.236,.383],[.265,.352],[.222,.342]]);
}

export function printWinderLocker(model){
  for(const side of [1,-1]){
    const p=panel(model,([x,y,z])=>[x/.9,y/1.85,side*z/.65],side);
    // One ink plane, between the lacquer drawer at .2977 m and the first
    // physical label at .3003 m. Nothing extends past the existing hardware.
    const print=(material,outline)=>p.patch(material,outline.map(([x,y])=>[x,y,.2991]));
    if(side===1)crane(print);
    else sortingDiagram(print);
  }
}
