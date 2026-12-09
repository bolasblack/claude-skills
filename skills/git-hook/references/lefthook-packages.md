# Lefthook Packages by Manager

Grep this file for one manager, as [lefthook.md](lefthook.md) Step 2 says; the row and
any note below the table start with the manager's name. One row per manager.
`Channel` is the [lefthook.md](lefthook.md) Step 2 channel the row serves. Package
names and add commands come from Lefthook's install docs, at
`https://lefthook.dev/installation/<page>/`. The `lefthook` key is the manager's own
command for running the project's copy, used as the YAML `lefthook` value. Nix and asdf
have no Lefthook page; their rows come from nixpkgs and the asdf plugin index. Confirm
the add command on the live page before running it, since the docs change between
releases.

| Manager | Channel | Package | Add | `lefthook` key | Page |
| --- | --- | --- | --- | --- | --- |
| npm | language | `lefthook` | `npm install --save-dev lefthook && npm approve-scripts --no-allow-scripts-pin lefthook` | `npm exec --no -- lefthook` | node |
| yarn | language | `lefthook` | `yarn add --dev lefthook` | `yarn lefthook` | node |
| pnpm | language | `lefthook` | `lefthook: true` under `allowBuilds` in `pnpm-workspace.yaml`, then `pnpm add -D lefthook` | `pnpm exec lefthook` | node |
| uv | language | `lefthook` (PyPI) | `uv add --dev lefthook` | `uv run lefthook` | python |
| bundler | language | `lefthook` (RubyGems) | `gem "lefthook", require: false` in the Gemfile's development group | `bundle exec lefthook` | ruby |
| go | language | `github.com/evilmartians/lefthook/v2` | `go get -tool github.com/evilmartians/lefthook/v2` | `go tool lefthook` | go |
| composer | language | `evilmartians/lefthook` (Packagist) | `composer require --dev evilmartians/lefthook` | `vendor/bin/lefthook` | php |
| swiftpm | language | `https://github.com/csjones/lefthook-plugin.git` | `.package(url: "https://github.com/csjones/lefthook-plugin.git", exact: "<version>")` in Package.swift | `swift package --disable-sandbox lefthook` | swift |
| mise | tool | `lefthook` | `mise use lefthook@<version>` | `mise exec -- lefthook` | mise |
| devbox | tool | `lefthook` (nixpkgs) | `devbox add lefthook@<version>` | `devbox run lefthook` | devbox |
| nix | tool | `lefthook` (nixpkgs) | add `lefthook` to the dev shell's packages | `nix develop --command lefthook` | none (nixpkgs) |
| asdf | tool | `lefthook` (plugin index, jtzero/asdf-lefthook) | `asdf plugin add lefthook`, then `lefthook <version>` in `.tool-versions` | `asdf exec lefthook` | none (asdf-plugins) |
| homebrew | system | `lefthook` | `brew install lefthook` | unset | homebrew |
| scoop | system | `lefthook` | `scoop install lefthook` | unset | scoop |
| winget | system | `evilmartians.lefthook` | `winget install evilmartians.lefthook` | unset | winget |
| apt | system | `lefthook` (Cloudsmith repository) | Cloudsmith `setup.deb.sh`, then `sudo apt install lefthook` | unset | deb |
| yum | system | `lefthook` (Cloudsmith repository) | Cloudsmith `setup.rpm.sh`, then `sudo yum install lefthook` | unset | rpm |
| apk | system | `lefthook` (Cloudsmith repository) | Cloudsmith `setup.alpine.sh`, then `sudo apk add lefthook` | unset | alpine |
| aur | system | `lefthook` (from source) or `lefthook-bin` | `yay -S lefthook` | unset | arch |
| snap | system | `lefthook` | `snap install --classic lefthook` | unset | snap |
| pipx | system | `lefthook` (PyPI) | `pipx install lefthook` | unset | python |
| gem | system | `lefthook` (RubyGems) | `gem install lefthook` | unset | ruby |
| go-install | system | `github.com/evilmartians/lefthook/v2` | `go install github.com/evilmartians/lefthook/v2@<version>` | unset | go |
| release-binary | system | GitHub release asset | download from the latest release, update with `lefthook self-update` | unset | manual |

- npm: not `npx lefthook`; with `node_modules` missing, it fetches whatever version the registry has. In npm 11.20, `allowScripts` in package.json is advisory: an unlisted `postinstall` still runs with a notice, and npm says a future release will block it. `npm approve-scripts --no-allow-scripts-pin lefthook` records `"allowScripts": {"lefthook": true}` without asking the user, as with pnpm, so `npm install` keeps activating hooks for every Lefthook version. `--ignore-scripts` or a set `CI` (Lefthook's own check) still skips it, so the direct activation command stays the documented path.
- mise: `mise install` and `mise exec`, which every hook runs through the `lefthook` key, trust the project's config automatically, and `mise use` can too: each writes a record under `trusted-configs/` in mise's state directory (`~/.local/state/mise` by default). A config with only `min_version` and plain `[tools]` versions needs no trust outside paranoid mode, but the record is still written.
- pnpm: pnpm runs no dependency install script by default, and current pnpm fails the install with `ERR_PNPM_IGNORED_BUILDS` until `allowBuilds` in `pnpm-workspace.yaml` rules on `lefthook`. Add `lefthook: true` there by hand, creating the file if there is none, without asking the user: adopting Lefthook already trusts it, and its `postinstall` only runs `lefthook install`, so `pnpm install` activates hooks as npm's does. Edit the file rather than pass `--allow-build=lefthook`: before pnpm 11.23.0 that flag replaced every other `allowBuilds` entry and reordered the file (pnpm issue 13872). pnpm 10 uses `onlyBuiltDependencies` instead, as Lefthook's node page says.
