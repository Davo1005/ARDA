// The hand-delivery mark survives on both sides of the locker bank. Across
// the street the sorter has torn the same ticket at the perforation.
import {panel} from "../../depot/panel.js";

const night="postShadow", glaze="postBlue", bronze="postWax", paper="postIvory";
const wing="mailFlight", foil="mailFoil", strip="mailStub", lens="mailOptic", jaw="mailTooth";
export const returnColours={
  [wing]:{color:"#ffe7aa"}, [foil]:{color:"#ffb638"}, [strip]:{color:"#ffe9be"},
  [lens]:{color:"#76fbfa"}, [jaw]:{color:"#ff5428"}
};

function airMail(p,x,y,z,scale){
  // Three stepped feathers on either side of a pressed, split-chevron seal.
  for(const k of [-1,1]){
    for(let i=0;i<3;i++){
      const u=x+k*(.273-i*.037)*scale,v=y+(.093-i*.046)*scale;
      p.patch(wing,[[u,v,z],[u-k*.032*scale,v-.034*scale,z],
        [x+k*.096*scale,v-.073*scale,z],[x+k*.081*scale,v-.035*scale,z]]);
    }
  }
  p.disk(night,x,y-.005*scale,z,.113*scale,12);
  p.disk(bronze,x,y,z+.001,.104*scale,12);
  p.disk(foil,x,y,z+.002,.083*scale,12);
  for(const k of [-1,1])
    p.brace(night,x,y-.026*scale,x+k*.057*scale,y+.026*scale,.023*scale,z+.003);
}

function ticket(p,side){
  const depth=.314;
  p.rect(night,0,1.09,depth,.649,.141);
  p.rect("flAluminium",0,1.157,depth+.001,.675,.025);
  p.rect(strip,0,1.004,depth+.002,.374,.195);
  // Matching torn edges, a broken registration stripe and a partial postmark.
  for(let i=0;i<8;i++){
    const x=(i-4)*.04675;
    p.patch(strip,[[x,.907,depth+.002],[x+.022,.876,depth+.002],[x+.04675,.907,depth+.002]]);
    p.rect(i%2?glaze:"postReject",x+.021,1.074,depth+.004,.03,.018);
  }
  p.rect(bronze,-.047,1.011,depth+.003,.194,.022);
  p.rect(bronze,-.064,.965,depth+.003,.16,.018);
  p.disk(glaze,.104,.986,depth+.004,.053,8);
  p.disk(foil,.104,.986,depth+.005,.032,8);
  if(side>0){
    airMail(p,0,1.382,.312,1);
    return;
  }
  // The reader holds the paper against two opposing cutter teeth.
  p.rect(night,0,1.379,.311,.558,.21);
  for(const k of [-1,1]){
    for(let j=0;j<3;j++)p.rect("flSteel",k*(.128+j*.051),1.38,.313,.032,.111);
    const x=k*.224;
    p.patch(jaw,[[x+k*.054,1.114,.321],[x-k*.098,1.114,.321],
      [x-k*.04,.948,.321],[x+k*.054,.948,.321]]);
    p.rect(night,x+k*.009,1.048,.322,.034,.076);
  }
  p.disk("flSteel",0,1.38,.312,.12,12);
  p.disk(night,0,1.38,.314,.095,12);
  p.disk(lens,0,1.38,.316,.066,10);
  p.disk(glaze,0,1.38,.318,.037,10);
  p.disk(paper,-.023,1.413,.319,.015,6);
  p.rect(lens,0,1.121,.323,.494,.012);
}

// dispatchScreen builds the shell, foot and lid with the shared box primitive.
// Check the shell top against the lid and its bottom against the foot. Work
// backwards so removing the top cannot change the bottom face index.
function omitBuriedShellFaces(m){
  for(const [index,coverStart] of [[5,16],[4,8]]){
    const face=m.faces[index],lo=m.vertices[coverStart],hi=m.vertices[coverStart+6];
    if(face?.material!=="flIron" || !lo || !hi)continue;
    const inside=face.indices.every(i=>{
      const [x,y,z]=m.vertices[i];
      return x>lo[0] && x<hi[0] && y>lo[1] && y<hi[1] && z>lo[2] && z<hi[2];
    });
    if(inside)m.faces.splice(index,1);
  }
}

export function returnSlot(models,row){
  const box=models.find(m=>m.id==="frontline-screen-4");
  omitBuriedShellFaces(row);
  omitBuriedShellFaces(box);
  for(const side of [-1,1]){
    // Both fittings stay inside the existing rim. Mirror the artwork so
    // the ticket's postmark is on the reader's left from either curb.
    const p=panel(box,([x,y,z])=>[side*x/.9,y/1.85,side*z/.65],side);
    p.rect(night,0,1.166,.305,.755,.84);
    p.rect(bronze,0,1.166,.307,.722,.809);
    p.rect(glaze,0,1.166,.309,.701,.787);
    ticket(p,side);
    const bank=panel(row,([x,y,z])=>[x/3.8,y/1.85,side*z/.75],side);
    const x=-3.8*.893/8-.076;
    bank.rect(night,x,1.381,.352,.56,.287);
    bank.rect(glaze,x,1.381,.354,.539,.264);
    airMail(bank,x,1.381,.356,.88);
  }
}
