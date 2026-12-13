// Original screen-printed arena illustration. Coordinates are in poster space.
export function drawPoster(canvas) {
  const ctx = canvas.getContext("2d");
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  if (!width || !height) return;
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  ctx.scale(canvas.width / 900, canvas.height / 640);
  const shape = (color, vertices) => {
    ctx.beginPath();
    vertices.forEach(([x,y], i) => i ? ctx.lineTo(x,y) : ctx.moveTo(x,y));
    ctx.closePath(); ctx.fillStyle = color; ctx.fill();
  };
  const sky = ctx.createLinearGradient(0,0,150,550);
  sky.addColorStop(0,"#ffca83"); sky.addColorStop(.58,"#f6a573"); sky.addColorStop(1,"#d67a77");
  ctx.fillStyle = sky; ctx.fillRect(0,0,900,640);
  ctx.fillStyle="#ffdf9b"; ctx.beginPath(); ctx.arc(723,153,116,0,Math.PI*2);ctx.fill();
  ctx.save();ctx.clip();
  for(let i=0;i<11;i++){ctx.fillStyle="#f4ad78";ctx.fillRect(560,172+i*9,300,1+i*.32)}
  ctx.restore();
  // A distant ridgeline and the towers around the court.
  shape("#dc8f7c",[[0,315],[100,300],[176,320],[264,290],[335,314],[447,269],[520,301],[634,253],[735,273],[856,207],[900,235],[900,422],[0,422]]);
  shape("#bb7a80",[[0,339],[80,341],[123,312],[245,340],[330,315],[399,325],[450,296],[553,323],[629,284],[732,295],[817,250],[900,280],[900,419],[0,419]]);
  for (const [x,y,w,h] of [[277,311,32,41],[325,292,17,65],[365,322,34,25],[377,278,11,63],[412,309,30,45],[467,293,23,64],[506,278,10,60],[526,307,44,55],[581,269,25,75],[614,291,17,42],[745,268,29,74],[808,266,18,58],[844,239,22,72]]) {
    ctx.fillStyle="#9c707e";ctx.fillRect(x,y,w,h);
    shape("#ac7881",[[x,y],[x+w*.38,y-6],[x+w*1.38,y-6],[x+w,y]]);
  }
  shape("#8a657b",[[0,353],[339,330],[581,321],[900,305],[900,418],[0,441]]);
  shape("#564f71",[[0,337],[194,316],[299,351],[164,370],[0,363]]);
  shape("#373b5b",[[0,337],[164,362],[164,393],[0,404]]);
  shape("#686080",[[164,362],[299,351],[299,377],[164,394]]);
  // Road surfaces recede to the opening between the two far walls.
  shape("#766881",[[0,400],[601,331],[900,349],[900,640],[0,640]]);
  shape("#454463",[[0,489],[613,335],[645,335],[96,640],[0,640]]);
  shape("#ab8990",[[180,640],[607,350],[634,348],[381,640]]);
  shape("#514b70",[[449,640],[640,351],[664,348],[607,640]]);
  shape("#42405a",[[654,640],[668,345],[684,347],[800,640]]);
  shape("#ffa36f",[[232,640],[607,366],[611,366],[256,640]]);
  shape("#ed956c",[[660,640],[671,365],[674,365],[680,640]]);
  for(const y of [370,389,418,463,529,612]){
    const vanishingY=338;
    shape("#4b485e",[[0,y+(y-vanishingY)*.31],[900,y-(y-vanishingY)*.14],[900,y+1.7],[0,y+(y-vanishingY)*.34]]);
  }
  // A shadow, top and two faces give each obstacle its distinct silhouette.
  function block(top,left,right,front,colors,height) {
    const down=([x,y])=>[x,y+height];
    shape("#413d5f", [down(left),down(front),[front[0]-height*.9,front[1]+height*1.29],[left[0]-height*1.65,left[1]+height*1.18]]);
    shape(colors[0],[top,right,front,left]);
    shape(colors[1],[left,front,down(front),down(left)]);
    shape(colors[2],[front,right,down(right),down(front)]);
    const raised=([x,y],n)=>[x,y+n];
    for(const band of [.14,.83]){
      shape(colors[3],[raised(left,height*band),raised(front,height*band),raised(front,height*band+2),raised(left,height*band+2)]);
      shape(colors[3],[raised(front,height*band),raised(right,height*band),raised(right,height*band+2),raised(front,height*band+2)]);
    }
  }
  block([300,328],[247,338],[374,344],[316,357],["#dcaf9e","#625677","#87728a","#b799a1"],36);
  block([464,334],[422,346],[508,347],[469,360],["#d5a49b","#615978","#918096","#b98e91"],26);
  block([825,306],[731,332],[921,325],[829,362],["#d09488","#6d5676","#493f62","#b08283"],54);
  block([177,337],[51,366],[286,368],[172,402],["#83c3be","#444461","#52647a","#83c1ba"],52);
  block([80,376],[-139,432],[201,426],[-8,506],["#9eafad","#393950","#4d5570","#7ca6a7"],83);
  block([975,339],[742,413],[1050,407],[855,487],["#f0a078","#b16f72","#66536d","#f1ab85"],84);
  // The suspended prism is built from cut gemstone faces and separated shards.
  function prism(cx,cy,s,palette) {
    ctx.save();ctx.translate(cx,cy);ctx.scale(s,s);
    shape(palette[0],[[0,-105],[-66,-6],[-19,11]]);
    shape(palette[1],[[0,-105],[-19,11],[62,-5]]);
    shape(palette[2],[[0,-105],[62,-5],[30,-20]]);
    shape(palette[3],[[-66,0],[-19,18],[0,87]]);
    shape(palette[4],[[-19,18],[62,2],[0,87]]);
    shape(palette[5],[[-66,-6],[-19,11],[62,-5],[-16,3]]);
    shape(palette[5],[[0,-105],[-66,-6],[-59,-9]]);
    ctx.restore();
  }
  shape("#49465f",[[548,376],[638,360],[697,363],[613,383]]);
  prism(633,246,1.03,["#b6ffff","#53dbd5","#399caa","#28a6aa","#17708a","#edffe8"]);
  prism(696,192,.18,["#dcffff","#76e6d3","#479db4","#38a6a3","#28788e","#eeffe4"]);
  prism(565,273,.13,["#dcffff","#76e6d3","#479db4","#38a6a3","#28788e","#eeffe4"]);
  shape("#ffcda0",[[622,344],[628,329],[634,345],[628,353]]);
  block([381,442],[275,484],[455,480],[358,534],["#e4aa8f","#796076","#a87984","#f4b18f"],49);
  // Dark foreground framing anchors the warm skyline.
  shape("#292c43",[[0,548],[93,514],[239,553],[119,640],[0,640]]);
  shape("#55516c",[[0,548],[93,514],[239,553],[210,560],[89,530],[0,561]]);
  shape("#28293f",[[900,490],[754,551],[687,640],[900,640]]);
  shape("#655971",[[900,490],[754,551],[733,577],[900,511]]);
  let seed=438;
  function random(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
  ctx.fillStyle="#3e3144";
  ctx.globalAlpha=.10;
  for(let i=0;i<6200;i++)ctx.fillRect(random()*900,random()*640,random()*1.5+.4,1);
  ctx.globalAlpha=1;
}
