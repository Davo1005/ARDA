// Load this verification scene in place of /assets/worlds/opal-viaduct/scene.js.
// Optical sample: the native Opal arena viewed from (20.96, 4.00, 22.42),
// yaw 0 (north), 1000 × 640. Median-cut sample of pixel crop (60,62)-(945,565).
import {box, face, instance, mesh, strut} from '/assets/depot/geometry.js';
import {worldScene as viaduct} from '/assets/worlds/opal-viaduct/art.js';
import {withLandmark} from '/assets/worlds/opal-viaduct/scenic-detail.js';

const model = mesh('opal-camera-obscura-optical-study');
const paint = (mat,x,y,z,w,h,d) => box(model,mat,x,y,z,w,h,d);
const materials = {...viaduct.materials,
  lining:{color:'#333637'}, felt:{color:'#273334'}, greyFelt:{color:'#444744'},
  stave:{color:'#574c46'}, parchment:{color:'#eee1bc'}, velvet:{color:'#724b49'}
};

// Both 2.2 m doors and offset blackout screens match the collision study.
for(const [x,z,w,d] of [[18,22.5,.2,7.2],[27,22.5,.2,7.2],
    [20.45,19,4.9,.2],[26.05,19,1.9,.2],[18.7,26,1.4,.2],[24.3,26,5.4,.2]]){
  paint('lining',x,1.675,z,w,3.35,d);
  paint('iron',x,.14,z,w,.28,d);
}
for(const [x,z] of [[24,19],[20.5,26]]){
  paint('lining',x,2.90,z,2.20,.90,.20);
  for(const s of [-1,1]) paint('copper',x+s*1.13,1.22,z,.054,2.44,.22);
  paint('copper',x,2.48,z,2.30,.055,.222);
}
for(const [x,z,w] of [[24.98,20.67,4.04],[19.92,24.20,3.84]]){
  paint('felt',x,1.2,z,w,2.4,.16);
  for(let i=0;i<Math.floor(w/.23);i++){
    const xx=x-w/2+.11+i*.23;
    paint('greyFelt',xx,1.21,z,.019,2.28,.18);
  }
  paint('stave',x,2.372,z,w,.056,.18);
  for(const s of [-1,1])paint('stave',x+s*(w/2-.027),1.17,z,.054,2.34,.18);
}
paint('slate',22.50,-.015,22.50,9.02,.046,7.16);

// Four ceiling panels leave a working aperture below the north-facing lens.
const x=20.96,z=22.42;
for(const [xa,xb,za,zb] of [[17.9,x-.19,18.9,26.1],[x+.19,27.10,18.9,26.1],
    [x-.19,x+.19,18.9,z-.19],[x-.19,x+.19,z+.19,26.1]])
  paint('felt',(xa+xb)/2,3.40,(za+zb)/2,xb-xa,.12,zb-za);
for(const s of [-1,1]){
  paint('bronze',x+s*.21,3.48,z,.068,.31,.49);
  paint('bronze',x,3.48,z+s*.21,.36,.31,.068);
}
paint('iron',x,3.78,z,.55,.55,.52);
paint('copper',x,4.07,z,.66,.10,.63);
function lens(radius,zz,mat){
  const pt=i=>[x+radius*Math.cos(i*Math.PI/16),4+radius*Math.sin(i*Math.PI/16),zz];
  face(model,mat,Array.from({length:32},(_,i)=>pt(i)));
}
lens(.23,z+.265,'bronze');
lens(.18,z+.271,'opal');
lens(.125,z+.278,'blueGlass');

// A tilted screen rises away from the east aisle. A point at source top-left
// is placed at the low, right-hand corner: the image is inverted in both axes.
for(const ex of [-.64,.64])for(const ez of [-.62,.62])
  paint('stave',x+ex,.17,z+ez,.088,.34,.088);
paint('stave',x,.34,z,1.53,.085,1.43);
const plane=(u,v,lift=0)=>[x+.769-1.538*v,.425+.53*v+lift,z+.715-1.43*u];
function patch(mat,u0,v0,u1,v1,lift){
  face(model,mat,[plane(u0,v0,lift),plane(u1,v0,lift),plane(u1,v1,lift),plane(u0,v1,lift)]);
}
patch('parchment',0,0,1,1,0);
for(const u of [0,1])strut(model,'bronze',plane(u,0,.01),plane(u,1,.01),.032);
for(const v of [0,1])strut(model,'bronze',plane(0,v,.01),plane(1,v,.01),.032);
for(const u of [0.026,.974])face(model,'stave',[plane(u,0,-.011),plane(u,1,-.011),
  [plane(u,1)[0],.364,plane(u,1)[2]],[plane(u,0)[0],.364,plane(u,0)[2]]]);

// Rows below encode the reduced native frame, in source orientation.
// Adjacent samples of one colour are drawn as a single strip on the table.
const palette=["#e5d5ad", "#b8c0b0", "#babba7", "#b4c0b7", "#c0b9a4", "#b9b9a9", "#b9b7a2", "#afb9af", "#b3b3a4", "#aeafa1", "#a8aea5", "#a2aba6", "#9da7a0", "#9ca59f", "#95a3a6", "#93a0a0", "#999888", "#8d9e9f", "#899ba3", "#88978e", "#848e84", "#748a88", "#788881", "#69756f"];
const sample=[
  "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii",
  "iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii",
  "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee",
  "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
  "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb400005bbbbbbbbbbbbbbb",
  "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbba00000000bbbbbbbbbbbbbb",
  "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa0000000004aaaaaaaaaaaaa",
  "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa50000000000aaaaaaaaaaaaa",
  "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa40000000000aaaaaaaaaaaaa",
  "88888888888888888888888888888888888888888888888888888888400000000008888888888889",
  "jjjmjjjkjjjjmjjjkjjjkjjjkjjjjkjjjkjjjkjjjkjjjjjjjjkjjjkjg9g666gg96gkjjjkjjjmjjjm",
  "fgmmddkkddmjmgmgmgjdkfjdkkggjngggndddmdddmdddmjggkkddjkd9gg44kkjgmgmdkdkjjdmkjgm",
  "gggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggggg",
  "kkkkkkkknnnmkkkkkkkkkkkkkkkkkmnnnkkkkkkkkkkkkkkkkkknnnkkkkkkkkkkkkkkkkkknnnmkkkk",
  "ccccccccmmmjcccccccccccccccccjmmmccccccccccccccccchmmmfccccccccccccccccdmmmjcccc",
  "g99cccccmmmjccccc99ggg99cccccjmmmccccc99dgg99ccccchmmmfcccc999gjg99ccccdmmmjcccc",
  "nmg9ccccmmmjcccc9mnnnnkg99cccjmmmcccc9gnnnnnng9ccchmmmfccc9dkmnnnng9cccdmmmjccc9",
  "mmmk9cccmmmjcccgnnnkmmkkkd9ccjmmmcccdmmmmmmkmnk9cchmmmfcccjmlllllnnn9ccdmmmjcccg",
  "mmmkkdccmmmjc9gnnmkkmmkkmmgccjmmmcc9nkkmmmmkmmnmcchmmmfc9jllllllllnnndcdmmmjc9gl",
  "kmmkmk9cmmmjc9nnmkkkkmkkmmkccjmmmc9mkkkkmmmkkkknjchmmmf9gllllllllllnnn9dmmmjc9ll",
  "dddddd99mmmj9nnmddddddddddd99jmmm9gfdddddfddddddn9fmmmd9llllljhbbabjnngcmmmj977a",
  "77333339mmmjdnn33333333333336jmmm9j3333333333333fkdmmmdjllhcchjlllllnnn9mmmgdljj",
  "ca777736kmmgmnm33333333333335jmmkgb333333333333bjndmmm9cbfjlllllllllnnndmmmgjlll",
  "llljhfc9kmmjnnh33333333333333jmmkk33333333337flllngmmmgllllllllllllllnnkmmmgllll",
  "llllllljkmmknnjhfcb7733333333jmmmk77773333ahlllllmkmmmjllllllllllllllnnmmmmjllll",
  "bfhjllllmmmmnnllllllljjfba733jmmkk33337fjlllllhaaknmmmkllllllllllllllnnnmmmkllll",
  "33333377mmmnnnhhjjlllllllllljkmmmmhhjllllllfa7cjlmnmmmllllljfba777111knnmmmd77ab",
  "b7733337gjjkmm3333337abfhjjlljjjjmllljhca33bjllllljjjjfda711111111111jjjjjjc1111",
  "lllllljjmmmnnn733333333333333jmmmj7733337hllllllllmmmm7111adjjkmmmnnnmmmmmmkjjdc",
  "llllllllmmmnnnllljhfcb7733333hmmmj37bfjllllllljfbammmmfjmnnnnnnnnnnnnmmmmmmnnnnn",
  "jjjjllllmmmnnnllllllllllljjhjkmmmmlllllllljfa1111ammmmnnnnnnnnnnnnnnnmmmmmmnnnnn",
  "11111111aaaaccaaaaaaacaaaaaaa999ccaaaaaa982222229d9999dddddddddddddddccc99cddddd",
  "11111111111111111115666666666666666666666666666688666666666666666666666666666666",
  "11111111111111111586666666666666666666666666666668666666666666666666666666666666",
  "11111111111111118666666666666666666666666666666666966666666666666666666666666666",
  "11111111111111786666666666666666666666666666666666696666666666666666666666666666",
  "11111111111111111111111111111111866666666666666666666666666666666666666886666666",
  "11111111111111111111111111111111966666666666666666666666666666666666666668666666",
  "11111111111111111111111111111118666666666666666666666666666666666666666666686666",
  "11111111111111111111111111111119666666666666666666666666666666666666666666666886",
  "11111111111111111111111111111176666666666666666666666666666666666666666666666668",
  "11111111111111111111111111111196666666666666666666666666666666666666666666666666"
];
const alphabet='0123456789abcdefghijklmnopqrstuv';
for(let i=0;i<palette.length;i++) materials['image'+i]={color:palette[i]};
for(let row=0;row<sample.length;row++){
  const pixels=sample[row];
  for(let col=0;col<pixels.length;){
    let end=col+1;
    while(end<pixels.length && pixels[end]===pixels[col])end++;
    const pos=c=>.036+.928*c/pixels.length,level=r=>.05+.90*r/sample.length;
    patch('image'+alphabet.indexOf(pixels[col]),pos(col),level(row),pos(end),level(row+1),.004);
    col=end;
  }
}
export const worldScene=withLandmark({...viaduct,materials,meshes:[...viaduct.meshes,model],
  instances:[...viaduct.instances,instance(model.id,0,0,0)]});
