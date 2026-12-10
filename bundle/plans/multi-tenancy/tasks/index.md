# Tasks

## Concepts

* `2.0` **done** [Publish the plan and point the repos to it](t00-setup.md) - The plan lives in fusion-shared as docs/multi-tenancy.md and the CLAUDE.md of each service points to it (rollout step 0).
* `2.0` **done** [Release fusion-shared v0.1.0](t01-shared-v0-1-0.md) - ownership package with scope, header parsing, builders, config, tests and benchmarks (rollout step 1).
* `2.0` **superseded** [Release fusion-bff with the ownership data model](t02-bff-release.md) - Next BFF minor release: data model, personal group, wildcard mapping, new headers, admin endpoints, seed job, permissions, Helm values and docs (rollout step 2). Forward-only.
* `2.0` **superseded** [Adopt ownership in fusion-index](t03-index-adopt.md) - Library, column and migration, service-account config with trusted proxies; enforcement off (rollout step 3).
* `2.0` **superseded** [Adopt ownership in fusion-forge](t04-forge-adopt.md) - Same pattern as index for venv_build, CIBuild and GitWatcher (rollout step 4).
* `2.0` **superseded** [Adopt ownership in fusion-weave](t05-weave-adopt.md) - Owner label, trigger-to-run propagation, relabel job, API-server reference checks, config; weave becomes a trusted proxy towards forge and index (rollout step 5).
* `2.0` **superseded** [Adopt ownership in fusion-wizard](t06-wizard-adopt.md) - Owner on runs, trusted proxy towards forge, index and weave, reference checks, config (rollout step 6).
* `2.0` **superseded** [Scope artifact downloads of job pods](t07-job-pods.md) - runner and code-loader send the pod token and WEAVE_OWNER_GROUP; index honours it through assertableGroups (rollout step 7, W36).
* `2.0` **superseded** [Give external systems owner groups](t08-ext-system-bff.md) - Read and write groups per external system and for the public endpoint (rollout step 7, W37).
* `2.0` **superseded** [Build the group picker and admin views in spectra](t09-spectra-gui.md) - GUI work that follows the BFF API (rollout step 7).
* `2.0` **superseded** [Run the load tests](t10-load-tests.md) - 50,000 resources per service, 500 users, 20 groups per user, p95 under 300 ms per list; plus the login-burst test of the BFF and the 100-group stress user (W35).
* `2.0` **superseded** [Enable enforcement per service](t11-enable-enforcement.md) - Per service dev, then staging, then prod, each only after its migration ran (rollout step 8, W20).
* `2.0` **superseded** [Remove DEFAULT_OWNER_GROUP from the BFF](t12-remove-default-owner-group.md) - The shared default group is replaced by personal groups and the wildcard mapping (W6, W31).
