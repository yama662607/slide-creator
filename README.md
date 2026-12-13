# slide-creator

[English](README.en.md)

コーディングエージェント（Claude Code / Codex / Antigravity / Grok）で PowerPoint（.pptx）を作成・編集・検査するためのスキルです。内容に合わせて作り方を選び、直接 .pptx を作れます。構成を一緒に検討するときは、Markdown / HTML のプレビューも使えます。LaTeX から PowerPoint ネイティブの数式への変換、動画の埋め込み、アニメーション、A0 の学術ポスター、人が PowerPoint で手直しした内容を安全に取り込む往復編集に対応しています。

## 依頼例

- 「この実験結果を明日の進捗報告用に5枚にまとめて。デザインはおまかせ」
- 「最初に図を全面に見せ、続く3枚は同じ軸と配置で条件別に比較して」
- 「構成を一緒に検討したいので、まずHTMLのプレビューだけ作って」

## 検証と v0.5 への移行

`uv run skills/slide-creator/scripts/verify_deck.py deck.pptx --receipt qa.json` でファイルを検査します。構造の破損や参照切れはエラーです。文字サイズや同じ配置の反復など、意図で判断が変わる項目は警告として報告します。表示の確認には実際のレンダリングも必要です。

**自動処理で警告も失敗にしたい場合は `--strict` を追加してください。** JSON の `passed` は選択した判定基準の結果です。エラーは `problems`、警告は `warnings` に入ります。[検証の詳細](skills/slide-creator/references/qa-checklist.md)

## Mac版PowerPointで表示を確認する

資料のプロジェクトで実行します。`SKILL_DIR` はスキルのインストール先です。

```bash
uv run "$SKILL_DIR/scripts/powerpoint_pdf_qa.py" deck.pptx
```

複数のプロジェクトで、同じユーザー専用の変換フォルダ `~/Library/Application Support/slide-creator/PowerPoint` を使います。初回にアクセスを求められたら、画面に表示された専用フォルダだけを許可してください。フォルダを削除したり変更したりすると、再確認が必要になる場合があります。

変換用のコピーは処理後に削除し、PDF・確認画像・レポートは各プロジェクトの `qa/powerpoint-pdf` に保存します。プロジェクト内で変換する場合は `--staging-dir qa/powerpoint-pdf/staging` を指定してください。

## PowerPointを起動せずに確認する

```bash
uv run "$SKILL_DIR/scripts/render_slides.py" deck.pptx --out qa/preview
```

PPTXと前回のPowerPoint出力PDFの両方が記録したハッシュと一致すれば、そのPDFを再利用します。一致しないときはLibreOfficeで静止画を近似表示します。PDFを直接指定することもできます。全ページの画像と一覧を生成し、`--slides 1,3` で対象を絞れます。

## インストール

```bash
# skills CLI（Claude Code / Codex / Antigravity などに一度に入る）
npx skills add yama662607/slide-creator -g -a claude-code -a codex -a antigravity
```

```
# Claude Code のプラグインとして
/plugin marketplace add yama662607/slide-creator
/plugin install slide-creator@slide-creator
```

```bash
# Codex のプラグインとして
codex plugin marketplace add https://github.com/yama662607/slide-creator
codex plugin add slide-creator@slide-creator

# Antigravity のプラグインとして
agy plugin install https://github.com/yama662607/slide-creator

# Grok のプラグインとして（--trust はこのプラグインを信頼して入れる指定）
grok plugin install https://github.com/yama662607/slide-creator --trust

# agent-config-manager (acm) を使っている場合
acm skill install https://github.com/yama662607/slide-creator/tree/main/skills/slide-creator
```

エージェントに確認しながら入れたい場合は、[install/README.md](install/README.md) のインストールガイドを全文コピーして、自分のエージェントに渡してください。ガイドには、変更前の確認、バックアップ、検証、ロールバックの手順が含まれています。

付属のPythonスクリプトは `uv` で実行します。JSで作成する場合やLaTeX変換には `bun` を使います。LaTeX変換の初回には `skills/slide-creator/scripts/omml` で `bun install` を実行します。動画処理には `ffmpeg` と `ffprobe`、PowerPointのPDF出力にはMac版PowerPointを使います。

## 構成

```
skills/slide-creator/   スキル本体（SKILL.md、references/、scripts/、assets/）
install/                エージェントに渡すインストールガイド（scripts/generate_install_docs.py で生成）
docs/install/           ガイドが参照する方針と、エージェントごとの配置先
docs/plans/             リリースごとの計画
tests/                  依存のないテストと、fixture を使ったスモークテスト
```

## 開発

```bash
uv run python scripts/generate_install_docs.py          # README や docs/ を変えたら必ず再生成する
uv run python scripts/generate_install_docs.py --check
uv run python scripts/check_install_docs.py
uv run python -m unittest discover -s tests -p "test_*.py"
uv run tests/runtime_smoke.py
uv run tests/verification_smoke.py
uv run tests/browser_smoke.py                    # 任意。Chrome が必要です
claude plugin validate .
```

リリースは `catalog/*.json` の `release`、各プラグインのバージョン、`scripts/check_install_docs.py` の `EXPECTED_RELEASE` を揃えて上げ、ガイドを再生成してからタグ（`vX.Y.Z`）を打ちます。変更履歴は [CHANGELOG.md](CHANGELOG.md) にあります。ライセンスは MIT です。

v0.4.0 までは [yama662607/agent-tools](https://github.com/yama662607/agent-tools) で公開していました。履歴とタグはこのリポジトリに引き継いでいます。
