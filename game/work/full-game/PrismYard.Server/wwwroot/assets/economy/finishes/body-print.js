const inks = {
  ember: { ground:"#924b3b", stripe:"#f5c68d", detail:"#623a37" },
  tide: { ground:"#275575", stripe:"#c9eaf0", detail:"#80b5c6" },
  aurora: { ground:"#594465", stripe:"#a4d9bd", detail:"#bc9ecb" }
};

export function slant(from, to, width, ink = "stripe") {
  return {ink, uv:[[from,0],[from+width,0],[to+width,1],[to,1]]};
}

export function line(height, width, rise = 0, ink = "stripe") {
  return {ink, uv:[[0,height],[1,height+rise],[1,height+rise+width],[0,height+width]]};
}

export function facet(u, v, halfWidth, halfHeight, ink = "stripe") {
  return {ink, uv:[[u-halfWidth,v],[u,v-halfHeight],[u+halfWidth,v],[u,v+halfHeight]]};
}

export function bodyPrint(id, patches, frontPatches) {
  return {palette:inks[id],patches,frontPatches};
}
