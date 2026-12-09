# Git Hook Specification

## General Git-Hook Boundary

The skill remains named, discovered, and organized around reusable Git-hook automation.
Each hook manager is an explicit implementation branch; no current manager becomes the
identity or complete trigger surface of the skill. A generic Git-hook request preserves
the repository's existing manager until migration is explicitly chosen.

**Why:** The user expects other Git-hook tools to be supported over time. Coupling the
skill's identity to one manager could turn a generic request into an unintended
migration.

## Assessment and User Decision

Generic setup first inspects the repository, recommends one manager from observable
fit, explains the alternative, and waits for the user's selection before mutation. An
explicit manager named in the request already supplies that selection unless it
conflicts with an existing owner. Selection uses existing ownership, the natural hook
expression model, available project tooling, and explicit operating or supply-chain
constraints; it does not use a score.

Lefthook is the default recommendation. git-hook-pure is recommended only for
repository-owned executable composition, explicit offline or self-contained operation,
auditable vendoring, or minimum manager supply-chain surface. A project with no channel
that can supply Lefthook is not a reason to recommend git-hook-pure; the Lefthook
branch asks the user which channel to add. Current-machine availability is disclosed
separately from reproducible fresh-clone provisioning, and does not decide the
recommendation.

**Why:** The user wants a small, understandable assessment and retains the final choice.
Separating facts, recommendation, and selection prevents setup from silently encoding
the agent's risk tolerance or replacing an existing owner. The user decided that
git-hook-pure is for complex requirements only and that ordinary projects use Lefthook;
a missing install channel is solved by adding one, not by changing managers. A
recommendation that counted a binary on the agent's machine would differ by who ran
the setup.

## Reusable Default, Contextual Materialization

Provide reusable adoption paths aimed at ordinary Git-hook needs across arbitrary
repositories. Reuse hook configuration and supporting scripts where policy is shared,
while leaving project-specific jobs and commands with the repository that owns them.

The agent chooses tracked manager, configuration, and handler locations from existing
repo-owned conventions and uses a branch-specific documented fallback only when no
convention exists.

**Why:** Repositories use different native layouts such as `scripts/`, `bin/`, or
`tools/`. One universal path would reduce reuse and create unnecessary structure.

## Clean Repository-Local Adoption

Adoption stays repository-local, avoids changing global Git or tool configuration, and
adds only the smallest justified tracked surface. It works through the package
managers, tool managers, and task systems the project already uses. It introduces no
new task system or package lifecycle script for Git hooks, and adds a package manager
or tool manager only when the user approves it as Lefthook's install channel. Downloaded
installation artifacts and installed hook state under Git-private paths remain
clone-private. Reusable source configuration, vendored managers, and hook
scripts may be tracked according to the selected manager's native model.

**Why:** Installation should neither pollute the host environment nor spread setup
across unnecessary files and ecosystems.

## Lefthook Version Owned by the Project

In the Lefthook branch, the skill holds no Lefthook version, binary, or checksum. The
version belongs to the target repository's install channel: the lockfile of a language
dependency, the config of an adopted tool manager, or each developer's own install. The
YAML `min_version` keeps Lefthook's ordinary meaning, a minimum rather than an exact pin.

**Why:** A version held by the skill decides every project's Lefthook version: a
project cannot upgrade until the skill releases again, and projects set up earlier stay
on the old release even when a bug they hit is fixed upstream. The user's position is
that the skill should not manage the version.

## Lefthook Official Install Channel

The Lefthook branch installs Lefthook through one of Lefthook's official channels. A
language package manager the project already uses and Lefthook publishes to comes
first, then a tool manager the project adopted. When neither exists, the agent asks the
user, recommending a package manager or tool manager suited to the project to add; a
system channel, where each developer installs Lefthook, is the alternative and is used
only on the user's explicit confirmation. No single ecosystem is required. Lefthook's
package name per manager lives in one reference file the agent looks up by manager.

**Why:** The user prefers a platform's official mechanism to a patch. Official channels
keep installation and upgrades with Lefthook's own distribution, and reusing the
project's channel adds no new toolchain. The user
requires that projects in any language work, so the branch is not tied to npm or any
other one package manager. A system channel leaves Lefthook's version and installation
to each developer, where the project cannot pin it, so the user discourages it and
wants it chosen explicitly. A lookup file keeps package names out of the workflow prose
and lets the agent read only the manager it needs.

## git-hook-pure Upstream-Owned Adoption

The git-hook-pure branch owns only selection and adoption guidance. The official
repository remains the source of its executable, tests, license, release checksums, and
detailed operating documentation. This skill does not redistribute those upstream
artifacts or become a second version and release owner.

When a target repository selects git-hook-pure, it pins an exact upstream version and
vendors the standalone executable through that tag's upstream `install-standalone.sh`.
npm and Node.js are not installation prerequisites. The committed executable's
embedded version is that repository's project-facing version owner; ordinary hook
execution then needs no package manager, network, or external hook-manager binary.

**Why:** Keeping implementation and release evidence with upstream avoids stale copies
and avoids assuming a language toolchain merely to adopt a shell hook manager, while
target-repository vendoring still provides repository-owned executable composition and
a smaller runtime supply-chain surface. It does not remove trust in the publisher,
bootstrap, or repository hook code.

## Explicit Fresh-Clone Activation

Every manager branch gives a newly cloned worktree one documented repository-local
activation path and does not assume clone will execute repository code. Reuse an
existing onboarding or bootstrap surface when present, while keeping a direct command
available without introducing a new task system. Required checks remain independently
enforced outside local hooks.

**Why:** Git does not activate tracked hook configuration during clone. Explicit setup
makes fresh clones predictable without executing repository code during checkout or
treating optional local hooks as enforcement.
