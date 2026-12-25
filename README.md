# VOICEVOX Engine for Home Assistant

Home Assistant OS（AMD64 / ARM64）で日本語音声を合成する非公式 App です。
[VOICEVOX Engine](https://github.com/VOICEVOX/voicevox_engine) の公式 CPU イメージを直接使います。
CORE と音声モデルは同梱版を使い、ビルド・ミラー・再配布は行いません。

> **導入前に** 対象コミットの `CI result` と Trivy の警告を確認してください。0.26.2 の初回検査では両アーキテクチャで修正版のある High（[CVE-2026-136270](https://ubuntu.com/security/CVE-2026-136270)、[CVE-2026-150246](https://ubuntu.com/security/CVE-2026-150246)）を検出しました。CI が成功しても OS の脆弱性が残る場合があります。

## インストール

[![Home Assistant にリポジトリを追加](https://my.home-assistant.io/badges/supervisor_store.svg)](https://my.home-assistant.io/redirect/supervisor_store/?repository_url=https%3A%2F%2Fgithub.com%2Fx0x0b%2Fhaos-voicevox)

「設定 → アプリ → アプリストア → ⋮ → リポジトリ」から `https://github.com/x0x0b/haos-voicevox` を追加しても構いません。
「VOICEVOX Engine」をインストールして起動します。接続と実機確認は [利用手順](voicevox/DOCS.md) を参照してください。

## 保護範囲

- 既定ではホストにポートを公開せず、辞書・設定変更 API を無効にします。追加権限や共有フォルダーは要求しません。
- CI は GHCR のタグから取得した index と Linux 用の両 manifest の SHA256 を [固定値](.github/digests.json) と照合します。各ネイティブ環境で子 digest を指定して取得し、Trivy で High・Critical を表示します。OS パッケージの検出は警告に留めます。OS 以外で修正版のある High・Critical を検出した場合や、検査失敗・digest 不一致の場合は CI を失敗させ、起動検査に進みません。
- [Supervisor](https://developers.home-assistant.io/docs/apps/configuration/) は `image` に `version` をタグとして付けます。HAOS はインストール・更新時に本リポジトリの digest を照合しません。CI 後のタグ差し替えは防げず、CI 失敗も HAOS の取得を止めません。配布者署名の検証は行っていません。

## 更新

1. 週次 CI の安定版通知と[公式リリース](https://github.com/VOICEVOX/voicevox_engine/releases)・セキュリティ勧告を確認します。同じタグで digest が変わったら更新を止め、公式の再発行理由を確認してください。
2. 新タグで `docker buildx imagetools inspect ghcr.io/voicevox/voicevox_engine:<新バージョン>` を実行し、先頭の Digest と linux/amd64・linux/arm64 の各 Digest を確認します。
3. `voicevox/config.yaml` の version、`.github/digests.json`、CHANGELOG を同じ PR で更新します。App の版は公式タグと共通です。CI と実機を確認してマージし、HAOS の通常の更新画面から適用します。
4. Actions は Dependabot の週次 PR で SHA と版コメントを確認します。Trivy と actionlint は公式リリースの版と対象アーカイブの SHA256 を一緒に PR で更新します。自動マージは使いません。

## GitHub の手動設定

リポジトリの Settings で次を設定します。

- **Actions → General** で GitHub 製 Actions のみ許可し、利用可能ならフル SHA 固定を必須化します。Workflow permissions は読み取り専用、PR 作成・承認は無効にします。
- **Code security** で Dependency graph、Dependabot alerts と security updates を有効にします。版更新は [.github/dependabot.yml](.github/dependabot.yml) で設定済みです。
- CI 初回実行後、**Rules → Rulesets → New branch ruleset** で main を対象に Active、バイパスなしにします。削除と Force Push を禁止し、PR 必須（承認 0 件）で直接 Push を制限します。必須チェックに GitHub Actions の `CI result` を指定します。

## ライセンス・クレジット

本リポジトリの独自作成部分のみ [MIT](LICENSE) です。VOICEVOX 本体・モデルには適用されません。
音声合成には [VOICEVOX](https://voicevox.hiroshiba.jp/) を使用します（CI 音声は VOICEVOX:ずんだもん）。
[ソフトウェア利用規約](https://voicevox.hiroshiba.jp/term/) と[音声モデル・各音声ライブラリの利用規約](https://github.com/VOICEVOX/voicevox_vvm#readme) に従い、使用した音声の指定に沿ってクレジットを表記してください。
