// Web 版とアプリに使うファイルを www/ にまとめる。アプリ用は --app を付ける
const fs = require('fs'), path = require('path');
const root = path.join(__dirname, '..'), out = path.join(root, 'www'), app = process.argv.includes('--app');
fs.rmSync(out, { recursive: true, force: true });
for (const i of ['index.html', 'style.css', 'js', 'lang', 'vendor', 'assets']) fs.cpSync(path.join(root, i), path.join(out, i), { recursive: true });
// Google Play 用のビルド(ADMOB_MODE=production)だけ本番の広告を使う
const mode = process.env.ADMOB_MODE === 'production' ? 'production' : 'test', v = process.env.VERSION_CODE;
const version = v ? `v${process.env.VERSION_NAME || require('../package.json').version} (build ${v})` : 'dev';
fs.writeFileSync(path.join(out, 'js', 'app-config.js'), `// ビルド時に生成\nwindow.AD_MODE = '${mode}'; window.APP_VERSION = '${version}';\n`);
if (app) { // 動作確認用の仕組みとシェア用の画像は、アプリに入れない
  const f = path.join(out, 'js', 'main.js'), l = fs.readFileSync(f, 'utf8').split('\n'), k = l.filter(x => !x.includes('@web-only'));
  if (k.length === l.length) throw new Error('@web-only not found'); fs.writeFileSync(f, k.join('\n')); fs.rmSync(path.join(out, 'assets', 'ogp.jpg'), { force: true });
}
console.log(`www/ (${app ? 'app' : 'web'}, ads: ${mode}, ${version})`);
