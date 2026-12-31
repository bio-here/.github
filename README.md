# Bio-Here organization profile

GitHub displays [profile/README.md](profile/README.md) on the public [Bio-Here organization page](https://github.com/bio-here). This repository is separate from the [project index](https://github.com/bio-here/bio-here) and the [documentation site](https://github.com/bio-here/bio-here.github.io).

Keep the four SVG files in `profile/assets/` in sync with the [Field Index masters](https://github.com/bio-here/bio-here/tree/main/brand). The profile uses absolute asset URLs pointing to this repository's `main` branch. Publish the assets with the profile. Check the public page in both light and dark modes after merging.

The organization avatar is a separate GitHub setting. Updating this repository does not change it.

## Shared Rust release checks

The [shared workflow](.github/workflows/rust-release.yml) runs in two independent workflows per tool. `release.yml` requires Windows x64 and Linux x64. `macos.yml` uses `macos_only: true` and can queue or fail without blocking a draft. Both use the same native tests and extraction checks. Neither shared build can publish.

The assembler looks once for a successful Apple Silicon run from the same repository, commit, event and ref. If available, its verified archive joins the two required downloads in `release-kit`. Otherwise `NOTES.md` explains the omission. `SHA256SUMS` covers exactly the included downloads. A late result is available in the separate run and never changes a draft or a public release.

Pin the same shared workflow commit in each tool's `release.yml` and `macos.yml`. When changing helpers, commit `release/` first, then pin that commit in both helper checkouts in the shared workflow. Run both `dev` rehearsals before tagging. Draft creation and manual crates.io approval stay with the tool repositories. See each tool's `RELEASING.md` for the release procedure.
