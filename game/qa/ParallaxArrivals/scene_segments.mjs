export const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]];
const cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];

// Intersect the entire torso segment with either side of a published triangle.
// Precompute the axes for barycentric coordinates, scaled by squared area.
export function triangle(a,b,c) {
  const u=sub(b,a),v=sub(c,a),n=cross(u,v),offset=dot(n,a);
  const axes=[cross(v,n),cross(n,u)], area=dot(n,n);
  return (p,d)=>{
    const scale=dot(n,d);
    if(Math.abs(scale)<1e-12)return false;
    const t=(offset-dot(n,p))/scale;
    if(t<=0||t>=1)return false;
    const q=[p[0]+t*d[0]-a[0],p[1]+t*d[1]-a[1],p[2]+t*d[2]-a[2]];
    const x=dot(q,axes[0]),y=dot(q,axes[1]);
    return x>=0&&y>=0&&x+y<=area?t:false;
  };
}

// Traverse the dressed, transformed static scene, including both sides of each
// fan triangle. Split by the longest axis so all 128 assignments fit in one run.
export function indexScene(scene){
  const shapeByID=new Map(scene.meshes.map(m=>[m.id,m])), all=[];
  for(const {mesh:id,position:[tx,ty,tz],rotationY,scale:[sx,sy,sz]} of scene.instances){
    const m=shapeByID.get(id),c=Math.cos(rotationY),s=Math.sin(rotationY);
    const points=m.vertices.map(([x,y,z])=>[tx+c*x*sx+s*z*sz,ty+sy*y,tz-s*x*sx+c*z*sz]);
    for(const [face,{indices,material}] of m.faces.entries()){
      const a=points[indices[0]];
      for(let j=1;j+1<indices.length;j++){
        const b=points[indices[j]],v=points[indices[j+1]];
        all.push({mesh:id,face,material,test:triangle(a,b,v),lo:[0,1,2].map(i=>Math.min(a[i],b[i],v[i])),
          hi:[0,1,2].map(i=>Math.max(a[i],b[i],v[i]))});
      }
    }
  }
  function tree(rows){
    const lo=[Infinity,Infinity,Infinity],hi=lo.map(n=>-n);
    for(const r of rows)for(let i=0;i<3;i++){
      if(r.lo[i]<lo[i])lo[i]=r.lo[i];
      if(r.hi[i]>hi[i])hi[i]=r.hi[i];
    }
    if(rows.length<=12)return {lo,hi,rows};
    const ext=sub(hi,lo),k=ext.indexOf(Math.max(...ext)),h=Math.floor(rows.length/2);
    rows.sort((a,b)=>a.lo[k]+a.hi[k]-b.lo[k]-b.hi[k]);
    return {lo,hi,left:tree(rows.slice(0,h)),right:tree(rows.slice(h))};
  }
  const root=tree(all);
  function cast(p,q){
    const d=sub(q,p),len=Math.hypot(...d),hits=[];
    function query(node){
      let near=0,far=1;
      for(let i=0;i<3;i++){
        if(d[i]===0){
          if(p[i]<node.lo[i]||p[i]>node.hi[i])return;
          continue;
        }
        const lo=(node.lo[i]-p[i])/d[i],hi=(node.hi[i]-p[i])/d[i];
        near=Math.max(near,Math.min(lo,hi));far=Math.min(far,Math.max(lo,hi));
        if(near>far)return;
      }
      if(!node.rows){query(node.left);query(node.right);return;}
      for(const r of node.rows){
        const t=r.test(p,d);
        if(!t) continue;
        const at=p.map((n,k)=>n+d[k]*t);
        hits.push([r.mesh,r.face,r.material,t*len,(1-t)*len,...at]);
      }
    }
    query(root);
    return hits.sort((a,b)=>a[3]-b[3]||a[1]-b[1]);
  }
  return {cast,count:all.length};
}
