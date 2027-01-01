// What people are made of: skin, eyes, hair and cloth. the heads were sculpted by artists (Microsoft Rocketbox, MIT); this is only how the light falls on them.
import * as THREE from 'three';
import { tex, GAIN } from './world.js';
const LAM = THREE.ShaderChunk.lights_lambert_pars_fragment, DOT = 'float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', ADD = 'reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );';
const V3 = (...a) => new THREE.Vector3(...a);
// close to somebody there is a soft light beside the camera, as in films, so that no face drowns in the dark
const FILL = 'outgoingLight+=diffuseColor.rgb*vec3(1.,.92,.84)*smoothstep(3.4,1.2,length(vViewPosition))*.13*(.25+.75*clamp(dot(nn,normalize(vv+vec3(-.55,.40,0.))),0.,1.));';
const WARM = {};
// when the camera has no room but inside her she fades, all of her alike, so that nobody ever sees what is in there. 1: all there, 0: gone
const MELT = '#include <clipping_planes_fragment>', melt = f => 'uniform float uFade;\n' + f.replace(MELT, MELT + '\nif(uFade<1.&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=uFade) discard;\n');
// hair twice over: once solid, and once more for the fine ends, which you can see through
export const SEA = { value: new THREE.Vector4(0, 0, 0, 0) }; const WADE = `if(uSea.w>0.){ vec3 wp=-vViewPosition*mat3(viewMatrix)+cameraPosition; if(length(wp.xz-uSea.xy)<.86){ float h=wp.y-uSea.z-.004*sin(wp.x*41.+wp.z*23.+uSea.w*6.); float wob=.022*sin(wp.x*57.+wp.y*9.)+.016*sin(wp.z*71.-wp.y*13.); outgoingLight*=mix(1.,.42,smoothstep(.17,.11,h+wob)); outgoingLight=mix(outgoingLight*vec3(.62,.86,1.)+vec3(.004,.016,.026),outgoingLight,smoothstep(-.004,.004,h)); outgoingLight+=vec3(.030,.042,.050)*smoothstep(.007,.0,abs(h)); } }`;
export function fringe(o) { const f = o.clone(), m = o.material.clone(); m.onBeforeCompile = (s, r) => { o.material.onBeforeCompile(s, r); s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', 'if(diffuseColor.a>.72||diffuseColor.a<.03) discard; diffuseColor.a=smoothstep(.02,.62,diffuseColor.a);'); }; m.customProgramCacheKey = () => 'kf'; m.alphaTest = 0; m.transparent = true; m.forceSinglePass = true; m.depthWrite = false; f.material = m; f.castShadow = false; f.renderOrder = 3; f.frustumCulled = o.frustumCulled; f.boundingSphere = o.boundingSphere; return f; }
// light goes a little way into skin and comes out warmer; and there is a thin shine on top. WRAP is that.
// the heads: skin, hair, eyes and mouth are all on one photographed sheet; loose locks and lashes on another
const SHEET = { j_face: 'face', j_mane: 'face', j_ball: 'face', j_mouth: 'face', j_lash: 'strand', j_strand: 'strand' };
const WRAP = 'vec3 dotNL = saturate( ( dot( geometryNormal, directLight.direction ) + uWarm ) / ( 1. + uWarm ) ); dotNL*=dotNL*.25+.75; vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(geometryNormal,hv)),nl=saturate(dot(geometryNormal,directLight.direction)*1.6+.05),fr=.35+.65*pow(1.-saturate(dot(geometryViewDir,hv)),4.); reflectedLight.directDiffuse+=directLight.color*nl*fr*(pow(nh,14.)*.045+pow(nh,58.)*.060)*smoothstep(.06,.30,material.diffuseColor.g);';
const TONE = { josie: [1, 1, 1], tess: [1, 1, 1], zach: [1, 1, 1], dell: [1, 1, 1] };
const IRIS = { josie: ['#94602f', '#53301a', '#1c0f0a'], tess: ['#8aa39a', '#4c6e70', '#1c2c30'], zach: ['#93794a', '#5a4729', '#1f170d'], dell: ['#93a9b3', '#5d7684', '#26343c'] };
const PAINTED = { josie: 1, tess: 1, zach: 1, dell: 1 };
const HAIR = { josie: [.92, .99, 1.08], tess: [.92, .92, .94] };
function headpiece(o, J, who, jobs, n) {
  const P = who[0] + '_', face = n === 'j_face', mane = n === 'j_mane', ball = n === 'j_ball', mouth = n === 'j_mouth', loose = n === 'j_strand', lash = n === 'j_lash', m = new THREE.MeshLambertMaterial({ vertexColors: true, side: loose || lash ? 2 : 0 });
  if (face) m.color.setRGB(...(TONE[who] || [1, 1, 1])); if (mane || loose) m.color.setRGB(...(HAIR[who] || [1, 1, 1])); if (loose) m.alphaTest = .5; if (lash) { m.transparent = true; m.depthWrite = false; }
  jobs.push(tex('assets/tex/' + P + SHEET[n] + '.webp', true, false).then(t => { m.map = t; t.anisotropy = 8; m.needsUpdate = true; })); if (face || mane) jobs.push(tex('assets/tex/' + P + 'face_n.webp', false, false).then(t => { m.normalMap = t; m.normalScale.set(PAINTED[who] ? .22 : .75, PAINTED[who] ? -.22 : -.75); m.needsUpdate = true; }));
  const u = { uFade: J.fade ||= { value: 1 }, uRim: J.rim, uWarm: { value: V3(...(WARM[who] || [.24, .185, .160])) }, uMo: J.uMo, uLid: J.uLid, uPit: J.uPit };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u); let f = 'uniform vec3 uRim,uWarm; uniform float uMo;\n' + s.fragmentShader, glow = '';
    if (face) { f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, WRAP)); glow = 'float sp=pow(clamp(dot(normalize(vv+vec3(-.25,.85,.3)),nn),0.,1.),22.); outgoingLight+=uRim*smoothstep(.10,.30,diffuseColor.g)*(sp*.40+f*(.20+diffuseColor.rgb))+uRim*f*diffuseColor.rgb*.5*(1.-smoothstep(.10,.30,diffuseColor.g));'; }
    else if (mane || loose) {
      if (loose) f = f.replace('#include <alphatest_fragment>', '{ vec2 px=vMapUv*2048.; float lod=max(0.,.5*log2(max(dot(dFdx(px),dFdx(px)),dot(dFdy(px),dFdy(px))))); diffuseColor.a*=1.+lod*.25; }\n#include <alphatest_fragment>');
      f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, 'float dotNL=saturate((dot(geometryNormal,directLight.direction)+.35)/1.35);').replace(ADD, ADD + ' { vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(geometryNormal,hv)),lit=smoothstep(-.1,.5,dot(geometryNormal,directLight.direction)); reflectedLight.directDiffuse+=directLight.color*lit*(material.diffuseColor*pow(nh,9.)*.36+vec3(.018)*pow(nh,34.)*smoothstep(.02,.16,material.diffuseColor.g)); }'));
      glow = 'outgoingLight+=uRim*f*diffuseColor.rgb*1.6;'; }
    else if (ball) {      // an eye, drawn: a ring, a colour that is lighter below, a pupil. exact, however close you get
      const c = IRIS[who] || IRIS.josie; Object.assign(s.uniforms, { uEye: J.uEye, uC: { value: c.map(k => new THREE.Color(k)) } });
      s.vertexShader = 'varying vec3 vAx,vUp_,vE; varying float vSide; uniform vec3 uEye[2];\n' + s.vertexShader.replace('#include <skinning_vertex>', '#include <skinning_vertex>\n{ mat3 k=mat3(bindMatrixInverse*(skinWeight.x*boneMatX+skinWeight.y*boneMatY+skinWeight.z*boneMatZ+skinWeight.w*boneMatW)*bindMatrix); vAx=normalMatrix*(k*vec3(0.,0.,1.)); vUp_=normalMatrix*(k*vec3(0.,1.,0.)); vSide=step(0.,position.x); vE=position-(position.x>0.?uEye[0]:uEye[1]); }');
      f = 'varying vec3 vAx,vUp_,vE; varying float vSide; uniform vec4 uLid; uniform vec2 uPit; uniform vec3 uC[3]; vec3 eN; float eS;\n' + f.replace('#include <map_fragment>', `
        vec3 A_=normalize(vAx),U_=normalize(vUp_-A_*dot(vUp_,A_)),R_=cross(U_,A_),p=normalize(vE); vec3 n_=normalize(R_*p.x+U_*p.y+A_*p.z); float pit=vSide>.5?uPit.x:uPit.y,yh=p.y*cos(pit)-p.z*sin(pit),top=vSide>.5?uLid.x:uLid.y,bot=vSide>.5?uLid.z:uLid.w;
        float rr=length(p.xy)/IR, w_=fwidth(rr)*1.2, an=atan(p.y,p.x), th=.5+.5*sin(an*9.+sin(an*5.)*1.7)*sin(an*23.+1.3); vec3 ir=mix(uC[1],uC[0],smoothstep(.55,-.75,p.y/IR)*.85+.15*th); ir=mix(ir,uC[0]*1.18,smoothstep(.62,.36,rr)*smoothstep(.2,-.8,p.y/IR)*.6); ir=mix(ir,uC[2],smoothstep(.76,.97,rr)); ir*=mix(.035,1.,smoothstep(.40-w_,.45+w_,rr));
        vec3 wh=mix(vec3(.60,.555,.52),vec3(.50,.27,.22),smoothstep(.55,1.,abs(p.x))*.55); if(p.z<.0) wh*=.3; diffuseColor.rgb=mix(ir,wh,smoothstep(.97-w_,1.03+w_,rr)); eS=(1.-.55*smoothstep(.34,-.02,top-yh))*(1.-.10*smoothstep(.20,-.02,yh-bot)); diffuseColor.rgb*=eS; eN=normalize(mix(n_,normalize(n_+(R_*p.x+U_*p.y)*.5),smoothstep(1.15,.95,rr)));`.replaceAll('IR', ".440")).replace('#include <normal_fragment_maps>', 'normal=normalize(mix(n_,normalize(vAx),.50));').replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, 'float dotNL=saturate((dot(geometryNormal,directLight.direction)+.35)/1.35);').replace(ADD, ADD + ' { vec3 hv=normalize(directLight.direction+geometryViewDir); float nh=saturate(dot(eN,hv)); reflectedLight.directDiffuse+=directLight.color*pow(nh,420.)*1.3*eS*step(0.,dot(eN,directLight.direction)); }'));
      glow = 'float a1=smoothstep(.9962,.9980,dot(eN,normalize(vv+vec3(-.24,.42,.12)))), a2=pow(clamp(dot(eN,normalize(vv+vec3(.34,-.30,.05))),0.,1.),120.)*.10; outgoingLight+=vec3(.95,.96,1.)*(a1*(.22+uRim*3.2)+a2*uRim*3.)*smoothstep(.40,.75,eS);'; }
    else if (mouth) f = f.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=uMo;').replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, 'float dotNL=.55+.25*saturate(dot(geometryViewDir,directLight.direction));'));
    s.fragmentShader = melt(f).replace('#include <opaque_fragment>', `{ vec3 vv=normalize(vViewPosition), nn=normalize(normal); float f=pow(1.-clamp(dot(nn,vv),0.,1.),3.); ${FILL} ${glow} }\n#include <opaque_fragment>`);
  }; m.customProgramCacheKey = () => 'k' + n; return m;
}
// what is worn underneath stays underneath: for the eye it lies a finger's breadth further away than it is (metres; position is the place on the untouched body)
const LAYER = { jeans: '-.016*smoothstep(.50,.66,position.y)', tee: '-.007', hem: '-.007', sleeves: '-.006', shoes: '-.007*smoothstep(.055,.095,position.y)', canvas: '.005', apron: '.006' };
export function material(o, J, who, jobs) {
  const file = o.material.name, n = file.replace(/^._/, 'j_'); if (SHEET[n]) return headpiece(o, J, who, jobs, n); const skin = n === 'j_skin', cloth = n === 'j_coat' || n === 'j_tee', m = new THREE.MeshLambertMaterial({ vertexColors: true, side: n === 'j_coat' || n === 'canvas' ? 2 : 0 }), lay = LAYER[o.name.split(/[._]/)[0]] || '';
  m.color.setScalar(GAIN[n] || 1); if (skin && who === 'dell') m.color.multiply(new THREE.Color(.90, 1.02, 1.18));
  jobs.push(tex('assets/tex/' + file + '.webp', true, n === 'canvas' || n === 'metal').then(t => { m.map = t; m.needsUpdate = true; })); if (cloth) jobs.push(tex('assets/tex/' + file + '_n.webp', false, false).then(t => { m.normalMap = t; m.normalScale.setScalar(n === 'j_tee' ? 1.5 : .9); m.needsUpdate = true; }));
  const u = { uFade: J.fade ||= { value: 1 }, uRim: J.rim, uWarm: { value: V3(...(WARM[who] || [.24, .185, .160])) } };
  u.uSea = SEA; m.onBeforeCompile = s => {
    if (lay) s.vertexShader = s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\n{ vec4 q=projectionMatrix*vec4(mvPosition.xyz*(1.-(${lay})/max(.1,length(mvPosition.xyz))),1.); gl_Position.z=q.z/q.w*gl_Position.w; }`);
    Object.assign(s.uniforms, u); let f = 'uniform vec3 uRim,uWarm; uniform vec4 uSea;\n' + s.fragmentShader, glow = 'outgoingLight+=uRim*f*(.09+diffuseColor.rgb*1.15);';
    if (skin) { f = f.replace('#include <lights_lambert_pars_fragment>', LAM.replace(DOT, WRAP)); glow = 'float sp=pow(clamp(dot(normalize(vv+vec3(-.25,.85,.3)),nn),0.,1.),22.); outgoingLight+=uRim*smoothstep(.05,.25,diffuseColor.g)*(sp*.55+f*(.25+diffuseColor.rgb));'; }
    s.fragmentShader = melt(f).replace('#include <opaque_fragment>', `{ vec3 vv=normalize(vViewPosition), nn=normalize(normal); float f=pow(1.-clamp(dot(nn,vv),0.,1.),3.); ${FILL} ${glow} ${WADE} }\n#include <opaque_fragment>`);
  }; m.customProgramCacheKey = () => 'j' + (skin ? 's' : 'c') + lay; return m;
}
