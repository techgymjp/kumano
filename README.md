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
- `tools/` 画像、立体、音の素材を作るスクリプト
- `vendor/` three.js（MIT License）

## 素材

地面、岩、樹皮、苔の画像は [Poly Haven](https://polyhaven.com/) の写真素材（CC0）を加工したものです。
使った素材: mossy_rock, bark_brown_02, rock_05, forrest_ground_03, aerial_grass_rock
