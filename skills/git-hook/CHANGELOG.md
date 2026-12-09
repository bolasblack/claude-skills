# Changelog

## 2026-12-09

### Install Lefthook through the project's own channel

- **Changed:** The Lefthook branch no longer copies a bundled runner into the target repository. The skill holds no Lefthook version, checksum, or downloader. The agent installs Lefthook through one of Lefthook's official channels: as a development dependency of the project's language package manager when Lefthook publishes to it (npm, PyPI, RubyGems, Go, Composer, Swift), else through a tool manager the project already uses (mise, devbox, or similar), else through a system channel each developer installs from, documented in the existing onboarding. With a pinning channel the YAML `lefthook` key runs the project's own copy; `min_version` is Lefthook's ordinary minimum, set for the system channel and optional where a lockfile or tool manager pins the version. Fresh-clone activation is `lefthook install` through that channel.
- **Why:** The runner accepted exactly one Lefthook release, verified against checksums inside it, and required `min_version` to equal it, so the skill decided every project's Lefthook version: a project could not upgrade without a new skill release, and projects set up earlier stayed on the old version, one of them hitting a bug already fixed in a later Lefthook. The user decided that the skill should not manage the version and should not be tied to npm, since projects in any language must work.
