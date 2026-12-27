# 熊野古道 猿走り

猿になって熊野古道を走る3Dゲームです。滝尻王子から那智の滝まで16の区間を走り、1周するごとに季節が変わります。

遊ぶ: https://techgymjp.github.io/kumano/

## 手元で動かす

ビルドは不要です。

```
python3 -m http.server 8000
```

http://localhost:8000/ を開きます。`?q=low` で軽量版、`?q=high` で高画質版になります。

## 構成

- `js/stages.js` 区間ごとの地形、季節、天気、名所
- `js/track.js` 道と障害物の配置
- `js/world.js` 地形、空、水、天気の描画
- `js/models.js` 猿、熊、木、建物、車
- `js/main.js` 操作、判定、画面
- `js/i18n.js`、`lang/` 20言語の文言（日本語は HTML と `stages.js` が原文。ほかは1言語1ファイルで、行の並びは共通）
- `js/ads.js` アプリの広告（Web 版では動きません）
- `android/`、`scripts/` Android アプリ
- `tools/` 画像、立体、音の素材を作るスクリプト
- `vendor/` three.js（MIT License）

## Android アプリ

[Capacitor](https://capacitorjs.com/) でゲームを丸ごと同梱しています。パッケージ名は `jp.techgym.kumano`、画面は縦向き固定です。

`main` に push すると、GitHub Actions が動作確認用の APK（テスト広告）を作り、次のページに載せます。

https://github.com/techgymjp/kumano/releases/tag/android-latest

APK: https://github.com/techgymjp/kumano/releases/latest/download/kumano.apk

<img src="docs/apk-qr.png" alt="リリース画面の QR コード" width="180">

| 広告 | 出す場面 |
| --- | --- |
| バナー | タイトル、遊び方、一時停止、結果 |
| 全画面 | はじめる、続ける、タイトルへ、結果画面から走り直すとき |
| リワード | 力尽きたときに見ると、少し手前から体力満タンで復活（1回の挑戦で5回まで） |

広告ユニットの ID は `js/ads.js` の `production`、AdMob のアプリ ID は `android/app/src/main/res/values/strings.xml` に入れます。動作確認用の APK では常にテスト広告、Google Play 用のビルドでは本番の広告が出ます。

GitHub Secrets に `ANDROID_KEYSTORE_BASE64`、`ANDROID_KEYSTORE_PASSWORD`、`ANDROID_KEY_ALIAS`、`ANDROID_KEY_PASSWORD` を登録すると、Google Play 用の署名付き AAB も作ります。

## ライセンス

All rights reserved. 著作権はテックジム株式会社に帰属します。無断での複製、改変、再配布、公開を禁止します。テックジムの受講生が学習目的で複製、改変することは許可します（商用利用は不可）。詳しくは `LICENSE` をご覧ください。

## 素材

地面、岩、樹皮、苔の画像は [Poly Haven](https://polyhaven.com/) の写真素材（CC0）を加工したものです。
使った素材: mossy_rock, bark_brown_02, rock_05, forrest_ground_03, aerial_grass_rock

書体は Yuji Syuku と Zen Kaku Gothic New（SIL Open Font License 1.1）を、使う文字だけに絞って同梱しています。
