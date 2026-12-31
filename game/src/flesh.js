// What people are made of: skin, eyes, hair and cloth. the heads were sculpted by artists (Microsoft Rocketbox, MIT); this is only how the light falls on them.
import * as THREE from 'three';
import { tex, GAIN } from './world.js';
const LAM = THREE.ShaderChunk.lights_lambert_pars_fragment, DOT = 'float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', ADD = 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );';
const V3 = (...a) => new THREE.Vector3(...a);
const WARM = { dell: [.20, .15, .125], zach: [.24, .175, .145] };
// hair twice over: once solid, and once more for the fine ends, which you can see through
export function fringe(o) { const f = o.clone(), m = o.material.clone(); m.onBeforeCompile = (s, r) => { o.material.onBeforeCompile(s, r); s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', 'if(diffuseColor.a>.72||diffuseColor.a<.03) discard; diffuseColor.a=smoothstep(.02,.62,diffuseColor.a);'); }; m.customProgramCacheKey = () => 'kf'; m.alphaTest = 0; m.transparent = true; m.forceSinglePass = true; m.depthWrite = false; f.material = m; f.castShadow = false; f.renderOrder = 3; f.frustumCulled = o.frustumCulled; f.boundingSphere = o.boundingSphere; return f; }
// light goes a little way into skin and comes out warmer; and there is a thin shine on top. WRAP is that.
// the heads: skin, hair, eyes and mouth are all on one photographed sheet; loose locks and lashes on another
const SHEET = { j_face: 'face', j_mane: 'face', j_ball: 'face', j_mouth: 'face', j_lash: 'strand', j_strand: 'strand' };
const WRAP = 'vec3 dotNL = saturate( ( dot( geometryNormal, directLight.direction ) + uWarm ) / ( 1. + uWarm ) ); dotNL*=dotNL*.25+.75; vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(geometryNormal,hv)),nl=saturate(dot(geometryNormal,directLight.direction)*1.6+.05),fr=.35+.65*pow(1.-saturate(dot(geometryViewDir,hv)),4.); reflectedLight.directDiffuse+=directLight.color*nl*fr*(pow(nh,14.)*.045+pow(nh,58.)*.060)*smoothstep(.06,.30,material.diffuseColor.g);';
const TONE = { josie: [1.04, 1.22, 1.38], tess: [.98, 1.18, 1.32], zach: [1.10, 1.18, 1.18], dell: [1.34, 1.78, 1.86] };      // under these lamps the photographs come out too brown
const HAIR = { josie: [.86, .90, .96], tess: [.70, .72, .78] };
function headpiece(o, J, who, jobs, n) {
  const P = who[0] + '_', face = n === 'j_face', mane = n === 'j_mane', ball = n === 'j_ball', mouth = n === 'j_mouth', loose = n === 'j_strand', lash = n === 'j_lash', m = new THREE.MeshLambertMaterial({ vertexColors: true, side: loose || lash ? 2 : 0 });
  if (face) m.color.setRGB(...(TONE[who] || [1, 1, 1])); if (mane || loose) m.color.setRGB(...(HAIR[who] || [1, 1, 1])); if (loose) m.alphaTest = .5; if (lash) { m.transparent = true; m.depthWrite = false; }
  jobs.push(tex('assets/tex/' + P + SHEET[n] + '.webp', true, false).then(t => { m.map = t; t.anisotropy = 8; m.needsUpdate = true; })); if (face || mane) jobs.push(tex('assets/tex/' + P + 'face_n.webp', false, false).then(t => { m.normalMap = t; m.normalScale.set(.75, -.75); m.needsUpdate = true; }));
  const u = { uRim: J.rim, uWarm: { value: V3(...(WARM[who] || [.24, .185, .160])) }, uMo: J.uMo, uLid: J.uLid, uPit: J.uPit };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); let f = 'uniform vec3 uRim,uWarm; uniform float uMo;\n' + s.fragmentShader, glow = '';
    if (face) { f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, WRAP)); glow = 'float sp=pow(clamp(dot(normalize(vv+vec3(-.25,.85,.3)),nn),0.,1.),22.); outgoingLight+=uRim*(sp*.40+f*(.20+diffuseColor.rgb));'; }
    else if (mane || loose) {
      if (loose) f = f.replace('#include <alphatest_fragment>', '{ vec2 px=vMapUv*2048.; float lod=max(0.,.5*log2(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px))))); diffuseColor.a*=1.+lod*.25; }\n#include <alphatest_fragment>');
      f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, 'float dotNL=saturate((dot(geometryNormal,directLight.direction)+.35)/1.35);').replace(ADD, ADD + ' { vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(geometryNormal,hv)),lit=smoothstep(-.1,.5,dot(geometryNormal,directLight.direction)); reflectedLight.directDiffuse+=directLight.color*lit*(material.diffuseColor*pow(nh,9.)*.36+vec3(.018)*pow(nh,34.)*smoothstep(.02,.16,material.diffuseColor.g)); }'));
      glow = 'outgoingLight+=uRim*f*diffuseColor.rgb*1.6;'; }
    else if (ball) {
      s.vertexShader = 'varying vec3 vAx,vUp_; varying float vSide;\n' + s.vertexShader.replace('#include <skinning_vertex>', '#include <skinning_vertex>\n{ mat3 k=mat3(bindMatrixInverse*(skinWeight.x*boneMatX+skinWeight.y*boneMatY+skinWeight.z*boneMatZ+skinWeight.w*boneMatW)*bindMatrix); vAx=normalMatrix*(k*vec3(0.,0.,1.)); vUp_=normalMatrix*(k*vec3(0.,1.,0.)); vSide=step(0.,position.x); }');
      f = 'varying vec3 vAx,vUp_; varying float vSide; uniform vec4 uLid; uniform vec2 uPit; vec3 eN; float eS;\n' + f.replace('#include <map_fragment>', `#include <map_fragment>
        vec3 A_=normalize(vAx),U_=normalize(vUp_-A_*dot(vUp_,A_)),R_=cross(U_,A_),n_=normalize(vNormal); vec3 p=vec3(dot(n_,R_),dot(n_,U_),dot(n_,A_)); float pit=vSide>.5?uPit.x:uPit.y,yh=p.y*cos(pit)-p.z*sin(pit),top=vSide>.5?uLid.x:uLid.y,bot=vSide>.5?uLid.z:uLid.w; eS=(1.-.42*smoothstep(.30,-.04,top-yh))*(1.-.12*smoothstep(.20,-.02,yh-bot))*(1.-.25*smoothstep(.55,1.,abs(p.x))); diffuseColor.rgb*=eS*1.12; eN=normalize(mix(n_,normalize(n_+(R_*p.x+U_*p.y)*.55),smoothstep(1.12,.92,length(p.xy)/.475)));`).replace('#include <normal_fragment_maps>', 'normal=normalize(mix(normal,normalize(vAx),.42));').replace('#include <lights_lambert_pars_fragment>', LAM.replace(ADD, ADD + ' { vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(eN,hv)); reflectedLight.directDiffuse+=directLight.color*(pow(nh,1100.)*2.2+pow(nh,70.)*.03)*eS*step(0.,dot(eN,directLight.direction)); }'));
      glow = 'float a1=pow(clamp(dot(eN,normalize(vv+vec3(-.20,.34,.12))),0.,1.),1300.)*2.4, a2=pow(clamp(dot(eN,normalize(vv+vec3(.34,-.16,.05))),0.,1.),260.)*.12; vec3 rf_=reflect(-vv,eN); float sky=smoothstep(.05,.9,rf_.y)*.035; outgoingLight+=vec3(.92,.96,1.)*(a1*(.30+uRim*4.5)+(a2+sky)*uRim*4.)*smoothstep(.30,.75,eS);'; }
    else if (mouth) f = f.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=uMo;').replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, 'float dotNL=.55+.25*saturate(dot(geometryViewDir,directLight.direction));'));
    s.fragmentShader = f.replace('#include <opaque_fragment>', `{ vec3 vv=normalize(vViewPosition), nn=normalize(normal); float f=pow(1.-clamp(dot(nn,vv),0.,1.),3.); ${glow} }\n#include <opaque_fragment>`);
  }; m.customProgramCacheKey = () => 'k' + n; return m;
}
export function material(o, J, who, jobs) {
  const file = o.material.name, n = file.replace(/^._/, 'j_'); if (SHEET[n]) return headpiece(o, J, who, jobs, n); const skin = n === 'j_skin', cloth = n === 'j_coat' || n === 'j_tee', m = new THREE.MeshLambertMaterial({ vertexColors: true, side: n === 'j_coat' || n === 'canvas' ? 2 : 0 });
  m.color.setScalar(GAIN[n] || 1); if (skin && who === 'dell') m.color.multiply(new THREE.Color(.90, 1.02, 1.18));
  jobs.push(tex('assets/tex/' + file + '.webp', true, n === 'canvas' || n === 'metal').then(t => { m.map = t; m.needsUpdate = true; })); if (cloth) jobs.push(tex('assets/tex/' + file + '_n.webp', false, false).then(t => { m.normalMap = t; m.normalScale.setScalar(n === 'j_tee' ? 1.5 : .9); m.needsUpdate = true; }));
  const u = { uRim: J.rim, uWarm: { value: V3(...(WARM[who] || [.24, .185, .160])) } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); let f = 'uniform vec3 uRim,uWarm;\n' + s.fragmentShader, glow = 'outgoingLight+=uRim*f*(.09+diffuseColor.rgb*1.15);';
    if (skin) { f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, WRAP)); glow = 'float sp=pow(clamp(dot(normalize(vv+vec3(-.25,.85,.3)),nn),0.,1.),22.); outgoingLight+=uRim*smoothstep(.05,.25,diffuseColor.g)*(sp*.55+f*(.25+diffuseColor.rgb));'; }
    s.fragmentShader = f.replace('#include <opaque_fragment>', `{ vec3 vv=normalize(vViewPosition), nn=normalize(normal); float f=pow(1.-clamp(dot(nn,vv),0.,1.),3.); ${glow} }\n#include <opaque_fragment>`);
  }; m.customProgramCacheKey = () => 'j' + (skin ? 's' : 'c'); return m;
}
