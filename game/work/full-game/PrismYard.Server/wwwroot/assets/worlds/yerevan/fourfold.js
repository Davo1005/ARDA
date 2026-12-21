// The hand-cut key has a hollow four-petal bow. One petal points exactly
// where the four-o'clock hour hand rests. Its captured counterpart is loose.
export const fourfoldMaterials={
  ffBrass:{color:"#edb05c"},ffIvory:{color:"#fff1bd"},
  ffJaw:{color:"#baf8e8"},ffCut:{color:"#ffab58"}
};

export function fourfoldKey(tile,kind){
  const keyway=kind==="keyway",machine=kind==="seized";
  const brass=machine?"ffJaw":"ffBrass",edge=machine?"ffCut":"ffIvory";
  // Each segment borders an actual opening in the bow. No face spans the hole.
  const leaf=[[.11,0],[.29,-.17],[.61,-.27],[.89,-.20],[1.03,0],
    [.89,.20],[.61,.27],[.29,.17]];
  for(let n=0;n<4;n++){
    const a=-Math.PI/6+n*Math.PI/2,c=Math.cos(a),s=Math.sin(a);
    const loose=machine&&n===0;
    const at=([x,y])=>{
      if(loose){x+=.49;y+=.28;}
      return [x*c-y*s,x*s+y*c];
    };
    const inner=leaf.map(([x,y])=>[.58+(x-.58)*.61,y*.46]);
    for(let i=0;i<leaf.length;i++){
      const j=(i+1)%leaf.length;
      // Only the loose petal catches the amber light between the sorter jaws.
      tile(loose?"flLamp":i===2||i===3?(machine?"flAluminium":edge):brass,[leaf[i],leaf[j],inner[j],inner[i]].map(at));
    }
    if(keyway)tile("flRubber",inner.map(at));
    if(loose){
      // The two stepped jaw tips close on the missing hour, clear of the old arm.
      for(const h of [-1,1]){
        tile("ffJaw",[[.69,h*.43],[1.16,h*.43],[1.22,h*.21],[1.10,h*.20],
          [1.04,h*.31],[.69,h*.31]].map(at));
      }
    }
  }
  if(!keyway){
    const wards=(mat,points)=>tile(mat,machine?points.map(([x,y])=>[y,-x]):points);
    wards(brass,[[-.10,-.22],[.08,-.20],[.08,-1.73],[-.10,-1.73]]);
    for(let i=0;i<4;i++){
      const y=-.92-i*.222,w=i===3?.50:.32;
      wards(i===3?edge:brass,[[.08,y],[w,y],[w,y-.14],[.08,y-.14]]);
    }
  }
  tile(edge,[[0,.20],[.20,0],[0,-.20],[-.20,0]]);
}
