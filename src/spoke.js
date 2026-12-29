// Spöket: det snabbaste varvet som en genomskinlig, lysande bil. Först ritas bara djupet, sedan ytan, så att man ser formen och inte allt som finns inuti
import * as T from 'three';
const { max, min, hypot, PI } = Math, wr = a => { a = (a + PI) % (2 * PI); return a < 0 ? a + PI : a - PI; }, mjuk = (a, b, x) => { x = max(0, min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
const VS = `#include <common>
#include <skinning_pars_vertex>
varying vec3 vN,vP,vW; varying vec2 vU; varying float vC;
void main(){
  #include <beginnormal_vertex>
  #include <skinbase_vertex>
  #include <skinnormal_vertex>
  #include <defaultnormal_vertex>
  #include <begin_vertex>
  #include <skinning_vertex>
  #include <project_vertex>
  vN=normalize(transformedNormal); vP=-mvPosition.xyz; vU=uv; vW=(modelMatrix*vec4(transformed,1.)).xyz;
  #ifdef USE_COLOR
    vC=dot(color.rgb,vec3(.3,.59,.11));
  #else
    vC=1.;
  #endif
}`, FS = `uniform float ljus,glas,fade,tid; uniform vec3 sol,fram; uniform vec3 mitt; uniform sampler2D karta;
varying vec3 vN,vP,vW; varying vec2 vU; varying float vC;
void main(){
  vec3 n=normalize(vN),v=normalize(vP); if(dot(n,v)<0.) n=-n; float f=pow(1.-clamp(dot(n,v),0.,1.),2.4); float b=ljus*vC;
  #ifdef KARTA
    b*=dot(texture2D(karta,vU).rgb,vec3(.3,.59,.11));
  #endif
  float s=max(0.,dot(n,normalize((viewMatrix*vec4(sol,0.)).xyz))), h=.5+.5*(viewMatrix*vec4(0.,1.,0.,0.)).xyz.y*n.y; b=sqrt(clamp(b,0.,1.))*(.30+.32*h+.62*s);
  float g=fract(tid*.42)*9.-4.5, svep=exp(-pow((dot(vW-mitt,fram)-g)*2.6,2.));
  vec3 c=mix(vec3(.015,.075,.17),vec3(.40,.80,1.05),b)+vec3(.30,.85,1.25)*(f*1.25+svep*.30);
  gl_FragColor=vec4(c,fade*mix(clamp(.60+.40*f+svep*.15,0.,1.),.16+.6*f,glas));
}`;
export class Spoke {
  constructor(d, sol) {
    this.d = d; this.mat = []; this.gem = { fade: { value: 1 }, tid: { value: 0 }, mitt: { value: new T.Vector3() }, fram: { value: new T.Vector3(0, 0, 1) }, sol: { value: sol.clone().normalize() } }; const cache = new Map(), alla = []; d.root.traverse(o => { if (o.isMesh) alla.push(o); });
    const gor = (m, glas, djup) => { const k = m.uuid + glas + djup; if (cache.has(k)) return cache.get(k); const c = m.color || { r: 1, g: 1, b: 1 }, q = new T.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { ...this.gem, ljus: { value: glas ? .25 : c.r * .3 + c.g * .59 + c.b * .11 }, glas: { value: glas ? 1 : 0 }, karta: { value: m.map || null } }, defines: m.map ? { KARTA: 1 } : {}, vertexColors: !!m.vertexColors, transparent: true, depthWrite: djup, colorWrite: !djup, side: m.side }); this.mat.push(q); cache.set(k, q); return q; };
    for (const o of alla) { o.castShadow = o.receiveShadow = false; if (o === d.sk) { o.visible = false; o.material = new T.MeshBasicMaterial({ visible: false }); continue; } const m = o.material, glas = o.renderOrder === 5 || o.renderOrder === 6 || m.transmission > 0; o.material = gor(m, glas, false); o.renderOrder = glas ? 42 : 41; if (glas) continue; const z = o.isSkinnedMesh ? new T.SkinnedMesh(o.geometry, gor(m, false, true)) : new T.Mesh(o.geometry, gor(m, false, true)); if (o.isSkinnedMesh) z.bind(o.skeleton, o.bindMatrix); z.frustumCulled = o.frustumCulled; z.renderOrder = 40; o.add(z); }
    const c = this.c = document.createElement('canvas'); c.width = 512; c.height = 128; this.tex = new T.CanvasTexture(c); this.tex.colorSpace = T.SRGBColorSpace; this.skylt = new T.Sprite(new T.SpriteMaterial({ map: this.tex, transparent: true, depthWrite: false })); this.skylt.scale.set(1.9, .475, 1); this.skylt.renderOrder = 43; d.root.add(this.skylt);
  }
  satt(g, text, rubrik = 'Ditt rekord') { this.g = g; const c = this.c.getContext('2d'); c.clearRect(0, 0, 512, 128); c.textAlign = 'center'; c.lineJoin = 'round'; c.strokeStyle = 'rgba(4,18,32,.8)'; c.lineWidth = 9; for (const [s, y, f, k] of [[rubrik, 40, '600 38px Barlow', '#a9dcf5'], [text, 100, 'italic 700 62px Barlow', '#ffffff']]) { c.font = f; c.fillStyle = k; c.strokeText(s, 256, y); c.fillText(s, 256, y); } this.tex.needsUpdate = true; }
  // läget i varvet vid tiden ms, mjukt mellan de sparade punkterna. Är spöket snabbare än du fortsätter det in på nästa varv
  lage(k, ms) {
    const p = this.g.p, n = p.length; if (n < 3 || ms <= 0) return false; const a0 = p[0], z0 = p[n - 1]; if (ms > this.g.t + a0[0]) { ms -= this.g.t; if (hypot(a0[1] - z0[1], a0[2] - z0[2]) > 12) return false; } if (ms > this.g.t) return false;
    let i = 1; { let l = 0, h = n; while (l < h) { const m = l + h >> 1; if (p[m][0] > ms) h = m; else l = m + 1; } i = l; } let a, b; if (i === 0) { a = z0; b = a0; } else if (i >= n) { a = z0; b = [this.g.t + a0[0], ...a0.slice(1)]; } else { a = p[i - 1]; b = p[i]; } const at = i === 0 ? a[0] - this.g.t : a[0], h = max(1, b[0] - at), f = max(0, min(1, (ms - at) / h)); if (hypot(b[1] - a[1], b[2] - a[2]) > 14) return false;
    const N = (i, d) => p[max(0, min(n - 1, i + d))], ta = i > 1 && i < n ? N(i, -2) : null, tb = i > 0 && i < n - 1 ? N(i, 1) : null, fart = (q, w, e) => q && w && w[0] !== q[0] ? [(w[1] - q[1]) / (w[0] - q[0]) * h, (w[2] - q[2]) / (w[0] - q[0]) * h] : e, rak = [b[1] - a[1], b[2] - a[2]], va = fart(ta, b, rak), vb = fart(a, tb, rak), f2 = f * f, f3 = f2 * f, H = [2 * f3 - 3 * f2 + 1, f3 - 2 * f2 + f, 3 * f2 - 2 * f3, f3 - f2];
    k.x = H[0] * a[1] + H[1] * va[0] + H[2] * b[1] + H[3] * vb[0]; k.z = H[0] * a[2] + H[1] * va[1] + H[2] * b[2] + H[3] * vb[1]; const dy = wr(b[3] - a[3]); k.yaw = a[3] + dy * f; k.r = dy / h * 1000; k.u = a[4] + (b[4] - a[4]) * f; k.st = a[5] + (b[5] - a[5]) * f; k.gas = b[4] >= a[4] ? 1 : 0; return true;
  }
  uppdatera(k, K, ms, dt, cam, jag, t, inne) {
    const vis = this.g && this.lage(k, ms), r = this.d.root; r.visible = !!vis; if (!vis) return false; const dc = hypot(k.x - cam.position.x, k.z - cam.position.z), dj = hypot(k.x - jag.x, k.z - jag.z); this.d.update(k, K, dt, dc, t); if (this.d.sk) this.d.sk.visible = false; const G = this.gem; G.tid.value = t; G.mitt.value.set(k.x, 0, k.z); G.fram.value.set(Math.sin(k.yaw), 0, Math.cos(k.yaw)); const stor = k.kl.bil ? 1.7 : 1; // nära din egen bil tonas det ned så att det aldrig skymmer
    G.fade.value = (.22 + .78 * mjuk(1.2 * stor, 4.5 * stor, dj)) * mjuk(.8 * stor, 3 * stor, dc); if (inne && dj < 2.2 * stor) r.visible = false; const s = this.skylt, q = min(6, max(1, dc / 7.5)); s.position.y = (k.kl.bil ? 1.75 : 1.55) + .24 * q; s.scale.set(1.9 * q, .475 * q, 1); s.material.opacity = mjuk(3 * stor, 6 * stor, dj); s.visible = s.material.opacity > .02; return r.visible;
  }
  bort() { this.d.bort(); this.mat.forEach(m => m.dispose()); this.tex.dispose(); this.skylt.material.dispose(); }
}
