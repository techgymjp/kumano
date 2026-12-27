// 1周ぶんのコース:中心線・高さ・障害物の配置
import { STAGES, LEN } from './stages.js';
export const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const clamp = (x, a, b) => x < a ? a : x > b ? b : x, lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const h2 = (x, y) => { let n = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; n = Math.imul(n ^ n >>> 13, 1274126177); return ((n ^ n >>> 16) >>> 0) / 4294967296; };
export const vnoise = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); return lerp(lerp(h2(i, j), h2(i + 1, j), f), lerp(h2(i, j + 1), h2(i + 1, j + 1), f), g) * 2 - 1; };
export const LANE = 1.55, PW = 2.9;
export const speedAt = (s, lap) => Math.min(24, 13.5 + 6 * s / (LEN * STAGES.length) + lap * 1.6);

export class Track {
  constructor(lap, start = 0) {
    this.lap = lap; this.len = LEN * STAGES.length; this.n = this.len + 260; this.start = start;
    this.feats = []; this.items = []; this.layout();
    const n = this.n + 1; this.X = new Float32Array(n); this.Y = new Float32Array(n); this.Z = new Float32Array(n); this.H = new Float32Array(n);
    let x = 0, y = 0, z = 0;
    for (let i = 0; i < n; i++) {
      const h = this.P(i, 'curv') * (Math.sin(i / 70 + lap) + .5 * Math.sin(i / 37 + 1.3 + lap * 2)); let r = this.P(i, 'rise');
      r *= 1 + .9 * Math.sin(i / 19); for (const f of this.feats) if (f.flat && i > f.s - 7 && i < f.s + f.len + 7) r = 0;
      this.X[i] = x; this.Y[i] = y; this.Z[i] = z; this.H[i] = h; x += Math.sin(h); z -= Math.cos(h); y += r;
    }
    for (let k = 0; k < 3; k++) for (let i = 1; i < n - 1; i++) if (!this.flatAt(i)) this.Y[i] = (this.Y[i - 1] + this.Y[i] * 2 + this.Y[i + 1]) / 4;
  }
  flatAt(s) { return this.feats.some(f => f.flat && s > f.s - 6 && s < f.s + f.len + 6); }
  stageAt(s) { return clamp(Math.floor(s / LEN), 0, STAGES.length - 1); }
  // 区間の境目をなめらかに混ぜる: [a,b,t]
  mixAt(s, w = 28) { const i = this.stageAt(s), o = s - i * LEN; if (o > LEN - w && i < STAGES.length - 1) return [i, i + 1, .5 * ss(LEN - w, LEN, o)]; if (o < w && i > 0) return [i - 1, i, .5 + .5 * ss(0, w, o)]; return [i, i, 0]; }
  P(s, k) { const [a, b, t] = this.mixAt(s); return lerp(STAGES[a][k], STAGES[b][k], t); }
  A(s, k) { const [a, b, t] = this.mixAt(s), A = STAGES[a][k], B = STAGES[b][k]; return a === b ? A : A.map((v, i) => lerp(v, B[i], t)); }
  season(i) { return (STAGES[i].season + this.lap) % 4; }
  at(s, o = {}) { s = clamp(s, 0, this.n - 1.001); const i = Math.floor(s), t = s - i; o.x = lerp(this.X[i], this.X[i + 1], t); o.y = lerp(this.Y[i], this.Y[i + 1], t); o.z = lerp(this.Z[i], this.Z[i + 1], t); o.h = lerp(this.H[i], this.H[i + 1], t); return o; }
  pos(s, u, y = 0, v) { const f = this.at(s, this._f || (this._f = {})), e = s > this.n - 2 ? s - this.n + 2 : s < 0 ? s : 0; v.set(f.x + Math.cos(f.h) * u + Math.sin(f.h) * e, f.y + y, f.z + Math.sin(f.h) * u - Math.cos(f.h) * e); return v; }
  gapAt(s, m = 0) { for (const f of this.feats) if (f.gap && s > f.s + m && s < f.s + f.len - m) return f; return null; }
  featAt(s, t, m = 0) { for (const f of this.feats) if (f.t === t && s > f.s - m && s < f.s + f.len + m) return f; return null; }
  // 中心線からの相対的な高さ(同じsの連続呼び出しは係数を使い回す)
  row(s) { let c = this._c; if (c && c.s === s) return c; return this._c = { s, L: this.A(s, 'L'), R: this.A(s, 'R'), t: this.P(s, 'terr'), road: this.nearRoad(s), gap: this.gapAt(s) }; }
  prof(s, u) {
    const a = Math.abs(u), c = this.row(s); let h = 0;
    if (a > PW) { const p = u < 0 ? c.L : c.R, d = a - PW, n = vnoise(s / 7, u / 6) + .5 * vnoise(s / 3 + 9, u / 2.6); h = p[0] * (1 - Math.exp(-d / p[1])) + p[2] * Math.min(d, p[2] > 0 ? 42 : 200) - (p[2] > .02 ? Math.max(0, d - 46) * .45 : 0) + p[3] * ss(0, 5, d) * n * (1 + d * .02) * (1 - .9 * ss(16, 42, d));
      if (c.t > .01) { const q = (h + 1.1 * vnoise(s / 16, u / 14)) / 1.15, f = Math.floor(q), g = f + ss(.72, 1, q - f); h = lerp(h, g * 1.15 * ss(0, 1.2, d), c.t); } }
    else h = .05 * vnoise(s / 1.7, u / 1.3) - .05 * ss(2.2, PW, a);
    if (c.road) { const n = h; h *= c.road.k; if (n < -3) h = lerp(h, n, ss(7.5, 13, a)); }
    if (c.gap) h = Math.min(h, 0) - 3.4 - .5 * vnoise(s, u / 3) + ss(12, 40, a) * 2;
    return h;
  }
  nearRoad(s) { for (const f of this.feats) if (f.t === 'road' && s > f.s - 9 && s < f.s + f.len + 9) { const d = Math.max(f.s - s, s - f.s - f.len, 0); return { k: ss(1, 9, d), f }; } return null; }
  layout() {
    const R = rng(1000 + this.lap * 77), lap = this.lap, F = this.feats, I = this.items;
    const add = (t, s, len, o = {}) => { const f = { t, s, len, ...o }; F.push(f); return f; };
    const mk = (s, l, h = .7) => I.push({ t: 'mikan', s, u: l * LANE, h });
    const row = (s, l, n = 5, arc = 0) => { for (let i = 0; i < n; i++) mk(s + i * 1.7 * gp, l, .7 + arc * Math.sin(i / (n - 1) * Math.PI)); };
    let gp = 1; const lane = () => Math.floor(R() * 3) - 1;
    STAGES.forEach((st, si) => {
      const v0 = speedAt(si * LEN, lap), bag = []; let k = 0, last = '';
      const refill = () => { for (const [t, n] of Object.entries(st.haz)) for (let i = 0; i < n; i++) bag.push(t); for (let i = bag.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; } };
      let s = si * LEN + (si === 0 ? 48 : 30); const end = (si + 1) * LEN - (si === STAGES.length - 1 ? 45 : 26);
      while (s < end) {
        if (!bag.length) refill(); let j = bag.findIndex(t => t !== last); if (j < 0) j = 0; const t = bag.splice(j, 1)[0]; last = t; const v = v0; k++; gp = v / 11;
        const rest = v * lerp(1.75, 1.05, clamp(si / 13 + lap * .35, 0, 1));
        if (t === 'rock') { const l = lane(), l2 = R() < .3 + si * .04 ? (l === 1 ? -1 : l + 1) : null; add('rock', s, .1, { u: l * LANE, r: R() }); if (l2 !== null) add('rock', s + (R() - .5), .1, { u: l2 * LANE, r: R() }); const free = [-1, 0, 1].filter(q => q !== l && q !== l2); row(s - 4 * gp, free[Math.floor(R() * free.length)]); s += rest; }
        else if (t === 'log') { add('log', s, .1, { r: R() }); row(s - 3.4 * gp, lane(), 5, 1.3); s += rest; }
        else if (t === 'gap') { const L = v * lerp(.32, .42, R()); if (s + L + 14 > end) break; add('gap', s, L, { gap: 1, flat: 1 }); row(s - 1, lane(), 5, 1.5); s += L + rest; }
        else if (t === 'gapB') { const n = si > 3 && R() < .5 + lap * .3 ? 2 : 1, a = v * .4, d = v * .75, L = a + d * (n - 1) + v * .68; if (s + L + 20 > end) break; const f = add('gapB', s, L, { gap: 1, flat: 1 }); for (let i = 0; i < n; i++) add('branch', s + a + d * i, .1, { over: f }); const l = lane(); for (let i = 0; i < 6; i++) mk(s + a + d * (n - 1) + 2 + i * 1.7 * gp, l, 2.6 + 1.2 * Math.sin(i / 5 * Math.PI)); s += L + rest * 1.15; }
        else if (t === 'branch') { add('branch', s, .1); const l = lane(); for (let i = 0; i < 9; i++) mk(s + 2 + i * 1.6 * gp, l, 2.7 + 1.5 * Math.sin(i / 8 * Math.PI) - i * .1); if (R() < .6) add('rock', s + v * .8, .1, { u: lane() * LANE, r: R() }); s += v * 1.2 + rest * .7; }
        else if (t === 'wet') { const L = 10 + R() * 8; if (s + L + 10 > end) break; add('wet', s, L); row(s + 1, lane(), 5); s += L; if (R() < .55) { add('rock', s + v * .55, .1, { u: lane() * LANE, r: R() }); s += v * .55; } s += rest; }
        else if (t === 'road') { if (s + 30 > end) break; s += 7; add('road', s, 7.4, { flat: 1, cars: [], seed: R() }); s += 7.4 + 6 + rest * .8; }
        else if (t === 'bear') { s += v * .5; const l = lane(), kind = R() < .35 ? 'stand' : R() < .6 ? 'walk' : 'charge'; add('bear', s, .1, { u: l * LANE, kind, z: s }); if (si > 5 && R() < .4) add('bear', s + 1.2, .1, { u: (l === 1 ? 0 : l + 1) * LANE, kind: 'walk', z: s + 1.2, cub: 1 }); const free = [-1, 1].filter(q => q !== l); row(s - 6, free[0]); s += rest * 1.3; }
        else if (t === 'crow') { I.push({ t: 'crow', s, u: lane() * LANE, h: 1.1 }); s += rest * .5; }
        if (k % 4 === 0) { const L = lane(); I.push({ t: k % 8 === 0 ? 'mehari' : 'suzu', s: s - rest * .3, u: L * LANE, h: .8 }); }
      }
    });
    F.sort((a, b) => a.s - b.s); I.sort((a, b) => a.s - b.s);
    // 崖や道路の上のみかん以外の物を退避
    this.items = I.filter(i => i.t === 'mikan' ? !this.featAt(i.s, 'rock', .01) : !this.gapAt(i.s, -1));
  }
}
