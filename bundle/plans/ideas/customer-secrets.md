---
type: Idea
title: Customer secrets
description: Customers create and manage their own secrets; names and changed values can drift from what Kubernetes and the using resources see, and not everyone may use or configure every secret.
tags: [secrets, weave, multi-tenancy]
x-fusion-release: "2.0"
x-fusion-lifecycle: idea
x-fusion-canonical: okf
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T13:35:00Z }
---

# Problem

- **Naming drift:** Kubernetes secrets have technical names, but customers prefer simpler names. If a secret gets a customer-friendly name, that name and the Kubernetes name can drift apart.
- **Changes not picked up:** when a secret changes, the resources that use it don't always pick up the new credentials. For example, a pod may read the secret only at startup. So the changed secret and reality can drift apart: the user believes the new credentials are in use, but they aren't.

# Requirements

- Customers can create the secrets they need themselves.
- With multi-tenancy coming later, not everyone may use or configure every secret.
- Secrets can be used, for example:
  - injected into a [WeaveApp](/contracts/crds/weaveapp.md)
  - by the token tool: weave's `externalAuthRef`, which injects tokens that are created at startup against an OIDC mechanism
- A secret must not be deleted while it is in use. Open: find a secure way to check this.
- It must be visible which real user created, changed or deleted a secret.
- The customer-friendly name and the Kubernetes name of a secret must not drift apart.
- After a secret changes, it must be clear whether the resources that use it actually use the new credentials.
- In multi-tenancy mode, hundreds of secrets can be listed and filtered without putting too much load on Kubernetes.
- Secrets can be backed up with cronjobs. This should be part of a larger backup system with multi-tenancy, which is a separate, future plan.

# Constraints

- Credentials should normally come from a vault or something similar. To keep it easy, a user can enter the vault path. The vault itself is not managed by the platform.
