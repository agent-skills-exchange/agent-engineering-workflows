# Video integration dependencies

This package is guidance, not a provider client, application implementation or
deployment. The private project supplies the real server, database, provider
environment, current API contracts, role/asset model and secret-handling owner.
Mux credential names in the guide are examples, not values or proof of access.
Source tests make no provider request and need no credentials or network.

Any live provider operation requires separate current authority and qualified
credentials. Access-rule changes require exact security-posture review and
action-bound approval. Secret capture and deployment use the existing qualified
private workflow, not a new secret-handling implementation in this package.

The manifest declares an optional Mux integration destination for planning only;
it is not an exhaustive runtime allowlist for uploads/CDN/webhooks, nor a grant
to contact it. Resolve exact provider destinations and contracts in the actual
project before operation. No live integration or end-to-end acceptance claimed.
