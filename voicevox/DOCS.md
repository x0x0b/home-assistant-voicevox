# 使い方

## 起動と接続

1. アプリの「情報」で「起動」を押します。
2. 同じ画面でホスト名を確認します。
3. HAOS 内から `http://<ホスト名>:50021` に接続します。

ホスト名が見つからないときは、アプリの URL にある ID の `_` を `-` に変えます。

例：`xxxxxxxx_voicevox` → `xxxxxxxx-voicevox`

## TECHO5 で読み上げる

TECHO5 を ESPHome 統合に登録し、`media_player` があることを確認します。

### 初回設定

1. [このリポジトリ](https://github.com/x0x0b/home-assistant-voicevox) を ZIP で取得し、展開します。
2. `custom_components/voicevox` フォルダーを Home Assistant の `/config/custom_components/` にコピーします。
3. `/config/custom_components/voicevox/manifest.json` があることを確認します。
4. Home Assistant を再起動します。
5. 「設定 → デバイスとサービス → 統合を追加」で「VOICEVOX」を選びます。
6. アプリのホスト名だけを入力し、話者とスタイルを選びます。

話者の変更は統合の「再構成」から行えます。統合の更新時は手順 1〜4 を繰り返します。

### 読み上げテスト

「開発者ツール → アクション」で YAML モードに切り替えます。
下の 2 つのエンティティ ID を実際の値に置き換えて実行します。

```yaml
action: tts.speak
target:
  entity_id: tts.voicevox
data:
  media_player_entity_id: media_player.techo5
  message: "こんにちは。"
  cache: false
  options:
    preferred_format: wav
```

無音の場合は TECHO5 の音声音量と、Home Assistant の内部 URL を確認してください。
TECHO5 からその URL に接続できる必要があります。

## アプリの設定

**TECHO5 を使う場合も、ホストポートは空欄のままにします。**

| 設定項目 | 入力先 | 設定値 | デフォルト値 | 説明 |
|---|---|---|---|---|
| CPU スレッド数 | 構成 → CPU スレッド数 | 整数 0〜64 | 0 | 0 で自動設定 |
| ホストポート | 構成 → ネットワーク → 50021/tcp | 空欄またはポート番号 | 空欄 | 空欄で非公開 |

変更を保存したら、アプリを再起動します。

## Engine の動作確認

ホスト名を置き換えて、HAOS 内のターミナルで実行します。

```sh
curl -fsS http://xxxxxxxx-voicevox:50021/version
```

バージョンが返れば接続できています。

## 注意点

- API に認証はありません。インターネットには公開しないでください。
- 読み上げる文章がログに残る場合があります。
- 辞書やエンジン設定の変更・引き継ぎには対応していません。
