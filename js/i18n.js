// 表示言語。日本語は HTML と stages.js の原文を使い、ほかは lang/*.txt(1行1文言、並びは共通)を読む
export const LANGS = { ja: '日本語', en: 'English', es: 'Español', pt: 'Português', de: 'Deutsch', fr: 'Français', it: 'Italiano', ko: '한국어', zh: '繁體中文', id: 'Bahasa Indonesia', ru: 'Русский', vi: 'Tiếng Việt', tr: 'Türkçe', th: 'ไทย', ar: 'العربية', hi: 'हिन्दी', bn: 'বাংলা', ur: 'اردو', sw: 'Kiswahili', ta: 'தமிழ்' };
const UNIT = { ru: 'м', th: 'ม.', ar: 'م', hi: 'मी', bn: 'মি', ur: 'میٹر', ta: 'மீ' }, BCP = { zh: 'zh-Hant' };
// 原文 → 行番号。「|」は同じ訳にまとめる言い回し
const IDX = {}; const put = (from, list) => list.forEach((s, i) => s.split('|').forEach(k => IDX[k] = from + i));
put(3, ['はじめる', '読み込み中', '遊び方', '戻る']);
put(8, ['左右にスワイプ', 'タップ・上にスワイプ', '押し続ける', 'スペース', 'よける', '跳ぶ。枝から放す', '止まる|押している間、止まる', '一時停止', '音を消す', '音を出す']);
put(33, ['車に注意', '熊', '大飛び', '滑った', '体力回復', 'めはりずし', '熊鈴', '八咫烏', '熊が逃げた', '力尽きた', '車にはねられた', '熊にやられた', '満願成就']);
put(57, ['読み込めませんでした', '再読み込み']);
put(60, ['春', '夏', '秋', '冬', '朝焼け|夜明け', '朝|早朝', '昼|昼下がり', '夕方|夕暮れ|日暮れ前', '夜', '晴れ|快晴', '雲海', '木漏れ日', '霞', '夕焼け', '雷雨', '雪', '川霧', '薄曇り', '雨', '満月', '朝もや']);
put(81, ['中辺路|中辺路 終着', '小辺路', '大峯奥駈道', '川の参詣道', '伊勢路|伊勢路 通り峠|伊勢路 浜街道', '新宮']);
let lines = null, lang = 'ja';
const save = l => { try { localStorage.kumanoLang = l; } catch {} };
export const cur = () => lang;
export const num = n => n.toLocaleString(lang === 'ja' ? 'ja' : (BCP[lang] || lang) + '-u-nu-latn');
export const unit = () => UNIT[lang] || 'm';
/** 行番号の文言。日本語のときは ja をそのまま返す */
export const T = (i, ja, o = {}) => { let s = lines ? lines[i - 1] : ja; for (const k in o) s = s.replaceAll(`{${k}}`, o[k]); return s; };
/** 日本語の原文から訳を引く */
export const tr = ja => lines && IDX[ja] ? lines[IDX[ja] - 1] : ja;
put(119, ['滝尻王子宮', '鳥居|本宮の鳥居', '道端の地蔵|川端の地蔵|夜泣き地蔵', '高原の民家|果無の民家', '牛馬童子像', '苔むす小滝', '苔の石灯籠|石灯籠', '世界遺産の石碑', '三十三観音', '靡(なびき)の碑', '釈迦ヶ岳の釈迦如来像', '滝行場と山伏', '護摩焚き', '山伏の一行', '熊野本宮大社 社殿', '大斎原の大鳥居', '三反帆の川舟', '千枚田のかかし', '田守の小屋', '峠を越える旅人|頂に立つ旅人', '獅子岩', '花の窟', '御燈祭の上り子', '神倉神社とゴトビキ岩', '夫婦杉', '平安衣装の参詣者', '熊野那智大社', '青岸渡寺 三重塔']);
/** 区間の名前と説明を登録する */
export const register = stages => { put(87, stages.map(s => s.name)); put(103, stages.map(s => s.note)); };
export function pick() {
  const q = new URLSearchParams(location.search).get('lang'); if (LANGS[q]) return q; try { if (LANGS[localStorage.kumanoLang]) return localStorage.kumanoLang; } catch {}
  for (const l of navigator.languages || [navigator.language || 'en']) { const c = l.toLowerCase().split('-')[0], k = c === 'in' ? 'id' : c; if (LANGS[k]) return k; } return 'en';
}
export async function setLang(l, keep) {
  if (l !== 'ja') { const r = await fetch(`lang/${l}.txt`); if (!r.ok) throw Error('lang ' + l); lines = (await r.text()).trimEnd().split('\n'); } else lines = null;
  lang = l; if (keep) save(l); const h = document.documentElement; h.lang = BCP[l] || l; h.dir = l === 'ar' || l === 'ur' ? 'rtl' : 'ltr';
  h.classList.toggle('tate', l === 'ja');
  for (const e of document.querySelectorAll('[data-i]')) { e.dataset.ja ??= e.textContent; e.textContent = T(+e.dataset.i, e.dataset.ja); }
  for (const e of document.querySelectorAll('[data-u]')) e.textContent = unit();
  document.title = lines ? `${lines[0]} ${lines[1]}` : '熊野古道 猿走り';
}
