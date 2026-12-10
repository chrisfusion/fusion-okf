# Ideas

## Concepts

* `2.0` **idea** [Customer secrets](customer-secrets.md) - Customers create and manage their own secrets; names and changed values can drift from what Kubernetes and the using resources see, and not everyone may use or configure every secret.
* `1.0` **idea** [Rename the forge builder functions](forge-builder-rename.md) - Rename buildFromGit to buildFromToml and buildFromApp to buildFromMetadata, so the names match what the functions build; the BUILD_TYPE values stay unchanged.
* `2.0` **accepted** [Permissions and rights](permissions.md) - Every resource is controlled by an OpenFGA-based permission system; human, technical and AI users, owner groups as in multi-tenancy, and rights on owner groups and single resources instead of global roles.
* `2.0` **idea** [Resource management](resource-management.md) - Cluster resources are limited; every tenant (or the deployment) gets configurable upper limits, workloads declare requests and limits, a confidence level drives priority, and usage is measured over time.
* `2.0` **idea** [Versioning of resources](versioning.md) - Citadel might version its resources, possibly in the audit service; not decided whether versioning belongs there.
