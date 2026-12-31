# Bio-Here organization profile

GitHub displays [profile/README.md](profile/README.md) on the public [Bio-Here organization page](https://github.com/bio-here). This repository is separate from the [project index](https://github.com/bio-here/bio-here) and the [documentation site](https://github.com/bio-here/bio-here.github.io).

Keep the four SVG files in `profile/assets/` in sync with the [Field Index masters](https://github.com/bio-here/bio-here/tree/main/brand). The profile uses absolute asset URLs pointing to this repository's `main` branch. Publish the assets with the profile. Check the public page in both light and dark modes after merging.

The organization avatar is a separate GitHub setting. Updating this repository does not change it.

## Shared Rust release checks

The [reusable workflow](.github/workflows/rust-release.yml) builds and tests the calling repository on native Windows x64, Linux x64 and Apple Silicon runners. It reads the release helpers from a pinned revision of this repository. It has no publishing permissions. It returns a `release-kit` artifact with three tested downloads, `SHA256SUMS` and `NOTES.md`.

Each tool pins a reviewed commit of this workflow in its own `.github/workflows/release.yml`. To update the helpers, commit the changes in `release/` first, pin that commit in both helper checkouts, then advance the workflow pin in each tool. Run both `dev` rehearsals before tagging. Draft creation and manual crates.io approval stay with the tool repositories. For the release procedure see each tool's `RELEASING.md`.
