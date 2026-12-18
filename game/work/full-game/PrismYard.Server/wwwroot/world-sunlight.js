// Heights seen from the sun are static. One offscreen draw per district gives
// floors, stairs and walls the same occluders, including gaps between slats.
const mapSize = 512;
const vertex = `
  attribute vec3 position;
  uniform vec4 shadowExtent;
  uniform vec4 shadowLight;
  varying float altitude;
  void main() {
    vec2 uv = (position.xz - position.y * shadowLight.xy - shadowExtent.xy) * shadowExtent.zw;
    altitude = (position.y - shadowLight.z) * shadowLight.w;
    gl_Position = vec4(uv*2.0-1.0, 1.0-2.0*altitude, 1.0);
  }`;
const fragment = `
  precision mediump float;
  varying float altitude;
  void main() {
    float value = clamp(altitude,0.0,0.9999)*255.0;
    gl_FragColor = vec4(floor(value)/255.0,fract(value),0.0,1.0);
  }`;

export function shaderProgram(gl, vertexSource, fragmentSource) {
  const program = gl.createProgram();
  for (const [kind, source] of [[gl.VERTEX_SHADER,vertexSource],[gl.FRAGMENT_SHADER,fragmentSource]]) {
    const shader = gl.createShader(kind);
    gl.shaderSource(shader,source);
    gl.compileShader(shader);
    if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
  return program;
}

export class WorldSunlight {
  constructor(gl) {
    this.gl=gl;
    this.program=shaderProgram(gl,vertex,fragment);
    this.position=gl.getAttribLocation(this.program,"position");
    this.extentUniform=gl.getUniformLocation(this.program,"shadowExtent");
    this.lightUniform=gl.getUniformLocation(this.program,"shadowLight");
    this.texture=gl.createTexture();
  }

  bake(buffer, geometry, mainProgram, mainAttributes) {
    const gl=this.gl, {data,light}=geometry;
    const slopeX=light[0]/Math.max(.08,light[1]), slopeZ=light[2]/Math.max(.08,light[1]);
    let u0=Infinity,u1=-Infinity,v0=Infinity,v1=-Infinity,y0=Infinity,y1=-Infinity;
    for(let i=0;i<data.length;i+=8) {
      const y=data[i+1], u=data[i]-y*slopeX, v=data[i+2]-y*slopeZ;
      u0=Math.min(u0,u);u1=Math.max(u1,u);v0=Math.min(v0,v);v1=Math.max(v1,v);
      y0=Math.min(y0,y);y1=Math.max(y1,y);
    }
    this.extent=[u0-1,v0-1,1/(u1-u0+2),1/(v1-v0+2)];
    this.light=[slopeX,slopeZ,y0-1,1/(y1-y0+2)];
    gl.bindTexture(gl.TEXTURE_2D,this.texture);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,mapSize,mapSize,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
    for(const edge of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,edge,gl.CLAMP_TO_EDGE);
    for(const filter of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,filter,gl.NEAREST);
    const depth=gl.createRenderbuffer(), frame=gl.createFramebuffer();
    gl.bindRenderbuffer(gl.RENDERBUFFER,depth);
    gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT16,mapSize,mapSize);
    gl.bindFramebuffer(gl.FRAMEBUFFER,frame);
    gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,this.texture,0);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,depth);
    gl.viewport(0,0,mapSize,mapSize);
    gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    gl.useProgram(this.program);
    for(const attribute of mainAttributes)gl.disableVertexAttribArray(attribute);
    gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
    gl.enableVertexAttribArray(this.position);
    gl.vertexAttribPointer(this.position,3,gl.FLOAT,false,32,0);
    gl.uniform4fv(this.extentUniform,this.extent);
    gl.uniform4fv(this.lightUniform,this.light);
    gl.drawArrays(gl.TRIANGLES,0,data.length/8);
    gl.disableVertexAttribArray(this.position);
    for(const attribute of mainAttributes)gl.enableVertexAttribArray(attribute);
    gl.useProgram(mainProgram);
    gl.bindFramebuffer(gl.FRAMEBUFFER,null);
    gl.bindRenderbuffer(gl.RENDERBUFFER,null);
    gl.deleteFramebuffer(frame);
    gl.deleteRenderbuffer(depth);
  }
}

// Four neighbouring depth comparisons soften shadow boundaries without letting a
// tall building blend its height into an adjacent patch of sunlit pavement.
export const sampleSunlight = `
  uniform sampler2D shadowMap;
  uniform mediump vec4 shadowLight;
  vec2 blocked(vec2 uv,float height) {
    vec2 packedHeight=texture2D(shadowMap,uv).rg;
    float clearance=(dot(packedHeight,vec2(1.0,1.0/255.0))-height)/shadowLight.w;
    float cover=step(0.0,clearance);
    return vec2(cover,cover*(1.0-smoothstep(.15,2.1,clearance)));
  }
  vec2 shadeAt(vec3 coord,vec3 normal) {
    vec2 uv=coord.xy;
    float bias=mix(.70,.12,max(normal.y,0.0));
    float height=coord.z+bias*shadowLight.w;
    vec2 texel=uv*${mapSize}.0-.5, fraction=fract(texel);
    vec2 corner=(floor(texel)+.5)/${mapSize}.0, stepUV=vec2(1.0/${mapSize}.0,0.0);
    return mix(mix(blocked(corner,height),blocked(corner+stepUV.xy,height),fraction.x),
               mix(blocked(corner+stepUV.yx,height),blocked(corner+stepUV.xx,height),fraction.x),fraction.y);
  }`;
