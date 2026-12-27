// 画像・立体・音をすべて開始前に読み込む
import * as THREE from 'three';
export const TEX = {}, MDL = {}, SND = {};
const tex = ['bark','stone','rock','litter','path','moss','grass','forest','noise','water','leaves'];
const PH = ['bark','stone','rock','litter','path','moss','grass']; // 実写素材。法線マップ付き
const mdl = ['monkey','bear','crow','yamabushi','pilgrim','hiker','torch'];
const snd = ['bgm_dawn','bgm_run','bgm_deep','bgm_storm','amb_bird','amb_cicada','amb_fall','amb_night','amb_rain','amb_river','amb_wave','amb_wind','bell','car','caw','gong','grab','hit','horagai','horn','item','jump','land','mikan','roar','slip','splash','thunder'];
export const AC = new (window.AudioContext || window.webkitAudioContext)();
function parse(b) {
  const [n, m] = new Uint32Array(b, 0, 2), g = new THREE.BufferGeometry(); let o = 8;
  const at = (k, A, s, norm) => { g.setAttribute(k, new THREE.BufferAttribute(new A(b, o, n * s), s, norm)); o += n * s * A.BYTES_PER_ELEMENT; };
  at('position', Float32Array, 3); const nr = new Int8Array(b, o, n * 4); o += n * 4; const N = new Int8Array(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) N[i * 3 + k] = nr[i * 4 + k]; g.setAttribute('normal', new THREE.BufferAttribute(N, 3, true));
  const c = new Uint8Array(b, o, n * 4); o += n * 4; const C = new Float32Array(n * 3), F = new Float32Array(n), q = new THREE.Color();
  for (let i = 0; i < n; i++) { q.setRGB(c[i * 4] / 255, c[i * 4 + 1] / 255, c[i * 4 + 2] / 255, THREE.SRGBColorSpace); C[i * 3] = q.r; C[i * 3 + 1] = q.g; C[i * 3 + 2] = q.b; F[i] = c[i * 4 + 3] / 255; }
  g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aFur', new THREE.BufferAttribute(F, 1));
  at('skinIndex', Uint8Array, 4); at('skinWeight', Uint8Array, 4, true); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b, o, m), 1)); return g;
}
const get = async u => { for (let i = 0; ; i++) try { const r = await fetch(u); if (!r.ok) throw Error(u + ' ' + r.status); return await r.arrayBuffer(); } catch (e) { if (i > 1) throw e; await new Promise(r => setTimeout(r, 600)); } };
export async function loadAll(renderer, low, progress) {
  let done = 0; const files = [...tex.map(n => [n, low && (PH.includes(n) || n === 'leaves') ? n + '_l' : n]), ...(low ? [] : PH.map(n => [n + '_n', n + '_n']))], all = files.length + mdl.length + snd.length, tick = () => progress(++done / all), L = new THREE.TextureLoader();
  await Promise.all([
    ...files.map(async ([n, f]) => { const t = await L.loadAsync(`assets/tex/${f}.webp`); if (n !== 'leaves') t.wrapS = t.wrapT = THREE.RepeatWrapping; if (!['noise', 'water', 'forest'].includes(n) && !n.endsWith('_n')) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = low ? 2 : 8; TEX[n] = t; renderer.initTexture(t); tick(); }),
    ...mdl.map(async n => { MDL[n] = parse(await get(`assets/mdl/${n}${low ? '_l' : ''}.bin`)); tick(); }),
    ...snd.map(async n => { const b = await get(`assets/snd/${n}.mp3`); SND[n] = await new Promise((ok, ng) => { const p = AC.decodeAudioData(b, ok, ng); p?.catch?.(ng); }); tick(); }),
  ]);
}
// ---- 再生 ----
const master = AC.createGain(), comp = AC.createDynamicsCompressor(); master.connect(comp); comp.connect(AC.destination);
let muted = false; try { muted = localStorage.kumanoMute === '1'; } catch {}
master.gain.value = muted ? 0 : .85;
export const audio = {
  get muted() { return muted; }, loops: {},
  mute(m) { muted = m; master.gain.setTargetAtTime(m ? 0 : .85, AC.currentTime, .05); try { localStorage.kumanoMute = m ? '1' : '0'; } catch {} },
  unlock() { AC.resume?.(); },
  play(n, vol = 1, rate = 1, pan = 0) { if (AC.state !== 'running' || !SND[n]) return; const s = AC.createBufferSource(), g = AC.createGain(); s.buffer = SND[n]; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g); if (AC.createStereoPanner) { const p = AC.createStereoPanner(); p.pan.value = Math.max(-1, Math.min(1, pan)); g.connect(p); p.connect(master); } else g.connect(master); s.start(); },
  loop(n, vol) { let l = this.loops[n]; if (!l) { if (!vol) return; const s = AC.createBufferSource(), g = AC.createGain(); s.buffer = SND[n]; s.loop = true; s.loopStart = .12; s.loopEnd = SND[n].duration - .12; g.gain.value = 0; s.connect(g); g.connect(master); s.start(0, .12); l = this.loops[n] = { s, g, v: 0 }; } if (l.v !== vol) { l.v = vol; l.g.gain.setTargetAtTime(vol, AC.currentTime, .9); if (!vol) { setTimeout(() => { if (l.v === 0 && this.loops[n] === l) { l.s.stop(); delete this.loops[n]; } }, 5000); } } },
  scene(music, amb) { const want = { ...Object.fromEntries(Object.entries(amb).map(([k, v]) => [k, v * .4])), ...(music ? { [music]: .5 } : {}) }; for (const n of new Set([...Object.keys(this.loops), ...Object.keys(want)])) this.loop(n, want[n] || 0); },
};
