// The broken fishplate has two bolt holes on each side of its torn web.
// Draw the holes as open rings. The machine projects an unbolted centre.
export const spliceFinishes={
  spRail:{color:"#e9a454"},spBoot:{color:"#fff1c5"},
  spBeam:{color:"#a5ffed"},spGhost:{color:"#67b7d4"}
};

export function spliceMark(tile,predicted){
  const rail=predicted?"spGhost":"spRail",rim=predicted?"spBeam":"spBoot";
  const rect=(mat,x,y,w,h)=>tile(mat,[[x-w/2,y-h/2],[x+w/2,y-h/2],[x+w/2,y+h/2],[x-w/2,y+h/2]]);
  for(const s of [-1,1]){
    const side=(mat,points)=>tile(mat,points.map(([x,y])=>[s*x,y]));
    side(rail,[[.16,.04],[.40,.04],[.439,.092],[.147,.092]]);
    side(rail,[[.147,.092],[.222,.092],[.222,.155],[.127,.155]]);
    side(rail,[[.127,.155],[.222,.155],[.222,.195],[.192,.195]]);
    side(rail,[[.192,.195],[.222,.195],[.222,.238],[.157,.238]]);
    side(rail,[[.439,.092],[.465,.133],[.465,.238],[.439,.238]]);
    side(rail,[[.157,.238],[.465,.238],[.465,.28],[.13,.28]]);
    side(rim,[[.13,.28],[.465,.28],[.423,.36],[.11,.36]]);
    // A hexagonal opening is cut out of each cell. One pale bevel picks up light.
    for(const [left,right] of [[.222,.331],[.331,.439]]){
      const x=(left+right)/2,y=.165;
      const outer=[[left,.092],[x,.092],[right,.092],[right,.238],[x,.238],[left,.238]];
      const hole=[[x-.031,y-.031],[x,y-.054],[x+.031,y-.031],
                  [x+.031,y+.031],[x,y+.054],[x-.031,y+.031]];
      for(let i=0;i<outer.length;i++){
        const next=(i+1)%outer.length;
        side(i===4?rim:rail,[outer[i],outer[next],hole[next],hole[i]]);
      }
    }
  }
  if(predicted){
    // The cyan outline fills the fracture, but contains no bolt heads.
    rect("spBeam",0,.318,.223,.046);
    rect("spBeam",0,.07,.229,.034);
    for(const s of [-1,1]){
      tile("spBeam",[[s*.10,.088],[s*.126,.088],[s*.150,.18],[s*.123,.181]]);
      tile("spGhost",[[s*.048,-.22],[s*.105,-.22],[s*.197,-.085],[s*.141,-.085]]);
    }
    tile("spBeam",[[.195,-.288],[.356,-.153],[.195,-.018]]);
  }else{
    // Alternating toe and heel impressions lead down to the lower crossing.
    for(const [i,[x,y]] of [[-.32,-.163],[-.17,-.275],[0,-.321],[.17,-.265],[.32,-.153]].entries()){
      const k=i%2?1:-1;
      tile("spBoot",[[x-.053,y+k*.011],[x-.005,y-.045],[x+.052,y-.021],[x+.044,y+.044],[x-.001,y+.065]]);
      rect("spRail",x-.063,y-.009,.028,.054);
    }
  }
}
