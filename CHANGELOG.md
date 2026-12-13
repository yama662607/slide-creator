# Changelog

過去のリリース計画は [docs/plans/](docs/plans/) にあります。

## 0.5.1 — 2026-12-14

- Mac版PowerPointの変換作業に、プロジェクトをまたいで同じユーザー専用フォルダを使います。初回のアクセス許可を再利用でき、最終PDFや画像は各プロジェクトに保存されます。
- Macでは最終確認にPowerPointの出力を優先します。確認ダイアログを避けたい場合は引き続きローカルプレビューを使えます。
- 作業コピーは処理ごとに異なる名前で作り、変換エラー時にも片付けます。従来のプロジェクト内変換は `--staging-dir qa/powerpoint-pdf/staging` で選べます。

## 0.5.0 — 2026-12-14

- PPTXの直接作成を基本とし、HTMLモック、事前の試作確認、発表者の理解確認を任意にしました。作図手段や配置を選べるようにし、科学的な根拠の確認と手編集の保護を残しました。
- **検証の変更**　文字サイズ、項目数、仮テキスト、リスト記号、同一配置、テキスト枠の一致は警告です。警告でも終了コード1にする場合は `verify_deck.py --strict` を使ってください。JSONに `warnings` と `strict` が加わりました。
- XML破損、入れ子の図形ID重複、空の資料を検出し、読み込みに失敗した場合も検査結果を記録します。ポスター検査は縮尺、継承した文字サイズ、表を考慮します。
- HTMLモックに全面図、タイトルだけのページ、見出しやページ番号の省略を追加しました。ブラウザで見出しのはみ出しと自由配置した文字の重なりも検査します。
- 通常の表示確認ではPowerPointを起動しません。前回のPDFをハッシュ照合後に再利用し、静的な資料は必要に応じてLibreOfficeで近似表示します。既存のPDFも直接確認できます。
- Mac版PowerPointでPDFに変換するときは、既定でプロジェクトの `qa/powerpoint-pdf/staging` に作業コピーを置きます。LibreOfficeによる近似表示でも出力先の中で変換します。

## 0.4.2 — 2026-12-08

- Codex（`.codex-plugin/`、`.agents/plugins/marketplace.json`）と Antigravity（`.antigravity-plugin/`）のプラグイン定義を追加した。Grok は `.claude-plugin/` をそのまま読む。
- `SKILL.md` に Agent Skills 仕様の `license` と `compatibility` を追加した。
- 英語の README（`README.en.md`）を追加した。

## 0.4.1 — 2026-12-08

- `yama662607/agent-tools` から独立したリポジトリに移した。スキルの中身は v0.4.0 と同じ。
- `skills` CLI、Claude Code のプラグイン、acm で入れられるように、`.claude-plugin/` を追加した。
- インストールガイドの取得元を `yama662607/slide-creator` に変えた。

## 0.4.0

- [docs/plans/slide-creator-v0.4.0.md](docs/plans/slide-creator-v0.4.0.md)

## 0.3.0

- [docs/plans/slide-creator-v0.3.0.md](docs/plans/slide-creator-v0.3.0.md)

## 0.2.0

- [docs/plans/slide-creator-v0.2.0.md](docs/plans/slide-creator-v0.2.0.md)
