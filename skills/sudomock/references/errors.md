### Common gotchas

- **Uploading the same PSD again.** Upload once, keep the mockup UUID. A second
  upload costs time and a concurrency slot for nothing.
- **Losing the webhook secret.** It is returned in full only on create and on
  rotate. Store it in the same step.
- **Verifying a signature over parsed JSON.** Use the raw request body. A
  re-serialised object produces a different hash.
- **Sending `fill` by accident.** The default `fit` never distorts. Send `fill`
  only when stretching is what you want.
- **Ignoring the concurrency headers.** `X-Concurrent-Limit`,
  `X-Concurrent-Used` and `X-Concurrent-Remaining` are on every response.
  Over the limit returns `429`. Wait for work in flight, do not retry at once.
- **Ignoring `Retry-After`.** The request rate limit is 1,000 requests per
  minute and every response carries `RateLimit-Limit`, `RateLimit-Remaining`
  and `RateLimit-Reset`. A `429` carries `Retry-After` in seconds. Seam checks
  have a ceiling of their own: 30 new checks per minute per account. A repeat
  check of the same image and `crop_aspect` does not count. Above the ceiling
  a check answers `429` with `Retry-After`.
- **Promising a size before checking entitlements.** A trial account renders at
  most 1024 on the side `image_size` names, the width on a PSD render and the
  longer side on a photo mockup render, and its output carries a watermark.
  Leave `image_size` out
  and the render comes out at 1024; name a larger size and the request returns
  `402` with `OUTPUT_RESOLUTION_LIMIT`.
- **Retrying a permanent error.** `LINKED_SMART_OBJECT_CONTENT_MISSING` is a
  `422` and re-uploading the same file will not help. Run Embed Linked in
  Photoshop, or supply the design in the render request.
- **Assuming a missing font.** When a text layer reports `font_available: false`
  it renders in a fallback unless you supply a font. Upload one with
  `POST /api/v1/fonts`, which takes a TTF or OTF up to 5 MB on Pro and Scale.
- **Reading REST parity into an MCP tool.** Use the schema the connection
  actually offers rather than assuming a tool mirrors its REST counterpart.

Credits are charged only on a successful request. A failed request is not
billed.

### Status codes

| Status | Meaning |
| --- | --- |
| `402` | The request cannot be paid for, or a trial account is over a trial limit. Read `error_code` to tell the cases apart. |
| `409` | Conflicts with something that already exists or is still running: an `Idempotency-Key` reused for a different upload, a font name already on the account or the font ceiling reached, a photo mockup still being prepared or held by another write, or an Image to PSD order that is not at the step the call needs. |
| `429` | Rate limit or concurrency limit exceeded. Read `Retry-After`. |

### Rate limits and concurrency limits

Two ceilings answer `429`: a request rate, and a cap on how many long
operations run at once. Both report their state in response headers, and
`error.type` says which one you hit.

### Retry strategy

Retry `429`, `500`, `502`, `503`, `504` and network errors. Do not retry `400`,
`401`, `402`, `403`, `404` or `422`: fix the request or the billing state first.
Credits are charged only on successful requests.

```javascript Retry with backoff
async function apiRequest(url, options, maxRetries = 3) {
  for (let attempt = 0; attempt < maxRetries; attempt++) {
    const response = await fetch(url, options)

    if (response.ok) return response.json()

    // A limit was hit. The server says how long to wait.
    if (response.status === 429) {
      const after = response.headers.get('Retry-After') || '60'
      await sleep(parseInt(after) * 1000)
      continue
    }

    // Server side or upstream. Back off and try again.
    if (response.status >= 500) {
      await sleep(Math.pow(2, attempt) * 1000)
      continue
    }

    // Client side. Fix the request instead of repeating it.
    const error = await response.json()
    throw new Error(
      error.detail || error.message || JSON.stringify(error),
    )
  }

  throw new Error('Max retries exceeded')
}

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms))
}
```
