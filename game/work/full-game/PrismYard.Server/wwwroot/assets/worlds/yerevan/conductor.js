import {box,mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const ink="flRubber",base="flSteel",rim="flAluminium",brass="districtBrass",paper="flChalk",
  red="flLamp",blue="flGlow",green="clock-deepgreen",copper="flCopper",white="flSignal";

// The clockmaker set the punch to match the four o'clock tokens on the
// porters' radio and the sorter. Dial coordinates are in metres.
function handPunch(p){
  p.rect(green,0,.967,.413,.995,1.46);
  p.disk(ink,0,1.228,.417,.42,24);
  p.band(brass,0,1.228,.405,.363,.418,.449,24);
  p.disk(paper,0,1.228,.45,.363,24);
  for(let i=0;i<12;i++){
    const t=i*Math.PI/6,x=Math.sin(t),y=Math.cos(t);
    const r=i%3?.276:.244;
    p.brace(ink,r*x,1.228+r*y,.332*x,1.228+.332*y,i%3?.021:.041,.455);
  }
  p.rect(ink,0,1.344,.46,.04,.304);
  p.brace(red,0,1.228,.205,1.109,.053,.465);
  p.disk(ink,0,1.228,.47,.051,10);
  p.disk(brass,0,1.228,.475,.023,8);

  // The lever on the right has freed one perforated paper ticket.
  p.rect(ink,0,.522,.423,.868,.461);
  p.rect(copper,-.106,.658,.432,.582,.074);
  p.rect(paper,-.106,.504,.439,.464,.275);
  p.rect(green,-.153,.531,.446,.248,.051);
  for(let i=0;i<5;i++)p.disk(ink,-.27+i*.08,.405,.449,.016,6);
  p.disk(brass,.271,.451,.434,.093,12);
  p.brace(rim,.271,.451,.338,.695,.053,.445);
  p.rect(red,.338,.691,.46,.185,.082);
}

// The same ticket is refused on the opposite side. A scanner and two
// brass jaws repeat the shape of the stalled luggage sorter.
function gate(p){
  p.rect(ink,0,.967,.414,.995,1.46);
  for(const s of [-1,1]){
    for(let i=0;i<5;i++)p.rect(base,s*.34,1.08+.11*i,.418,.219,.055);
    p.brace(copper,s*.417,.806,s*.313,.69,.054,.443);
    p.rect(brass,s*.349,.578,.446,.113,.264);
    p.rect(rim,s*.302,.572,.451,.076,.135);
    p.rect(blue,s*.395,.34,.427,.065,.059);
  }
  p.disk(base,0,1.253,.421,.375,20);
  p.band(rim,0,1.253,.339,.29,.426,.449,20);
  p.disk(ink,0,1.253,.45,.29,20);
  p.disk(blue,0,1.253,.454,.218,20);
  p.disk(ink,0,1.253,.46,.136,16);
  p.disk(white,-.07,1.337,.465,.04,8);
  p.rect(blue,0,.95,.47,.203,.029);
  p.rect(base,0,.592,.424,.485,.428);
  p.rect(ink,0,.592,.429,.422,.38);
  for(const s of [-1,1])p.brace(red,-.139,.592+s*.121,.139,.592-s*.121,.056,.438);
}

export function conductor(block,index){
  const m=mesh("frontline-screen-"+index);
  box(m,base,0,.5,0,.952,.974,.816);
  m.faces.splice(-4); // The edge rails cover the sides, and the sill and roof enclose the ends.
  box(m,"flConcrete",0,.061,0,1,.122,1);
  m.faces.splice(-2,1);
  box(m,ink,0,.966,0,1,.068,1);
  box(m,brass,0,.936,0,1,.025,.96);
  m.faces.pop(); // The roof encloses the upper surface of the brass strip.
  for(const s of [-1,1]){
    box(m,rim,s*.465,.525,0,.048,.813,.912);
    m.faces.splice(-2); // The sill and brass cornice enclose both rail ends.
    const edge=panel(m,([x,y,d])=>[s*d,y/block.h,-s*x],1);
    edge.rect(ink,0,.985,.492,.683,1.192);
    for(let i=0;i<4;i++)edge.rect(brass,0,.65+.218*i,.494,.5,.066);
    // The .81–1.676 m band holds the instruments. Scale their heights around
    // the dial centres. The backing endpoints and ticket stay at their authored heights.
    const p=panel(m,([x,y,d])=>{
      const centre=s<0?1.228:1.253;
      const height=y>.81 && y<1.676 ? centre+(y-centre)*.7 : y;
      return [-s*x*.7/block.w,height/block.h,s*d];
    },-1);
    if(s===-1)handPunch(p);
    else gate(p);
    const fascia=panel(m,([x,y,d])=>[-s*x/block.w,y/block.h,s*d],-1);
    for(const x of [-.22,0,.22])
      fascia.rect(s<0?brass:blue,x,1.605,.455,.145,.032);
    for(const x of [-.282,.282])fascia.disk(rim,x,1.59,.462,.017,8);
    fascia.rect(brass,0,.852,.455,.626,.024);
  }
  return m;
}
