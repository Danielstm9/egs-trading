// Décor : ciel, sol mouillé, usine, route, rond-point, entrepôt client, lettrages.
import * as T from '../vendor/three.bundle.min.js';
import { Bag, M, canvasTexture, FLOOR } from './truck.js';
import { FONT } from './assets.js';

/* ---------- Trajet du camion ---------- */
export const RC = new T.Vector2(460, -170);  // centre du rond-point (x, z)
export const RR = 17.5;                      // rayon de la voie
export const DEPOT_X = 830, ROAD_Z = -262;
const v = (x, z) => new T.Vector3(x, 0, z);
export const path = (() => {
  const c = new T.CurvePath();
  const line = (a, b) => c.add(new T.LineCurve3(a, b));
  const bez = (a, b, d, e) => c.add(new T.CubicBezierCurve3(a, b, d, e));
  const [rx, rz] = [RC.x, RC.y], q = RR * 0.62;
  line(v(-40, 0), v(330, 0));
  bez(v(330, 0), v(415, 0), v(rx + 2, -30), v(rx + 2, -100));
  line(v(rx + 2, -100), v(rx + 2, rz + 40));
  bez(v(rx + 2, rz + 40), v(rx + 2, rz + 24), v(rx + q, rz + RR + 3), v(rx + RR * Math.sin(1), rz + RR * Math.cos(1)));
  const N = 14, a0 = 1, a1 = Math.PI - 1;
  for (let i = 0; i < N; i++) { const f = (k) => { const a = a0 + (a1 - a0) * k / N; return v(rx + RR * Math.sin(a), rz + RR * Math.cos(a)); }; line(f(i), f(i + 1)); }
  bez(v(rx + RR * Math.sin(1), rz - RR * Math.cos(1)), v(rx + q, rz - RR - 3), v(rx + 2, rz - 24), v(rx + 2, rz - 40));
  bez(v(rx + 2, rz - 40), v(rx + 2, ROAD_Z + 6), v(rx + 26, ROAD_Z), v(rx + 70, ROAD_Z));
  line(v(rx + 70, ROAD_Z), v(DEPOT_X + 60, ROAD_Z));
  c.arcLengthDivisions = 400;
  return c;
})();
export const PATH_LEN = path.getLength();
export const pointAt = (s, out) => { // s = 0 : camion à quai
  const u = T.MathUtils.clamp((s + 40) / PATH_LEN, 0, 1);
  return out.copy(path.getPointAt(u));
};

/* ---------- Lettrages ---------- */
export function layout(rows, cap, track = 0.02, gap = 0.45) {
  const k = cap / FONT.cap, out = [];
  let width = 0; const lines = rows.map((r) => {
    let x = 0; const l = [];
    for (const ch of r) { const g = FONT.g[ch]; l.push({ ch, x: x + (g.x0 + g.x1) / 2 * k, w: (g.x1 - g.x0) * k, g }); x += g.w * k + track * cap; }
    width = Math.max(width, x); return { l, w: x - track * cap };
  });
  lines.forEach(({ l, w }, i) => { const y = (rows.length - 1 - i) * cap * (1 + gap); for (const q of l) out.push({ ...q, x: q.x - w / 2, y, k }); });
  return { letters: out, width, height: cap * (rows.length + (rows.length - 1) * gap), o: out.find((q) => q.ch === 'O') };
}
export function letterGeo(q, depth, bevel = 0) {
  const { g, k } = q, cx = (g.x0 + g.x1) / 2, ring = (r) => r.map(([x, y]) => new T.Vector2((x - cx) * k, y * k));
  const shapes = g.p.map(([outer, ...holes]) => { const s = new T.Shape(ring(outer)); s.holes = holes.map((h) => new T.Path(ring(h))); return s; });
  return new T.ExtrudeGeometry(shapes, { depth, bevelEnabled: bevel > 0, bevelSize: bevel * 0.4, bevelThickness: bevel, bevelSegments: 3 });
}

/* ---------- Ciel ---------- */
export function makeSky() {
  const u = { top: { value: new T.Color() }, mid: { value: new T.Color() }, hor: { value: new T.Color() }, glow: { value: new T.Color() }, gdir: { value: new T.Vector3(1, 0.03, 0) }, gpow: { value: 6 }, stars: { value: 1 } };
  const m = new T.Mesh(new T.SphereGeometry(1, 48, 32), new T.ShaderMaterial({
    uniforms: u, side: T.BackSide, depthWrite: false, depthTest: false, fog: false,
    vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `varying vec3 d;uniform vec3 top,mid,hor,glow,gdir;uniform float gpow,stars;
      float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
      float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
      void main(){vec3 v=normalize(d);float y=max(v.y,0.);
        vec3 c=mix(hor,mid,smoothstep(0.,.22,y));c=mix(c,top,smoothstep(.15,.75,y));
        vec2 q=v.xz/(y+.16)*vec2(.8,2.4);float cl=n(q)*.5+n(q*2.3+4.)*.3+n(q*5.1)*.2;
        c=mix(c,mix(hor,glow,.35)*1.05,smoothstep(.48,.85,cl)*.5*smoothstep(.02,.2,y)*(1.-smoothstep(.35,.8,y)));
        float g=max(dot(v,normalize(gdir)),0.);c+=glow*(pow(g,gpow)*.35+pow(g,gpow*9.)*.5);
        vec2 s=floor(v.xz/(y+.3)*170.);c+=step(.9975,h(s))*stars*smoothstep(.15,.5,y)*h(s+3.)*.6;
        c+=(h(gl_FragCoord.xy)-.5)*.006;gl_FragColor=vec4(c,1.);}`,
  }));
  m.renderOrder = -10; m.frustumCulled = false;
  return { mesh: m, u };
}

/* ---------- Sol mouillé réfléchissant ---------- */
export function makeGround(res) {
  const geo = new T.PlaneGeometry(3000, 3000);
  const mirror = new T.Reflector(geo, { textureWidth: res, textureHeight: res, clipBias: 0.002, multisample: 0 });
  mirror.rotation.x = -Math.PI / 2; mirror.position.set(400, 0, -100); mirror.updateMatrixWorld();
  const src = mirror.material.uniforms, inv = mirror.matrixWorld.clone().invert();
  const U = {
    uRefl: src.tDiffuse, uTM: src.textureMatrix, uInv: { value: inv }, uTime: { value: 0 }, uRain: { value: 1 }, uWet: { value: 1 },
    uHits: { value: Array.from({ length: 8 }, () => new T.Vector3(0, 0, -99)) },
  };
  const NOISE = `
    float gh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
    float gn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gh(i),gh(i+vec2(1,0)),f.x),mix(gh(i+vec2(0,1)),gh(i+1.),f.x),f.y);}
    float fb(vec2 p){return gn(p)*.5+gn(p*2.1+3.7)*.25+gn(p*4.3+9.1)*.125+gn(p*8.7+1.3)*.0625;}
    vec2 rip(vec2 p,float sc,float t){p*=sc;vec2 r=vec2(0.);for(int k=0;k<2;k++){vec2 o=p+float(k)*vec2(7.3,3.1);vec2 c=floor(o);float h=gh(c+float(k)*17.);float tt=t*.9+h*7.;float ph=fract(tt);vec2 ctr=vec2(.5)+.32*(vec2(gh(c+floor(tt)),gh(c+floor(tt)+5.))-.5);vec2 d=fract(o)-ctr;float l=length(d)+1e-4;float w=l-ph*.42;r+=d/l*sin(w*62.)*exp(-abs(w)*22.)*(1.-ph)*(1.-ph);}return r;}`;
  const wetMaterial = (kind) => {
    const m = new T.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9, metalness: 0 });
    m.envMapIntensity = 0.35;
    if (kind === 'road') { m.polygonOffset = true; m.polygonOffsetFactor = -2; m.polygonOffsetUnits = -2; }
    m.customProgramCacheKey = () => 'wet-' + kind;
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, U);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec2 vRd;')
        .replace('#include <fog_vertex>', '#include <fog_vertex>\nvW=(modelMatrix*vec4(position,1.)).xyz;vRd=uv;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW;varying vec2 vRd;uniform sampler2D uRefl;uniform mat4 uTM,uInv;uniform float uTime,uRain,uWet;uniform vec3 uHits[8];${NOISE}
        float bx(vec2 p,vec2 a,vec2 b,float e){vec2 q=smoothstep(a-e,a+e,p)*(1.-smoothstep(b-e,b+e,p));return q.x*q.y;}`)
        .replace('#include <color_fragment>', `
        vec2 P=vW.xz;float dist=length(cameraPosition-vW);float fine=1.-smoothstep(12.,60.,dist);
        float yard=${kind === 'road' ? '1.' : 'max(bx(P,vec2(-75.,-26.),vec2(46.,30.),.4),bx(P,vec2(612.,-420.),vec2(880.,-110.),.6))'};
        float grain=gn(P*70.)*.6+gn(P*160.)*.4;float big=fb(P*.22);
        vec3 asp=vec3(.030,.028,.030)*(.65+big)+vec3(.030)*grain*fine;
        vec2 cell=P*.017;float ang=.5;cell=mat2(cos(ang),-sin(ang),sin(ang),cos(ang))*cell;cell.x+=floor(cell.y)*.37;
        vec2 id=floor(cell*vec2(1.,1.6));vec2 cf=fract(cell*vec2(1.,1.6));float hh=gh(id+2.3);
        vec3 field=mix(vec3(.034,.022,.026),vec3(.060,.052,.036),hh);field=mix(field,vec3(.024,.040,.030),step(.62,gh(id+8.)));
        float dirn=step(.5,gh(id+5.));float st=sin((dirn>.5?cf.x:cf.y)*150.);field*=1.+.16*st*(1.-smoothstep(150.,900.,dist)*.6);
        float hedge=min(min(cf.x,1.-cf.x),min(cf.y,1.-cf.y));field*=mix(.35,1.,smoothstep(.0,.03,hedge));field*=.75+.6*fb(P*.05);
        vec3 col=mix(field,asp,yard);
        float mark=0.;
        ${kind === 'road' ? `float rx=abs(vRd.x-.5)*8.4;mark=smoothstep(.07,.03,abs(rx-3.75));mark=max(mark,smoothstep(.07,.03,rx)*step(fract(vRd.y/9.),.36));mark*=smoothstep(0.,1.,vRd.y);`
          : `float bay=smoothstep(.07,.045,abs(abs(P.y)-2.05))*step(-16.,P.x)*step(P.x,3.6);bay=max(bay,smoothstep(.07,.045,abs(P.x-3.6))*step(abs(P.y),2.05));mark=bay;
            float dz=abs(P.y+262.),aw=max(.09,fwidth(P.y)*.8);if(P.x>300.){float dk=smoothstep(aw*1.6,aw,abs(mod(dz-8.,8.)-4.)>3.9?0.:9.);mark=max(step(7.9,dz)*step(dz,56.5)*step(796.,P.x)*dk,smoothstep(aw*1.6,aw,abs(dz-4.6))*step(620.,P.x))*yard;col*=1.35;}`}
        mark*=.55+.45*smoothstep(.25,.5,grain+.2);col=mix(col,vec3(.62,.6,.58),mark*.85);
        float pud=mix(smoothstep(.40,.56,fb(P*.33+11.)),.45,smoothstep(14.,60.,dist)*.8)*yard;float wet=yard*uWet;
        diffuseColor.rgb=col*mix(1.,.55,pud*uWet);`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,mix(.42,.06,pud),wet);')
        .replace('#include <aomap_fragment>', 'reflectedLight.indirectSpecular*=mix(.08,.5,wet);reflectedLight.directSpecular*=mix(.2,vW.x>300.?.12:1.,wet);')
        .replace('#include <opaque_fragment>', `
        if(wet>.01){
          vec2 rp=vec2(0.);
          if(uRain>.01){rp=(rip(P,2.1,uTime)+rip(P+3.3,3.7,uTime*1.2)*.7)*uRain*fine*(.25+pud);}
          for(int i=0;i<8;i++){float age=uTime-uHits[i].z;if(age<2.6){vec2 d=P-uHits[i].xy;float l=length(d)+1e-3;float w=l-age*.95;rp+=d/l*sin(w*30.)*exp(-abs(w)*7.)*exp(-age*1.7)*1.6;}}
          vec2 mic=(vec2(gn(P*24.),gn(P*24.+40.))-.5)*(1.-pud)*.5*fine;
          vec4 pr=uTM*uInv*vec4(vW.x,0.,vW.z,1.);vec2 ruv=pr.xy/pr.w+(rp*.030+mic*.05);
          float bl=(1.-pud)*.022+.0015;vec3 r=vec3(0.);
          r+=texture2D(uRefl,ruv).rgb*.28;r+=texture2D(uRefl,ruv+vec2(bl*.3,bl)).rgb*.18;r+=texture2D(uRefl,ruv-vec2(bl*.3,bl)).rgb*.18;
          r+=texture2D(uRefl,ruv+vec2(-bl*.4,bl*2.)).rgb*.12;r+=texture2D(uRefl,ruv-vec2(-bl*.4,bl*2.)).rgb*.12;r+=texture2D(uRefl,ruv+vec2(0.,bl*3.2)).rgb*.06;r+=texture2D(uRefl,ruv-vec2(0.,bl*3.2)).rgb*.06;
          float fr=pow(1.-max(dot(normalize(cameraPosition-vW),vec3(0.,1.,0.)),0.),3.);
          outgoingLight+=min(r,vec3(6.))*wet*mix(.10+.30*fr,.30+.60*fr,pud);
          outgoingLight+=vec3(.9,.85,.85)*max(rp.x+rp.y,0.)*.035*wet;
        }
        #include <opaque_fragment>`);
    };
    return m;
  };
  mirror.material = wetMaterial('ground');
  mirror.receiveShadow = true;
  // Les routes lisent la texture du reflet : elles ne doivent pas être dessinées dedans
  const roads = [], reflect = mirror.onBeforeRender;
  mirror.onBeforeRender = function (...a) { if (U.uWet.value < 0.01) return; for (const r of roads) r.visible = false; reflect.apply(this, a); for (const r of roads) r.visible = true; };
  return { mirror, roads, U, roadMat: wetMaterial('road') };
}

/* ---------- Monde ---------- */
export function buildWorld(scene, { portrait, roadMat, roads, kinds }) {
  const add = (o) => (scene.add(o), o);
  const std = (color, roughness = 0.8, metalness = 0, e = {}) => new T.MeshStandardMaterial({ color, roughness, metalness, ...e });
  const wall = std(0x2b2427, 0.75, 0.2), wall2 = std(0x3f3639, 0.8, 0.1), warm = std(0xffe2bd, 0.6, 0, { emissive: 0xffc98a, emissiveIntensity: 2.6 });
  const inside = std(0x75675d, 0.9), concrete = std(0x8d8582, 0.9), rack = std(0x6b1c30, 0.5, 0.4), white = std(0xf2eeec, 0.5);
  const rnd = ((s) => () => (s = (s * 16807) % 2147483647) / 2147483647)(91);

  /* Usine : façade vitrée, côté caméra */
  const f = new Bag(), X0 = -46, X1 = -15.75, W = X1 - X0, cx = (X0 + X1) / 2;
  f.box(concrete, W, FLOOR, 13, cx, FLOOR / 2, -3.3);
  f.box(inside, W, 8.6, 0.2, cx, 4.3, -9.6).box(wall, 0.3, 8.6, 13, X0, 4.3, -3.3);
  f.box(wall, W + 0.6, 0.5, 13.6, cx, 8.75, -3.3).box(wall2, W + 0.8, 0.9, 0.2, cx, 8.9, 3.5);
  f.box(wall2, 0.35, 4.2, 13, X1, 6.6, -3.3).box(wall2, 0.35, 8.6, 8, X1, 4.3, -5.7).box(wall2, 0.35, 8.6, 1.9, X1, 4.3, 2.3);
  f.box(M.dark, 0.5, 3.1, 0.3, X1 + 0.3, 2.65, -1.55).box(M.dark, 0.5, 3.1, 0.3, X1 + 0.3, 2.65, 1.55).box(M.dark, 0.5, 0.4, 3.4, X1 + 0.3, 4.25, 0);
  for (let i = 0; i <= 10; i++) f.box(M.dark, 0.09, 7.5, 0.14, X0 + i * W / 10, 4.75, 3.2);
  for (const y of [3.1, 5.6]) f.box(M.dark, W, 0.07, 0.12, cx, y, 3.2);
  for (let i = 0; i < 5; i++) { f.box(warm, 3.6, 0.07, 0.25, X0 + 3.4 + i * 6, 7.7, -1.2); f.box(warm, 3.6, 0.07, 0.25, X0 + 3.4 + i * 6, 7.7, -6); f.box(M.dark, 0.1, 0.5, 12, X0 + 3.4 + i * 6, 8.2, -3.3); }
  for (const z of [-1.25, 1.25]) f.box(M.steel, W, 0.1, 0.06, cx, FLOOR + 0.02, z);
  for (let x = X0 + 1; x < X1 - 3; x += 2.8) for (const z of [-8.9, -7.5]) f.box(rack, 0.1, 6, 0.1, x, FLOOR + 3, z);
  for (let y = 0; y < 3; y++) for (const z of [-8.9, -7.5]) f.box(rack, W - 4, 0.12, 0.06, cx - 1, FLOOR + 1.9 * (y + 1), z);
  const fg = f.build(); add(fg); const hall = [fg];
  // Palettes dans les rayonnages
  const m4 = new T.Matrix4(), spots = [[], [], []];
  for (let y = 0; y < 3; y++) for (let x = X0 + 1.8; x < X1 - 3; x += 1.4) if (rnd() > 0.14) spots[Math.floor(rnd() * 3)].push([x, FLOOR + y * 1.9 + (y ? 0.08 : 0), -8.2, 0.78]);
  kinds.forEach((parts, k) => parts.forEach(({ mat, geo }) => { const im = new T.InstancedMesh(geo, mat, spots[k].length); spots[k].forEach(([x, y, z, sc], i) => im.setMatrixAt(i, m4.makeScale(1, sc, 1).setPosition(x, y, z))); add(im); hall.push(im); }));
  const fl = []; for (const x of [-22, -34]) { const l = new T.PointLight(0xffcf96, 110, 34, 1.7); l.position.set(x, 6.8, -1.5); fl.push(add(l)); }

  /* Silhouettes industrielles à l'arrière */
  const far = new Bag(), sil = std(0x1c1518, 0.9), sil2 = std(0x261b1f, 0.9);
  for (let i = 0; i < 5; i++) { const x = -8 + i * 6.4; far.cyl(sil2, 2.7, 13, x, 6.5, -34, 'y', 32); far.add(sil2, new T.ConeGeometry(2.8, 1.6, 32).translate(x, 13.8, -34)); }
  far.box(sil2, 30, 0.5, 1.2, 5, 15.2, -34).box(sil, 3, 19, 3, 24, 9.5, -36).box(sil, 60, 9, 16, 62, 4.5, -46).box(sil, 90, 7, 20, -40, 3.5, -52).cyl(sil, 1.3, 30, -30, 15, -50, 'y', 20).cyl(sil, 1.1, 25, -24, 12.5, -50, 'y', 20);
  for (let i = 0; i < 12; i++) far.box(warm, 1.6, 0.5, 0.1, 36 + i * 4.6, 6.6, -37.9);
  const back = add(far.build(false)); hall.push(back);

  /* Lampadaires */
  const lampB = new Bag(), glowPos = [];
  const lamp = (x, z, a, h = 8.5) => {
    const dx = Math.sin(a) * 1.9, dz = Math.cos(a) * 1.9;
    lampB.cyl(M.dark, 0.075, h, x, h / 2, z, 'y', 8);
    lampB.add(M.dark, new T.BoxGeometry(0.08, 0.08, 1.9).rotateY(a).translate(x + dx / 2, h, z + dz / 2));
    lampB.add(warm, new T.BoxGeometry(0.26, 0.06, 0.62).rotateY(a).translate(x + dx, h - 0.06, z + dz));
    glowPos.push([x + dx, h, z + dz]);
  };
  for (const x of [8, 30]) lamp(x, -9, 0);

  /* Route : ruban suivant le trajet, voie de gauche comprise */
  const ribbon = (from, to, off = 1.9, half = 4.2) => {
    const pos = [], uv = [], ix = [], nor = []; const a = new T.Vector3(), b = new T.Vector3(); let i = 0;
    for (let s = from; s <= to; s += 2, i++) {
      pointAt(s - 0.5, a); pointAt(s + 0.5, b); const tx = b.x - a.x, tz = b.z - a.z, l = Math.hypot(tx, tz) || 1, nx = -tz / l, nz = tx / l;
      const mx = (a.x + b.x) / 2 - nx * off, mz = (a.z + b.z) / 2 - nz * off;
      for (const e of [-1, 1]) { pos.push(mx + nx * half * e, 0.035, mz + nz * half * e); uv.push((e + 1) / 2, s - from); nor.push(0, 1, 0); }
      if (i) { const k = i * 2; ix.push(k - 2, k, k - 1, k - 1, k, k + 1); }
    }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(nor, 3)); g.setIndex(ix);
    // Orientation des faces vers le haut
    const p = g.attributes.position, q = g.index; const A = new T.Vector3().fromBufferAttribute(p, q.getX(0)), B = new T.Vector3().fromBufferAttribute(p, q.getX(1)), C = new T.Vector3().fromBufferAttribute(p, q.getX(2));
    if (B.sub(A).cross(C.sub(A)).y < 0) { const arr = q.array; for (let j = 0; j < arr.length; j += 3) [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]]; }
    const m = new T.Mesh(g, roadMat); m.receiveShadow = true; m.frustumCulled = false; roads.push(m); return add(m);
  };
  // Repérage des abscisses d'entrée et de sortie du rond-point
  const t = new T.Vector3(); let sIn = 0, sOut = 0, sEnd = 0;
  for (let s = 0; s < PATH_LEN - 40; s += 0.5) { pointAt(s, t); const d = Math.hypot(t.x - RC.x, t.z - RC.y); if (!sIn && d < 21) sIn = s; if (sIn && !sOut && d > 21 && t.z < RC.y) sOut = s; if (t.x < DEPOT_X - 1 && t.z < RC.y - 40) sEnd = s; }
  const yard = sEnd - 215; // la cour du client commence ici
  ribbon(44, sIn); ribbon(sOut, yard);
  for (let s = 60; s < yard - 70; s += 34) { if (s > sIn - 14 && s < sOut + 14) continue; pointAt(s, t); const a = t.clone(); pointAt(s + 1, t); const tx = t.x - a.x, tz = t.z - a.z; lamp(a.x + tz * 7.6, a.z - tx * 7.6, Math.atan2(-tz, tx)); }

  /* Mot 2 : STRUCTURATION, le O est le rond-point */
  const cap2 = 47, l2 = layout(portrait ? ['STRUC', 'TURA', 'TION'] : ['STRUCTURATION'], cap2, 0.05, 0.75);
  const mat2 = std(0xf3efed, 0.55, 0, { emissive: 0xffeadf, emissiveIntensity: 0.34 }), side2 = std(0x5a1f2d, 0.6, 0, { emissive: 0x5a1f2d, emissiveIntensity: 0.5 });
  const o2 = l2.o, word2 = [];
  for (const q of l2.letters) {
    if (q.ch === 'O') continue;
    const mesh = new T.Mesh(letterGeo(q, 3.2).rotateX(-Math.PI / 2), [mat2, side2]);
    mesh.position.set(RC.x + q.x - o2.x, 0.02, RC.y + cap2 / 2 - (q.y - o2.y)); word2.push(add(mesh));
  }
  const ringMat = std(0xd9d3d0, 0.7, 0, { emissive: 0xffeadf, emissiveIntensity: 0.2, polygonOffset: true, polygonOffsetFactor: -6, polygonOffsetUnits: -6 });
  const ring = new T.Mesh(new T.RingGeometry(12.2, 24, 96).rotateX(-Math.PI / 2), ringMat); ring.position.set(RC.x, 0.06, RC.y); ring.receiveShadow = true; add(ring);
  const isl = new Bag(); isl.cyl(std(0x4a1826, 0.8), 12.2, 0.35, 0, 0.17, 0, 'y', 72).cyl(std(0x24331f, 1), 11.5, 0.5, 0, 0.25, 0, 'y', 64).cyl(white, 3.2, 0.7, 0, 0.35, 0, 'y', 40);
  const ig = isl.build(); word2.push(ring, ig); ig.position.set(RC.x, 0, RC.y); add(ig);
  for (let i = 0; i < 8; i++) { const a = (i + 0.5) / 8 * Math.PI * 2; lamp(RC.x + Math.sin(a) * 26.5, RC.y + Math.cos(a) * 26.5, a + Math.PI, 9); }
  const clear2 = l2.letters.map((q) => [RC.x + q.x - o2.x, RC.y - (q.y - o2.y), q.w / 2 + 7]);

  /* Arbres */
  const trees = [], onRoad = [];
  for (let s = 0; s < PATH_LEN - 40; s += 6) { pointAt(s, t); onRoad.push([t.x, t.z]); }
  const free = (x, z) => !onRoad.some(([a, b]) => Math.hypot(a - x, b - z) < 11) && !clear2.some(([a, b, w]) => Math.abs(a - x) < w && Math.abs(b - z) < cap2 / 2 + 7) && !(x > -80 && x < 50 && z > -70 && z < 95) && !(x > 560 && z > (x > 600 ? -430 : -310) && z < (x > 600 ? -100 : -215)) && Math.hypot(x - RC.x, z - RC.y) > 34;
  for (let i = 0; i < 1500; i++) { const gx = -100 + rnd() * 960, gz = -470 + rnd() * 640, n = 1 + Math.floor(rnd() * 5); for (let k = 0; k < n; k++) { const x = gx + rnd() * 16, z = gz + rnd() * 9; if (free(x, z)) trees.push([x, z, 2.2 + rnd() * 3.2]); } }
  const tg = new T.IcosahedronGeometry(1, 2), tp = tg.attributes.position; for (let i = 0; i < tp.count; i++) { const X = tp.getX(i), Y = tp.getY(i), Z = tp.getZ(i), k = 0.92 + 0.09 * Math.sin(X * 6 + Y * 3) * Math.cos(Z * 7 - Y * 4) + 0.05 * Math.sin(X * 13 + Z * 11); tp.setXYZ(i, tp.getX(i) * k, tp.getY(i) * k, tp.getZ(i) * k); } { const n = tg.attributes.normal, q = new T.Vector3(); for (let i = 0; i < tp.count; i++) { q.fromBufferAttribute(tp, i); q.multiplyScalar(1 / q.length()); n.setXYZ(i, q.x + 0.3 * Math.sin(tp.getY(i) * 11), q.y + 0.3 * Math.sin(tp.getZ(i) * 12), q.z + 0.3 * Math.sin(tp.getX(i) * 13)); } }
  const ti = add(new T.InstancedMesh(tg, std(0x1d2119, 1), trees.length)), col = new T.Color();
  trees.forEach(([x, z, r], i) => { ti.setMatrixAt(i, m4.makeScale(r * 0.8, r * 1.15, r * 0.8).setPosition(x, r * 1.05, z)); ti.setColorAt(i, col.setHSL(0.93 + rnd() * 0.16 > 1 ? 0.06 : 0.27 + rnd() * 0.08, 0.2, 0.42 + rnd() * 0.3)); });

  /* Entrepôt client et mot 3 : EXÉCUTION, le O est le soleil */
  const HX = DEPOT_X, HW = 118, HH = 13, d = new Bag();
  const clad = std(0x4a2430, 0.6, 0.25), trim = std(0x2a1219, 0.7);
  const DO = 3.6, DH = 5.6; // demi-largeur et hauteur du portail
  d.box(clad, 40, HH, HW / 2 - DO, HX + 20, HH / 2, ROAD_Z - (HW / 2 + DO) / 2).box(clad, 40, HH, HW / 2 - DO, HX + 20, HH / 2, ROAD_Z + (HW / 2 + DO) / 2).box(clad, 40, HH - DH, DO * 2, HX + 20, (HH + DH) / 2, ROAD_Z);
  for (let z = -HW / 2 + 1; z < HW / 2; z += 1.6) if (Math.abs(z) > DO + 0.6) d.box(trim, 0.12, HH - 1, 0.14, HX - 0.05, HH / 2, ROAD_Z + z);
  d.box(trim, 41, 0.7, HW + 1.2, HX + 20, HH, ROAD_Z);
  for (const s of [-1, 1]) for (let i = 0; i < 6; i++) {
    const z = ROAD_Z + s * (12 + i * 8);
    d.box(trim, 0.5, 4.6, 4.4, HX - 0.2, 2.9, z).box(white, 0.2, 3.3, 3, HX - 0.42, 2.6, z).box(warm, 0.3, 0.12, 1.6, HX - 0.6, 5.5, z);
  }
  for (const s of [-1, 1]) d.box(warm, 0.35, DH, 0.22, HX - 0.3, DH / 2, ROAD_Z + s * (DO + 0.2)); d.box(warm, 0.35, 0.22, DO * 2 + 0.6, HX - 0.3, DH + 0.1, ROAD_Z);
  d.box(inside, 0.3, DH, DO * 2, HX + 38, DH / 2, ROAD_Z); for (let i = 0; i < 6; i++) d.box(warm, 0.3, 0.1, 5, HX + 4 + i * 6, DH - 0.2, ROAD_Z);
  add(d.build());
  const gate = new T.Mesh(new T.BoxGeometry(0.2, DH, DO * 2), std(0xcfc8c5, 0.5, 0.3)); gate.position.set(HX + 0.3, DH / 2, ROAD_Z); add(gate);
  const dl = add(new T.PointLight(0xffc98a, 500, 60, 1.6)); dl.position.set(HX + 7, 4.4, ROAD_Z);

  const cap3 = portrait ? 17 : 15, l3 = layout(portrait ? ['EXÉ', 'CUTION'] : ['EXÉCUTION'], cap3, 0.06, 0.42), base3 = HH + 1.6;
  const mat3 = std(0x4d1424, 0.45, 0.2, { emissive: 0x5a1f2d, emissiveIntensity: 0.25 }), word3 = [], frame = new Bag();
  for (const q of l3.letters) {
    if (q.ch === 'O') continue;
    const mesh = new T.Mesh(letterGeo(q, 1.6, 0.12).rotateY(-Math.PI / 2), mat3); mesh.position.set(HX + 3, base3 + q.y, ROAD_Z + q.x); mesh.castShadow = true; word3.push(add(mesh));
    if (!q.y) for (const s of [-0.3, 0.3]) frame.box(M.dark, 0.2, 1.8, 0.2, HX + 2, HH + 0.9, ROAD_Z + q.x + q.w * s);
  }
  frame.box(M.dark, 0.25, 0.25, l3.width, HX + 2, base3 - 0.15, ROAD_Z);
  if (portrait) frame.box(M.dark, 0.25, 0.25, l3.letters.filter((q) => q.y).reduce((m, q) => m + q.w * 1.15, 0), HX + 3.6, base3 + cap3 * 1.42 - 0.2, ROAD_Z);
  add(frame.build());
  const o3 = l3.o, sunR = cap3 * 0.52;
  const sun = add(new T.Mesh(new T.CircleGeometry(sunR, 96).rotateY(-Math.PI / 2), new T.MeshBasicMaterial({ color: new T.Color(4.2, 2.5, 1.25), fog: false })));
  const sunTo = new T.Vector3(HX + 4.5, base3 + o3.y + cap3 / 2, ROAD_Z + o3.x); sun.position.copy(sunTo);
  add(lampB.build(false));

  /* Halos */
  const gt = canvasTexture(128, 128, (c) => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(0.2, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); });
  const pg = new T.BufferGeometry(); pg.setAttribute('position', new T.Float32BufferAttribute(glowPos.flat(), 3));
  const halos = add(new T.Points(pg, new T.PointsMaterial({ map: gt, color: 0xffb468, size: 9, transparent: true, opacity: 0.55, depthWrite: false, blending: T.AdditiveBlending, fog: false }))); halos.frustumCulled = false;
  // Flaques de lumière au sol sous les lampadaires
  const pool = add(new T.InstancedMesh(new T.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ map: gt, color: 0xff9d52, transparent: true, opacity: 0.2, depthWrite: false, blending: T.AdditiveBlending }), glowPos.length));
  glowPos.forEach(([x, , z], i) => pool.setMatrixAt(i, m4.makeScale(30, 1, 30).setPosition(x, 0.12, z)));

  return { hall, trees: ti, factoryLights: fl, gate, gateH: DH, word2, l2, mat2, side2, ringMat, l3, word3, sun, sunTo, sunR, halos, pool, glowTex: gt, sEnd, sIn, sOut, base3, cap2, cap3 };
}
