# VOICEVOX Engine for Home Assistant

Home Assistant OS（AMD64 / ARM64）で [VOICEVOX Engine](https://github.com/VOICEVOX/voicevox_engine) の公式 CPU イメージをそのまま使える非公式アプリです。

## 1. Engine アプリをインストール

[![Home Assistant にリポジトリを追加](https://my.home-assistant.io/badges/supervisor_store.svg)](https://my.home-assistant.io/redirect/supervisor_store/?repository_url=https%3A%2F%2Fgithub.com%2Fx0x0b%2Fhome-assistant-voicevox)

1. 上のボタンでリポジトリを追加します。手動の場合は「設定 → アプリ → アプリストア → ⋮ → リポジトリ」に `https://github.com/x0x0b/home-assistant-voicevox` を入力します。
2. アプリストアで「VOICEVOX Engine for Home Assistant」をインストールし、「起動」を押します。

## 2. TTS 統合を追加する（読み上げ用）

[![Marketplace / HACS で VOICEVOX を開く](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=x0x0b&repository=home-assistant-voicevox&category=integration)

1. 上のボタンから「VOICEVOX」をダウンロードし、Home Assistant を再起動します。
2. 「設定 → デバイスとサービス → 統合を追加」で「VOICEVOX」を選びます。
3. アプリのホスト名を入力し、話者を選びます。

[手動でのリポジトリ追加・TECHO5 での読み上げ例](voicevox/DOCS.md)

## HAOS 内からの接続

アプリの「情報」でホスト名を確認します。HAOS 内から `http://<ホスト名>:50021/version` にアクセスしてバージョンが返れば、接続できています。

API は認証なしのため、アプリ側のホストポートは空欄のまま使ってください。

[ホスト名の確認・設定・動作確認](voicevox/DOCS.md) ｜ [セキュリティと更新手順](.github/MAINTENANCE.md)

## ライセンス・クレジット

[VOICEVOX 利用規約](https://voicevox.hiroshiba.jp/term/) と[音声モデル・各音声ライブラリの規約](https://github.com/VOICEVOX/voicevox_vvm#readme) に従い、クレジットを表記してください（テスト音声は VOICEVOX:ずんだもん）。

[MIT](LICENSE) は本リポジトリの独自作成部分にのみ適用されます。
