# slide-creator

[English](README.en.md)

コーディングエージェント（Claude Code / Codex / Antigravity / Grok）で PowerPoint（.pptx）を作成・編集・検査するためのスキルです。新しい資料や大きな組み直しでは、Markdown / HTML のストーリーボードで構成と内容を確かめてから .pptx を作ります。LaTeX から PowerPoint ネイティブの数式への変換、動画の埋め込み、アニメーション、A0 の学術ポスター、人が PowerPoint で手直しした内容を安全に取り込む往復編集に対応しています。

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
python3 scripts/generate_install_docs.py          # README や docs/ を変えたら必ず再生成する
python3 scripts/generate_install_docs.py --check
python3 scripts/check_install_docs.py
python3 -m unittest discover -s tests -p "test_*.py"
uv run tests/runtime_smoke.py
claude plugin validate .
```

リリースは `catalog/*.json` の `release` と `scripts/check_install_docs.py` の `EXPECTED_RELEASE` を揃えて上げ、ガイドを再生成してからタグ（`vX.Y.Z`）を打ちます。変更履歴は [CHANGELOG.md](CHANGELOG.md) にあります。ライセンスは MIT です。

v0.4.0 までは [yama662607/agent-tools](https://github.com/yama662607/agent-tools) で公開していました。履歴とタグはこのリポジトリに引き継いでいます。
