// Private Explore study. Coordinates use the raked wheelhouse pane, in metres.
// Positive u follows the visitor's right. The fish is on the next pane.
function freshWaterMark(){
  const faces=[], cream=[255,239,193], aqua=[60,225,222], pool=[25,139,166];
  function paint(color,depth,points){
    faces.push({color,opacity:1,points:points.map(([u,v])=>[
      -9.962-u+.130*v/.997,2.2185+v,-16.9765+.149*v/.997+depth
    ])});
  }
  // A brushed rim, a low band of turquoise and one reflected fleck.
  paint(cream,.006,[[.012,.413],[.093,.296],[.202,.157],[.241,.072],[.228,-.008],
    [.172,-.083],[.083,-.122],[-.008,-.131],[-.118,-.106],[-.202,-.051],
    [-.236,.022],[-.226,.098],[-.166,.193],[-.082,.294]]);
  paint(aqua,.008,[[.007,.324],[.088,.219],[.161,.120],[.182,.056],[.164,-.008],
    [.108,-.056],[.01,-.081],[-.083,-.067],[-.149,-.023],[-.178,.042],
    [-.158,.115],[-.089,.202]]);
  paint(pool,.010,[[-.151,-.019],[-.087,-.063],[.01,-.08],[.107,-.055],
    [.163,-.007],[.179,.044],[.118,.009],[.021,-.017],[-.077,-.021]]);
  paint(cream,.012,[[-.058,.206],[-.041,.163],[-.088,.083],[-.106,.018],
    [-.139,.043],[-.132,.105]]);
  // Two tapering, uneven brush strokes. Split into convex strips for both renderers.
  function swell(color,y,scale,reverse){
    const line=[[-.366,-.009,.021],[-.27,.029,.053],[-.197,.029,.061],[-.076,-.012,.063],
      [.011,-.014,.058],[.135,.03,.059],[.213,.032,.056],[.289,.003,.058],[.367,-.015,.022]];
    const pt=([u,v,h],k)=>[u*scale*reverse,y+v+k*h];
    for(let i=1;i<line.length;i++){
      const a=line[i-1],b=line[i];
      paint(color,.006,[pt(a,.5),pt(b,.5),pt(b,-.5),pt(a,-.5)]);
    }
  }
  swell(cream,-.208,1,1);
  swell(aqua,-.332,.867,-1);
  return faces;
}
let waterPaint;
function tugSignal(camera,eye,{active,player}){
  if(!active && player?.tugWater && camera.z>-16.88)return waterPaint??=freshWaterMark();
}
