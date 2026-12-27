// Google AdMob の広告。アプリ(Capacitor)のときだけ動き、Web 版では何もしない
// 本番の ID が空の種類は、本番ビルドでは出さない
const UNITS = {
  test: { interstitial: 'ca-app-pub-3940256099942544/1033173712', rewarded: 'ca-app-pub-3940256099942544/5224354917', banner: 'ca-app-pub-3940256099942544/9214589741' },
  production: { interstitial: 'ca-app-pub-6411535997477460/1936011422', rewarded: 'ca-app-pub-6411535997477460/4961987836', banner: 'ca-app-pub-6411535997477460/2639076825' },
};
const RETRY = 20000, cap = window.Capacitor, native = !!cap?.isNativePlatform?.(), A = native ? cap.Plugins?.AdMob : null;
const testing = window.AD_MODE !== 'production', ids = UNITS[testing ? 'test' : 'production'];
let ready = false, showing = false, privacy = false, sound = () => {}, waiter = null, rewarded = false;
const slots = {
  inter: { id: ids.interstitial, ok: false, pending: null, load: () => A.prepareInterstitial({ adId: ids.interstitial, isTesting: testing }), show: () => A.showInterstitial() },
  reward: { id: ids.rewarded, ok: false, pending: null, load: () => A.prepareRewardVideoAd({ adId: ids.rewarded, isTesting: testing }), show: () => A.showRewardVideoAd() },
};
function prepare(k) {
  const s = slots[k]; if (!ready || !s.id) return Promise.resolve(false); if (s.ok) return Promise.resolve(true);
  return s.pending ||= s.load().then(() => s.ok = true, () => { setTimeout(() => prepare(k), RETRY); return false; }).finally(() => s.pending = null);
}
const within = (p, ms) => Promise.race([p, new Promise(r => setTimeout(() => r(false), ms))]);
function closed(k, result) { if (!showing) return; showing = false; sound(true); const w = waiter; waiter = null; prepare(k); banner(); w?.(result); }
function present(k) { showing = true; slots[k].ok = false; if (k === 'reward') rewarded = false; banner(); sound(false); return new Promise(r => { waiter = r; slots[k].show().catch(() => closed(k, false)); }); }
// バナーの高さぶん、画面の下に余白を取る(CSS の --ad)
let want = false, made = false, on = false, high = 0; const space = () => document.documentElement.style.setProperty('--ad', (on ? high : 0) + 'px');
function banner() {
  if (!A || !ready || !ids.banner) return; const w = want && !showing; if (w === on) return; on = w; space();
  if (w && !made) { made = true; A.showBanner({ adId: ids.banner, adSize: 'ADAPTIVE_BANNER', position: 'BOTTOM_CENTER', margin: 0, isTesting: testing }).catch(() => { made = on = false; space(); }); } else if (w) A.resumeBanner().catch(() => {}); else if (made) A.hideBanner().catch(() => {});
}
async function init() {
  try { await A.initialize({ initializeForTesting: testing }); } catch { return; }
  // 欧州などで必要な同意の確認。確認自体が失敗したときは広告を止めない
  try { let c = await A.requestConsentInfo(); if (c.status === 'REQUIRED' && c.isConsentFormAvailable) c = await A.showConsentForm(); ready = c.canRequestAds !== false; privacy = c.privacyOptionsRequirementStatus === 'REQUIRED'; } catch { ready = true; }
  A.addListener('bannerAdSizeChanged', i => { high = i?.height || 0; space(); }); A.addListener('bannerAdFailedToLoad', () => { high = 0; space(); });
  A.addListener('interstitialAdDismissed', () => closed('inter')); A.addListener('interstitialAdFailedToShow', () => closed('inter'));
  A.addListener('onRewardedVideoAdReward', () => { rewarded = true; }); A.addListener('onRewardedVideoAdDismissed', () => closed('reward', rewarded)); A.addListener('onRewardedVideoAdFailedToShow', () => closed('reward', false));
  prepare('inter'); prepare('reward'); banner();
}
export const Ads = {
  available: !!A, get showing() { return showing; }, get privacy() { return privacy; },
  onSound(f) { sound = f; }, done: A ? init() : Promise.resolve(),
  setBanner(v) { want = v; banner(); },
  /** 全画面広告。読み込めていなければ何もせず進む */
  async inter() { if (A && ready && !showing && slots.inter.ok) await present('inter'); },
  canReward() { return !!A && ready && !!slots.reward.id; },
  /** 最後まで見たときだけ true */
  async reward() { if (!A || showing || !ready || !(await within(prepare('reward'), 8000)) || showing) return false; return !!(await present('reward')); },
  settings() { return A ? A.showPrivacyOptionsForm().catch(() => {}) : Promise.resolve(); },
};
