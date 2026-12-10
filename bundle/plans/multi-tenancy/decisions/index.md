# Decisions

## Concepts

* `2.0` **accepted** [Contexts decide what a user may do](contexts.md) - A user can work in several contexts (admin, normal, AI); the entry point and the way of authentication decide which contexts are possible, and technical users are bound to exactly one.
* `2.0` **accepted** [OpenFGA behind a fusion proxy service as the source of truth](openfga-proxy.md) - Multi-tenancy gets a new OpenFGA-based library and a proxy service in front of OpenFGA that holds rights, memberships and ownership; the ownership package is deprecated.
* `2.0` **superseded** [Multi-tenancy via owner groups and BFF trusted headers](owner-groups-trusted-headers.md) - The BFF resolves owner groups and forwards read and write scope as X-User-* headers; each service enforces ownership through the fusion-shared ownership package.
