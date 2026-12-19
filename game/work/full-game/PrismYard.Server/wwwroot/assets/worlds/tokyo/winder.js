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

// Two brass bobbins feed the courier's ribbon. On the sorter the same
// guides carry a pulse past the reader. Stay inside the steel pull's rim.
function sightglass(model,side){
  const scan=side>0, rail=scan?signal:gold, red="postReject";
  // Press the west rails against the aluminium. Their full relief hides
  // a crouching player from the eighth seat with edge smoothing on.
  const p=panel(model,([x,y,z])=>{
    const depth=side<0 && Math.abs(x)>.16 ? .4925+(z-.4925)*.3 : z;
    return [side*depth,y/1.85,-side*x/.65];
  },1);
  for(const sign of [-1,1]){
    const u=sign*.227, v=1.081;
    p.patch(ink,[[u-.039,.872,.494],[u+.039,.872,.494],
      [u+.039,1.263,.494],[u,1.302,.494],[u-.039,1.263,.494]]);
    p.rect(rail,u,1.064,.495,.012,.34);
    if(scan){
      for(let i=-2;i<=2;i++){
        const y=v+i*.051;
        p.rect(blue,u,y,.496,.069,.037);
        p.rect(i===sign?red:signal,u+sign*.008,y,.498,i===sign?.046:.022,.019);
      }
    }else{
      p.disk(ink,u,v,.496,.06,12);
      p.disk(gold,u,v,.497,.048,12);
      p.disk("postWax",u,v,.498,.034,10);
      p.brace(paper,u-.017,v-sign*.017,u+.017,v+sign*.017,.012,.499);
      for(const y of [.932,.961,1.201,1.23])p.rect(gold,u,y,.497,.043,.011);
    }
  }

  // A single layer on the rubber below the pull. The negative space
  // between the two eyelids leaves room for the scanner's red pupil.
  const z=.49995, y=.966;
  if(scan){
    for(const sign of [-1,1]){
      const h=y+sign*.053;
      p.brace(signal,-.122,y,0,h,.013,z);
      p.brace(signal,0,h,.122,y,.013,z);
    }
    p.disk(red,0,y,z,.031,10);
  }else{
    p.band(gold,-.071,y,.022,.044,z,z,12);
    p.rect(gold,.048,y,z,.152,.018);
    for(const x of [.061,.104])p.rect(gold,x,y-.023,z,.021,.03);
  }
}

// A courier folded four corners of a rejected waybill into a pinwheel.
// On the opposite end the sorter has pulled one blade into its reader.
function pinwheel(model,side){
  // The west envelope sits flush against the aluminium so its raised
  // seal stays clear of the sightline past the locker at eye height.
  const p=panel(model,([x,y,z])=>{
    const depth=side<0 && y>1 ? .4925+(z-.4925)*.2 : z;
    return [side*depth,y/1.85,-side*x/.65];
  },1);
  const scan=side>0, red="postReject", amber="postWax";
  const border=scan?signal:gold, centre=.595;
  const stamp=(mat,points)=>p.patch(mat,points.map(([x,y])=>[x,y,.4965]));
  const plate=(mat,y,w,h)=>p.rect(mat,0,y,.494,w,h);
  plate(ink,.589,.54,.55);
  for(const x of [-1,1])for(const y of [-1,1]){
    p.rect(border,x*.218,.589+y*.248,.4965,.056,.009);
    p.rect(border,x*.242,.589+y*.224,.4965,.009,.056);
  }
  for(let i=0;i<4;i++){
    if(scan && i===1)continue;
    const fold=(x,y)=>[[x,y],[-y,x],[-x,-y],[y,-x]][i];
    function blade(mat,points){
      stamp(mat,points.map(([x,y])=>{
        const [u,v]=fold(x,y);
        return [u,centre+v];
      }));
    }
    const base=scan?(i%2?paper:signal):(i%2?red:gold);
    blade(base,[[.012,.005],[.173,.030],[.195,.171]]);
    blade(scan?blue:amber,[[.012,.005],[.195,.171],[.105,.128]]);
    blade(paper,[[.105,.128],[.195,.171],[.047,.185]]);
  }
  p.disk(ink,0,centre,.498,.045,12);
  p.disk(scan?red:paper,0,centre,.499,.027,10);
  if(scan){
    // Three registration marks where the fourth fold was cut away.
    for(const x of [-.159,-.117,-.074])p.rect(red,x,.719,.4965,.017,.092);
  }
  plate(ink,1.446,.488,.218);
  if(scan){
    stamp(gold,[[-.17,1.383],[-.03,1.383],[-.17,1.511]]);
    for(let i=0;i<5;i++)p.rect(i===3?red:signal,.01+.039*i,1.446,.4965,i%2?.024:.012,.129);
  }else{
    stamp(paper,[[-.166,1.509],[.166,1.509],[0,1.425]]);
    stamp(light,[[-.166,1.49],[-.166,1.38],[-.052,1.431]]);
    stamp(light,[[.166,1.49],[.052,1.431],[.166,1.38]]);
    stamp(paper,[[-.14,1.38],[0,1.435],[.14,1.38]]);
    p.disk(red,0,1.437,.499,.032,10);
  }
}

export function printWinderLocker(model){
  for(const side of [1,-1]){
    pinwheel(model,side);
    sightglass(model,side);
    const p=panel(model,([x,y,z])=>[x/.9,y/1.85,side*z/.65],side);
    // One ink plane, between the lacquer drawer at .2977 m and the first
    // physical label at .3003 m. Nothing extends past the existing hardware.
    const print=(material,outline)=>p.patch(material,outline.map(([x,y])=>[x,y,.2991]));
    if(side===1)crane(print);
    else sortingDiagram(print);
  }
}
