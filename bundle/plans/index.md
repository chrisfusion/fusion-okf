# Plans

Plan pages carry `x-fusion-lifecycle` (idea, proposed, accepted, in-progress, done, rejected, superseded); `status` says whether the page itself was reviewed.
When a plan is done, the current-state pages are updated from the code and the plan stays here as history.

## Subdirectories

* [ideas](ideas/index.md) - Single ideas that are not an initiative yet - one page each.
* [multi-tenancy](multi-tenancy/index.md) - Owner group per resource, enforced in every service from the scope the BFF forwards. Planned in okf; the original plan in fusion-shared/docs/multi-tenancy.md is the reference.
* [platform-2.0](platform-2.0/index.md) - Umbrella for release 2.0, named Citadel - built on 1.0, implemented from this bundle; multi-tenancy is a big part of it.

## Plans

| Release | Plan | Type | Lifecycle | Status | Tasks done | Canonical text |
|---|---|---|---|---|---|---|
| 1.0 | [Rename the forge builder functions](ideas/forge-builder-rename.md) | Idea | idea | draft | - | `okf` |
| 2.0 | [Multi-tenancy (owner groups)](multi-tenancy/initiative.md) | Initiative | in-progress | draft | 13/13 | `okf` |
| 2.0 | [Platform 2.0 (Citadel)](platform-2.0/initiative.md) | Initiative | proposed | draft | - | `okf` |
| 2.0 | [Customer secrets](ideas/customer-secrets.md) | Idea | idea | draft | - | `okf` |
| 2.0 | [Permissions and rights](ideas/permissions.md) | Idea | accepted | draft | - | `okf` |
| 2.0 | [Resource management](ideas/resource-management.md) | Idea | idea | draft | - | `okf` |
| 2.0 | [Versioning of resources](ideas/versioning.md) | Idea | idea | draft | - | `okf` |

## Planned changes by current-state page

* [fusion-bff REST API](/apis/bff-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-ext-system-bff REST API](/apis/ext-bff-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-forge REST API](/apis/forge-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-index REST API](/apis/index-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-weave REST API](/apis/weave-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-wizard REST API](/apis/wizard-api.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [CIBuild](/contracts/crds/cibuild.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [GitWatcher](/contracts/crds/gitwatcher.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveApp](/contracts/crds/weaveapp.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveChain](/contracts/crds/weavechain.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveJobTemplate](/contracts/crds/weavejobtemplate.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveRun](/contracts/crds/weaverun.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveServiceTemplate](/contracts/crds/weaveservicetemplate.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WeaveTrigger](/contracts/crds/weavetrigger.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [WizardRun](/contracts/crds/wizardrun.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [Trusted identity headers](/contracts/trusted-headers.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [Owner group](/glossary/owner-group.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-bff](/services/fusion-bff.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-ext-system-bff](/services/fusion-ext-system-bff.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-forge](/services/fusion-forge.md) - [Rename the forge builder functions](ideas/forge-builder-rename.md), [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-index](/services/fusion-index.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-runner](/services/fusion-runner.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-shared](/services/fusion-shared.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-spectra](/services/fusion-spectra.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-weave](/services/fusion-weave.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
* [fusion-wizard](/services/fusion-wizard.md) - [Multi-tenancy (owner groups)](multi-tenancy/initiative.md)
