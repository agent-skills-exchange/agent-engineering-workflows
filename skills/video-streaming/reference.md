# Video streaming reference

## Provider-neutral architecture

```text
author browser
  -> application: request upload after role/content checks
  <- one-use provider upload URL with exact CORS origin
  -> provider: upload video bytes directly

provider
  -> exact public webhook route
  -> raw-body signature + replay verification
  -> idempotent event claim
  -> monotonic asset-state update

viewer browser
  -> application: request grant after current entitlement check
  <- short-lived signed playback/image URL
  -> provider CDN
```

The application and Supabase/Postgres do not proxy or store video bytes. The
database keeps application asset identity, provider upload/asset/playback IDs,
status, duration, failure/caption state and associations to application content.

## Mux dashboard setup

Create a dedicated development/test **environment**, not merely a token inside
the production environment.

1. **API access token:** create a token with Mux Video read/write permission.
   Capture its token ID and one-time secret separately.
2. **Playback signing key:** create a signing key. Capture the key ID and the
   complete private key. Validate the key with `openssl pkey -check` without
   printing it; preserve either literal PEM or base64-encoded PEM according to
   the application's parser.
3. **Webhook:** register the application's exact HTTPS webhook URL and capture
   its signing secret. Do not use a broad callback prefix or development
   tunnel for a durable deployment.
4. **CORS:** configure the application with exact HTTPS origins. The request's
   `Origin` may select from that server-owned list but must never extend it.

Typical secret names are:

```text
MUX_TOKEN_ID
MUX_TOKEN_SECRET
MUX_SIGNING_KEY_ID
MUX_SIGNING_KEY_PRIVATE
MUX_WEBHOOK_SECRET
```

`MUX_CORS_ORIGIN` is deployment configuration rather than a credential. Keep
all values server-side; client bundles may receive only upload URLs and signed
playback/image URLs.

## Secure capture and deployment

- Use the local secret-capture workflow to write directly to Bitwarden Secrets
  Manager. A long/multiline private key may be imported from a clipboard or
  selected file only when the helper writes straight to the secret store,
  reports length/validation only and clears temporary storage/clipboard.
- Do not paste values into an MCQ, chat, terminal command, `.env`, JSON example
  or ticket. Do not show them in screenshots.
- Install deployments through encrypted systemd credentials or the platform's
  equivalent. Bind installation to a reviewed proposal containing secret
  **names**, destination/mode and source digests—never values.
- Restrict credential readability to the application service. Restart it after
  installation because most runtimes read environment variables only at boot.
- Evidence may state that five non-empty values were installed and may record
  encrypted-blob digests; it must not include plaintext or signed playback
  URLs.

## Direct upload

The server must re-derive active staff/editor authority and canonical content
ownership before calling Mux. Create a one-use direct upload with:

- exact `cors_origin` chosen from server configuration;
- signed playback policy;
- an application-owned immutable asset ID as `passthrough`/correlation;
- idempotency in the application's upload request/asset row.

The browser PUTs bytes to Mux. Never send provider credentials to the browser
or proxy large video bodies through the application/Supabase Storage.

## Signed playback

Keep the RSA private key in server memory only. Mint short-lived RS256 tokens
with a server-selected audience:

- `v` — video playback;
- `t` — thumbnail;
- `s` — storyboard.

Re-check current entitlement before every grant. Unready, failed, detached or
unauthorised assets receive no token. Use shorter expiry for images and a
bounded playback window with renewal for active viewers.

## Webhook boundary

Mux cannot complete an interactive Cloudflare Access login. Do not silently
create a bypass. Changing Access is a security-posture change requiring an
exact before/after review of the control, threat, alternatives, compensating
controls, attack surface, residual risk, rollback and validation, followed by
action-bound approval. Consider an approved separate ingress or supported
machine authentication before a bypass. If specifically approved, scope any
exception to the exact webhook path, preserve every other route and verify
raw-body signatures and replay rejection. Application verification alone
does not establish that the posture change is safe or authorised.

Webhook handling order:

1. read the raw request body;
2. parse the `Mux-Signature` timestamp and candidate `v1` signatures;
3. enforce Mux's replay window and compare HMACs in constant time;
4. validate the event envelope;
5. claim the provider event ID in a unique receipt table;
6. resolve only an existing application asset by owned passthrough/provider ID;
7. apply a monotonic lifecycle transition;
8. mark the receipt processed only after the write succeeds.

Duplicates return success, stale/bad signatures fail, and an event must never
create an application asset by itself. Log only bounded event type, local asset
ID and outcome—not bodies, signatures, URLs or personal data.

## End-to-end acceptance

Use a small synthetic/non-client video and record provider/environment identity
without recording media URLs or secrets.

- Direct upload URL is created only for an authorised editor and uses the exact
  expected CORS origin.
- Browser upload completes without application/Supabase carrying video bytes.
- Webhook signature passes and moves the same asset through processing to ready.
- Duplicate delivery is idempotent; bad and stale signatures are rejected.
- Signed thumbnail and playback work for authorised entitled viewer roles.
- Anonymous, unrelated, inactive and wrong-resource users receive no grant.
- Token expiry/renewal works; no long-lived reusable signed URL is persisted.
- Restart preserves configuration and webhook processing.
- Other routes remain behind Access; origin/provider ports remain non-public.

Provider/free-tier availability and billing are not correctness evidence. Keep
the environment isolated and deliberately remove test assets only under the
project's normal deletion/retention authority.
