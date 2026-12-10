# Changes per repository

## Concepts

* `2.0` **superseded** [BFF personal groups, group modes and new headers](fusion-bff.md) - fusion-bff gains personal groups, rw/ro group modes, the wildcard mapping, seen-OIDC-group tracking, new admin endpoints and the three new trusted headers.
* `2.0` **superseded** [ext-system-bff groups per external system](fusion-ext-system-bff.md) - Each external system gets configured read and write owner groups, and the ext BFF forwards that scope to index as a trusted proxy.
* `2.0` **superseded** [forge owner on builds, CIBuilds and GitWatchers](fusion-forge.md) - fusion-forge records an owner on venv_build rows and on the CIBuild and GitWatcher resources, and scopes its API.
* `2.0` **superseded** [index owner column and scope](fusion-index.md) - fusion-index stores owner_group on registry_artifact and scopes lists, reads, writes and the owner move through the shared package.
* `2.0` **superseded** [runner and code-loader send pod token and owner group](fusion-runner.md) - Job pods download artifacts from index with their service-account token and assert the run's owner group as read scope.
* `2.0` **done** [Ship the ownership package](fusion-shared.md) - fusion-shared provides the ownership package - scope, header parsing, query builders, config and Gin middleware - once for all services.
* `2.0` **superseded** [spectra group picker and admin views](fusion-spectra.md) - The GUI gets a group picker on every create form, the owner-group admin overview, dry-run and retire, and a warning before an owner move.
* `2.0` **superseded** [weave owner label, run propagation and proxy role](fusion-weave.md) - The weave API server labels every CR with its owner, copies the label from triggers to runs, checks references and forwards the user's scope to forge and index.
* `2.0` **superseded** [wizard run owner and proxy role](fusion-wizard.md) - A wizard run is owned by the group the user picks at start; everything the run creates gets that owner, and the wizard forwards only that scope.
