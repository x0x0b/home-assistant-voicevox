# メンテナンス手順

## イメージの検証

対象コミットの `CI result` と Trivy の警告を確認してください。0.26.2 の初回検査では両アーキテクチャで修正版のある High（[CVE-2026-136270](https://ubuntu.com/security/CVE-2026-136270)、[CVE-2026-150246](https://ubuntu.com/security/CVE-2026-150246)）を検出しました。CI が成功しても OS の脆弱性が残る場合があります。

- 既定ではホストにポートを公開せず、辞書・設定変更 API を無効にします。追加権限や共有フォルダーは要求しません。
- CI は GHCR のタグから取得した index と Linux 用の両 manifest の SHA256 を [固定値](digests.json) と照合します。各ネイティブ環境で子 digest を指定して取得し、Trivy で High・Critical を表示します。OS パッケージの検出は警告に留めます。OS 以外で修正版のある High・Critical を検出した場合や、検査失敗・digest 不一致の場合は CI を失敗させ、起動検査に進みません。
- [Supervisor](https://developers.home-assistant.io/docs/apps/configuration/) は `image` に `version` をタグとして付けます。HAOS はインストール・更新時に本リポジトリの digest を照合しません。CI 後のタグ差し替えは防げず、CI 失敗も HAOS の取得を止めません。配布者署名の検証は行っていません。

## 更新

1. 週次 CI の安定版通知と[公式リリース](https://github.com/VOICEVOX/voicevox_engine/releases)・セキュリティ勧告を確認します。同じタグで digest が変わったら更新を止め、公式の再発行理由を確認してください。
2. 新タグで `docker buildx imagetools inspect ghcr.io/voicevox/voicevox_engine:<新バージョン>` を実行し、先頭の Digest と linux/amd64・linux/arm64 の各 Digest を確認します。
3. `voicevox/config.yaml` の version、`.github/digests.json`、CHANGELOG を同じ PR で更新します。App の版は公式タグと共通です。CI と実機を確認してマージし、HAOS の通常の更新画面から適用します。
4. Actions は Dependabot の週次 PR で SHA と版コメントを確認します。Trivy と actionlint は公式リリースの版と対象アーカイブの SHA256 を一緒に PR で更新します。自動マージは使いません。

## GitHub の手動設定

リポジトリの Settings で次を設定します。

- **Actions → General** で GitHub 製 Actions のみ許可し、利用可能ならフル SHA 固定を必須化します。Workflow permissions は読み取り専用、PR 作成・承認は無効にします。
- **Code security** で Dependency graph、Dependabot alerts と security updates を有効にします。版更新は [.github/dependabot.yml](dependabot.yml) で設定済みです。
- CI 初回実行後、**Rules → Rulesets → New branch ruleset** で main を対象に Active、バイパスなしにします。削除と Force Push を禁止し、PR 必須（承認 0 件）で直接 Push を制限します。必須チェックに GitHub Actions の `CI result` を指定します。

## HAOS 実機での確認

- [接続手順](../voicevox/DOCS.md) に従い、`/version` と `/speakers` でバージョンと話者一覧を確認します。
- HAOS 再起動後も接続できることを確認します。
- CPU スレッド数を 1 にして保存し、アプリを再起動します。自動設定のログが消えることを確認します。
- 管理用ホストシェルが使える場合は `docker exec <コンテナ名> printenv VV_CPU_NUM_THREADS` が `1` を返すことを確認します。
- `-1`、`65`、非数値が拒否されることを確認し、既定の 0 に戻します。
- ホストポートが空欄なら、LAN から HAOS の 50021 に接続できないことを確認します。

## TTS 統合

- Marketplace / HACS のカスタムリポジトリとして配布します。GitHub Releases を作らない場合は `main` の内容が配布されます。
- GitHub の About で説明と Topics（例：`home-assistant`、`voicevox`、`tts`）を設定します。
- `hacs.json` の最低バージョンは設定画面で使う `probatio` が Core に含まれる 2026.9 です。
- `custom_components/voicevox/manifest.json` の版は Engine と独立しています。統合の更新時に上げます。
- Home Assistant Core 2026.12.3 と標準の TTS 依存パッケージが入った開発環境で `python -m unittest discover -s tests` を実行します。
- [読み上げテスト](../voicevox/DOCS.md) で TECHO5 から音が出ることを確認します。再構成で話者を変えて再度確認します。
