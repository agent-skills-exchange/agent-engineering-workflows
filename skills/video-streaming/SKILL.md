---
name: video-streaming
description: Designs secure Mux-style video delivery. Use for direct uploads, signed playback, webhooks, and isolated test setup.
disable-model-invocation: true
metadata:
  agent-skills-exchange-dependencies: dependencies.json
---

# Video streaming

**Need-band:** Safety — private media delivery without turning the application
or database into a video origin.

Use a managed video provider for upload, processing and playback. Keep the
application responsible for authorisation, lifecycle metadata and short-lived
grants—not video bytes.

## Defaults

- Create a separate provider environment for development/test, staging and
  production. Never copy production credentials, assets or identifiers into a
  test environment.
- Browser uploads go directly to a one-use provider URL. The application
  server creates that URL only after re-deriving the caller's authority.
- Use signed playback. Mint short-lived, audience-scoped tokens server-side;
  never expose signing keys or provider API credentials to the browser.
- Treat the webhook as a narrowly public provider ingress. Verify the raw-body
  signature and replay window before parsing or writing anything.
- Store only provider IDs, lifecycle state and application-owned associations
  in the database. Keep captions/thumbnails with the media asset, not an application
  item's presentation label.

## Workflow

1. Define the data boundary, author/viewer roles, retention and provider
   environment before creating credentials.
2. Create least-privilege API credentials, a playback signing key and a
   dedicated webhook endpoint/secret.
3. Capture secrets through the secure desktop/clipboard path into the secrets
   manager. Never use chat, shell history, screenshots or tracked files.
4. Configure exact upload CORS origins and review the exact webhook route.
   Any Access-rule bypass is a security-posture change: stop for an exact
   before/after review and action-bound approval. Consider approved alternatives
   and compensating controls; leave all other routes protected. This guide
   does not authorise a bypass, secret change or live deployment.
5. Load secrets through the deployment platform's encrypted credential
   mechanism and restart only the server process that consumes them.
6. Test with synthetic/non-client video: direct upload, webhook transition,
   signed thumbnail/playback, role denial, bad signature and replay rejection.
7. Record source SHA, environment identity and pass/fail evidence without
   recording secret values, signed URLs, user data or provider payloads.

## Mux configuration

The server-side integration normally needs:

- `MUX_TOKEN_ID`
- `MUX_TOKEN_SECRET`
- `MUX_SIGNING_KEY_ID`
- `MUX_SIGNING_KEY_PRIVATE`
- `MUX_WEBHOOK_SECRET`
- `MUX_CORS_ORIGIN` — non-secret exact origin or reviewed comma-separated list

Use Mux Video read/write permission only unless the code proves another scope
is required. See [reference.md](reference.md) for dashboard setup, webhook and
deployment checks.

## Non-negotiables

- No production media or credentials in isolated/local acceptance.
- No public playback IDs where the product requires private application media.
- No webhook processing before signature and freshness verification.
- No caller-supplied CORS origin, playback audience, asset ownership or role.
- No secret values in Git, chat, command arguments, logs or evidence.
- Passing unit tests is not provider proof; retain one manual end-to-end check.
