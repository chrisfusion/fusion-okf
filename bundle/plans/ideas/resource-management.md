---
type: Idea
title: Resource management
description: Cluster resources are limited; every tenant (or the deployment) gets configurable upper limits, workloads declare requests and limits, a confidence level drives priority, and usage is measured over time.
tags: [resources, weave, scheduling, multi-tenancy]
x-fusion-release: "2.0"
x-fusion-lifecycle: idea
x-fusion-canonical: okf
status: draft
generated: { by: human:chrisfusion, at: 2026-12-10T14:30:00Z }
---

# Problem

- **Limited cluster resources:** resources in a cluster are limited. The limits can be:
  - PVC storage
  - external storage for PVCs, such as NetFS, NetApp or S3
  - ephemeral storage
  - RAM, CPU and GPU
  - the number of PVCs or pods that can run
  - the number of secrets
- **GPU:** for GPU, the question is whether a workload can use it or not.

# Requirements

- **Upper limit per resource:** each of these resources has a configurable upper limit, per tenant, or for the whole deployment when multi-tenancy is off.
- **Resources per workload:** when customers deploy something new, they can configure which resources it uses. This applies not only to [WeaveApps](/contracts/crds/weaveapp.md) but to all resources, such as steps and shared volumes.
- **Confidence levels:** a resource gets a confidence level, which says how important it is when it comes to resources. The reason: when resources get low, some resources can be scaled down and others should be prioritized. This is the technical way to prioritize resources over other resources, and the scheduler uses it.
- **Overcommit:** the user can overcommit resources. This follows the same logic as Kubernetes: there are requested resources and limits. Not overcommittable:
  - PVC size
  - GPU
  - the number of PVCs
  - the number of secrets
- **Usage timeline:** it is visible which resource used which resources over time, as an overview of the last n seconds (for example one week).
- **Measured usage:** for each piece of software, there are measured values of which resources it actually uses.
- **User prediction (requests):** the user also gives a prediction of what the software needs, normally what they allocate as must-have resources. In Kubernetes terms, these are the **requests**: the lower limit, what the workload is guaranteed. The **limits** are the upper bound.
- **Hints:** the user gets hints when the measured resources differ from the requested resources.

# Ideas

## Better start times

The user gets a prediction of the best time for their cronjob. For example, if it's known how the cluster was used over the last n days, the user can be told which time slot is best.

This can go further: if the average resource use of a chain (its steps) or of a WeaveApp is known, it can be scheduled more efficiently. For example, when a chain or app starts, it can be moved to a better time, possibly the start or each step.

There are several ways a user can choose how their software starts:

- **Exactly when the user says:** if too many resources are already allocated, the start fails with an error.
- **As wished, but it may be scheduled later:** prioritized by confidence level.
- **At the most efficient point:** the system finds the sweet spot between efficiency and time.

## Fusion coins

All needed (or wanted) resources are merged into something like a currency, called fusion coins.

- Like in the real world: when resources are unlimited, a coin has no value. The tighter the limits get, the more a coin is worth.
- The problem is how to combine the values of the different resources.
- A tenant is limited by all resources (hard upper cap). So a tenant can have n coins, and every resource used reduces the amount of coins.
- At different times there are different bottlenecks, sometimes RAM and sometimes CPU. So a coin's value can vary.
- Because users have limited coins, they will schedule and optimize their applications.
- Coins can be given to users or tenants. That way a manager can decide which tenant is more important, or how many coins each user in a tenant can use.
- Coins can work like a stock exchange.
- **Trade market:** prices follow supply. When a lot of a resource is free, it's worth almost nothing (cheap), so that's a good time to use it. For example, a memory-heavy application is cheaper when lots of memory is free, and more expensive when memory is nearly full.
- **Earned confidence:** confidence levels can be used here too, so trusted users or tenants get more coins. This should keep users who just push unreviewed AI-generated work from causing problems.
  - Well-deployed, reviewed resources that use the cluster efficiently are rewarded. Their confidence rises, and so does the confidence of the user who deployed them and of that user's tenant. Poor deployments lower it.
- **Overrule:** sometimes a manager needs a poor application running as soon as possible, for example under time pressure. Normally that application or its user has very low confidence, so there must be a way to overrule it.
  - Deployments that are poor, or that come from users with low confidence, cost more coins. If a manager gives those people or applications many coins, the deployment can still run immediately.
- **Simple for the user:** it all sounds complicated, so it has to be nice and easy for the user:
  - A fusion coin always means usage over time, like AI tokens.
  - The user gets a tool with graphs from the last weeks, where they can slide their application around in time and see a prediction of how many coins it would cost at each time.
  - The user can always see how many coins they've used.

# Open

- The confidence level of a resource (scheduler priority) and the earned confidence of applications, users and tenants should combine, but the shared name can confuse. Maybe rename one of them.
