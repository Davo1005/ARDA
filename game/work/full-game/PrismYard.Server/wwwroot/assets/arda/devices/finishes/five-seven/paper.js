// A 100 × 30 illustration field. Shapes are laid down from background to foreground.
export const cut = (ink, points) => ({ink, points});

export function oval(ink, x, y, rx, ry, sides=12) {
  return cut(ink,Array.from({length:sides},(_,i)=>{
    const angle=i*2*Math.PI/sides;
    return [x+rx*Math.cos(angle),y+ry*Math.sin(angle)];
  }));
}

export function line(ink, points, width) {
  return points.slice(1).map(([x,y],i)=>{
    const [a,b]=points[i], length=Math.hypot(x-a,y-b);
    const dx=-(y-b)*width/(2*length), dy=(x-a)*width/(2*length);
    return cut(ink,[[a+dx,b+dy],[a-dx,b-dy],[x-dx,y-dy],[x+dx,y+dy]]);
  });
}
