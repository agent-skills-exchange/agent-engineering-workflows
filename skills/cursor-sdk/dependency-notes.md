# SDK integration dependencies

Choose one actual language/runtime pair: Node.js plus @cursor/sdk, or Python
plus cursor-sdk. The manifest marks both alternatives optional; this does not
mean a real integration can run without either. The private project supplies
the selected package version/lockfile, runtime, approved model, credentials,
workspace/repository permissions and exact local/cloud/MCP configuration.

The bundled source examples were inherited, not executed or checked against
current SDK releases during migration. Verify actual import names, method and
disposal/stream/wait contracts, runtime detection, supported options and MCP
resume/replacement semantics for the exact selected SDK before integration.
Examples are not a guarantee of ABI/API compatibility or model availability.

Use the existing qualified secret owner. No resolver, credential value or MCP
server is bundled. Network/credentials arrays are empty because this is source
guidance, not an installed client or complete execution allowlist. Resolve the
actual backend destinations, account permissions and data handling before use.
Starting an agent or spending provider funds requires separate authority.
Preserve mandatory review, security settings and bounded private logs. No agent,
provider, model-list, cloud operation, dashboard or monitoring was launched.
