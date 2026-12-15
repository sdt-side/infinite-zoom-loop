# infinite-zoom-loop（ズームループ）

写真を順に繋いで無限にズームし続けるループ動画を作るスキルとスクリプト。
最後の写真の中に最初の写真が隠れていて、終わりが始まりに戻る。

- 方式の詳細: [SKILL.md](SKILL.md)
- 落ち着いた版（ズームアウト、15px・4秒/枚）: `scripts/make_zoomloop_calm.py`
- 逆向きズームアップ（10枚30秒、3秒/枚）: `scripts/make_zoomloop_in_calm.py`
- 基本版: `scripts/make_zoomloop_generic.py`
- タイムラプス風（コマ落ち、実質6fps・1.5秒/枚）: `scripts/make_zoomloop_timelapse.py`

使い方: `python3 scripts/make_zoomloop_calm.py photo1.jpg photo2.jpg ... out.mp4`
（720x1280 / 30fps、音なし。Python 3、Pillow、NumPy、ffmpeg が必要）

ライセンス: MIT
