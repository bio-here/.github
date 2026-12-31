# Bio-Here organization profile

GitHub displays [profile/README.md](profile/README.md) on the public [Bio-Here organization page](https://github.com/bio-here). This repository is separate from the [project index](https://github.com/bio-here/bio-here) and the [documentation site](https://github.com/bio-here/bio-here.github.io).

Keep the four SVG files in `profile/assets/` in sync with the [Field Index masters](https://github.com/bio-here/bio-here/tree/main/brand). The profile uses absolute asset URLs pointing to this repository's `main` branch. Publish the assets with the profile. Check the public page in both light and dark modes after merging.

The organization avatar is a separate GitHub setting. Updating this repository does not change it.

## Contributions and maintenance

The [contribution guide](CONTRIBUTING.md), [issue forms](.github/ISSUE_TEMPLATE/) and [pull request template](.github/pull_request_template.md) provide defaults for repositories without their own files. Local guides take precedence. Use `dev` for ordinary changes. Review a tested commit before promoting it to `main`. Never put unpublished research or private reports in a public issue.

Each repository with dependencies keeps its own `.github/dependabot.yml`. Weekly version checks target `dev` on Monday at 09:00 in Shanghai. Each ecosystem allows one open version PR per repository. Review grouped patches together. Review breaking changes separately. The configurations do not merge PRs or publish releases.

Security updates, where supported and enabled, target the default branch. They do not follow the version PR schedule. For the website, review Bun and VitePress maintenance releases separately. Check both published guides before deploying. For Rust, retain the locked tests and the minimum supported compiler check where defined. For changes to the shared release workflow, follow the pinning steps below.

## Shared Rust release checks

The [shared workflow](.github/workflows/rust-release.yml) runs in two independent workflows per tool. `release.yml` requires Windows x64 and Linux x64. `macos.yml` uses `macos_only: true` and can queue or fail without blocking a draft. Both use the same native tests and extraction checks. Neither shared build can publish.

The assembler looks once for a successful Apple Silicon run from the same repository, commit, event and ref. If available, its verified archive joins the two required downloads in `release-kit`. Otherwise `NOTES.md` explains the omission. `SHA256SUMS` covers exactly the included downloads. A late result is available in the separate run and never changes a draft or a public release.

Pin the same shared workflow commit in each tool's `release.yml` and `macos.yml`. When changing helpers, commit `release/` first, then pin that commit in both helper checkouts in the shared workflow. Run both `dev` rehearsals before tagging. Draft creation and manual crates.io approval stay with the tool repositories. See each tool's `RELEASING.md` for the release procedure.
