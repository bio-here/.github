# Contributing to Bio-Here · 参与贡献

English and Chinese are both welcome. A short report or a one-line correction helps. If a repository has its own `CONTRIBUTING.md`, follow that guide first.

欢迎用中文或英文反馈，小修正也很有帮助。各仓库自己的贡献指南优先。

## Before posting · 发布前

Issues and pull requests are public. Use made-up examples only. Keep real research materials, personal details, local paths and credentials out of text, attachments and commits.

**Do not post security reports in public issues or PRs.** Follow the [security policy](https://github.com/bio-here/.github/blob/main/SECURITY.md) for private reporting options.

请只用虚构示例，勿公开研究材料、个人信息、本机路径或凭据。安全问题请先查看相关仓库的 Security 页；若无报告说明，也请勿公开披露。

## Feedback · 反馈

Open an issue in the affected repository. For the [documentation site](https://github.com/bio-here/bio-here.github.io/issues), use the website repository. Choose a form or start with a blank issue.

- **Bug:** What did you expect, and what happened instead? Steps, version and operating system help if known.
- **Idea:** What are you trying to do? A concrete use case is enough.
- **Documentation:** Which page and language? Point out the confusing or missing part.

请在对应仓库反馈，可选表单或空白 Issue。报错请说明预期和实际结果，建议请描述使用场景，文档问题请注明页面和语言。

## Pull requests · 提交改动

1. For a large change, consider discussing the idea first. Small fixes can go straight to a PR.
2. Start a branch from `dev` and set the PR base to **`dev`**, not `main`. Keep the change focused.
3. Run the relevant checks. For the Rust tools, run `cargo test --locked` and `cargo doc --locked --no-deps`. For the website, run `bun install --frozen-lockfile` then `bun run docs:build --outDir .site-preview`.
4. Explain why the change helps and what you checked. If you skipped a check, say which one and why.

小修正可直接提 PR，大改动建议先讨论。从 `dev` 新建分支，PR 目标也选 `dev`。请简述改动原因、验证结果及未检查的部分。
