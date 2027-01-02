// What light does where it lands: a pool of it on the ground, and the damp air it goes through on the way.
// The street's own light was measured beforehand and cannot move. This is for the lights that do: a bicycle lamp, and an old streetlight that cannot make up its mind.
import * as THREE from 'three';
const FOG = `uniform float uF; float fogs(vec3 p){ float d=length(cameraPosition-p)*uF; return exp(-d*d); }`;
// on the ground: it brightens what is there by what that is, so that asphalt stays asphalt and grass stays grass
const ground = (frag, u) => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  uniforms: { uK: { value: 1 }, uC: { value: new THREE.Color() }, uF: { value: .0085 }, ...u }, vertexShader: 'varying vec3 w; varying vec2 p; void main(){ vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; p=position.xz; gl_Position=projectionMatrix*viewMatrix*q; }', fragmentShader: `varying vec3 w; varying vec2 p; uniform float uK; uniform vec3 uC; ${Object.keys(u || {}).map(n => `uniform float ${n}; `).join('')}${FOG} void main(){ float a=0.; ${frag} gl_FragColor=vec4(uC*a*uK*fogs(w),1.); }` });
// under a lamp that hangs h over it. high(x, z): how high the ground is there (over kerbs and verges)
export function pool(x, z, h, r, c, high) {
  const g = new THREE.PlaneGeometry(2 * r, 2 * r, 44, 44).rotateX(-Math.PI / 2), a = g.attributes.position; for (let i = 0; i < a.count; i++) a.setY(i, high(x + a.getX(i), z + a.getZ(i)) + .018);
  const m = new THREE.Mesh(g, ground('float d=length(p); a=pow(1.+d*d/(uH*uH),-2.)*(1.-smoothstep(uR*.45,uR,d));', { uH: { value: h * .62 }, uR: { value: r } })); m.material.uniforms.uC.value.set(c); m.position.set(x, 0, z); m.renderOrder = 2; m.frustumCulled = true; return m;
}
// in front of a bicycle: near it a narrow strip, then the bright spot, then less and less. it lies flat on the road, however the bicycle leans
export function spot(c) { const g = new THREE.PlaneGeometry(3.6, 9.5).rotateX(-Math.PI / 2).translate(0, 0, 5.3), m = new THREE.Mesh(g, ground('float z=p.y,s=.20+.115*z,q=p.x/s; a=exp(-q*q)*smoothstep(.7,2.3,z)*(1.-smoothstep(5.,9.8,z))*(.35+1.15*exp(-(z-3.3)*(z-3.3)*.45));')); m.material.uniforms.uC.value.set(c); m.renderOrder = 2; return m; }
// the air under it. thick near the lamp, nothing at the edge, and never a wall when one rides through
export function shaft(h, r, c) {
  const g = new THREE.CylinderGeometry(.10, r, h, 80, 1, true).translate(0, -h / 2, 0), m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, blending: THREE.AdditiveBlending, uniforms: { uK: { value: 1 }, uC: { value: new THREE.Color(c) }, uF: { value: .0085 }, uH: { value: h } },
    vertexShader: 'varying vec3 w,n; varying float t; uniform float uH; void main(){ vec4 q=modelMatrix*vec4(position,1.); w=q.xyz; n=normalize(mat3(modelMatrix)*normal); t=-position.y/uH; gl_Position=projectionMatrix*viewMatrix*q; }',
    fragmentShader: `varying vec3 w,n; varying float t; uniform float uK; uniform vec3 uC; ${FOG} void main(){ vec3 v=cameraPosition-w; float d=length(v); vec2 a=normalize(n.xz),b=normalize(v.xz+1e-5); float e=abs(dot(a,b)); e=e*e*e; float k=pow(1.-t,1.7)*.85+.06*(1.-t); gl_FragColor=vec4(uC*k*e*uK*smoothstep(1.2,6.,d)*fogs(w),1.); }` })); m.renderOrder = 3; return m;
}
// a lamp one looks into: a small hot point, and very little very far around it. (as numbers, not as a picture: eight bits would show as rings in the dark)
let FT = null; export function flare(c) {
  if (!FT) { const N = 128, a = new Uint16Array(N * N * 4), H = THREE.DataUtils.toHalfFloat, one = H(1); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const r = Math.hypot(i - 63.5, j - 63.5) / 63.5, v = Math.max(0, 1 - r * r), k = (j * N + i) * 4; a[k] = a[k + 1] = a[k + 2] = one; a[k + 3] = H(v * v / (1 + (r / .055) ** 2)); } FT = new THREE.DataTexture(a, N, N, THREE.RGBAFormat, THREE.HalfFloatType); FT.magFilter = FT.minFilter = THREE.LinearFilter; FT.needsUpdate = true; }
  return new THREE.Sprite(new THREE.SpriteMaterial({ map: FT, color: c, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
}
