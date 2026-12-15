### Quick reference

#### Authenticate a request

```bash
curl "https://api.sudomock.com/api/v1/me" \
  -H "x-api-key: sm_your_api_key"
```

Keys start with `sm_` and are created in the dashboard. The key spends credits,
so keep it on the server or in an environment variable, never in client code.
`GET /api/v1/me` is the cheapest way to confirm a key is live: it returns the
account, the plan and the remaining credits.

For a browser editor, the server creates a Studio session and the browser
receives a short lived token, so the key never leaves your infrastructure.

#### Call the REST endpoints

| Operation | Purpose |
|-----------|---------|
| `POST /api/v1/psd/upload` | Upload a PSD or PSB and get its layer UUIDs |
| `GET /api/v1/psd-mockups` | List uploaded templates |
| `GET /api/v1/psd-mockups/{uuid}` | Smart objects, text layers, colours, sizes |
| `GET /api/v1/psd-mockups/{uuid}/layers` | Every layer, inside smart objects too, to hide some per render |
| `PATCH /api/v1/psd-mockups/{uuid}` | Rename a template or name its colours |
| `POST /api/v1/renders` | Render a PSD mockup |
| `POST /api/v1/renders/video` | Render a short video from a mockup |
| `POST /api/v1/photo-mockups` | Turn a product photo into a mockup |
| `PUT /api/v1/photo-mockups/{mockup_id}/print-areas` | Replace the print areas on it |
| `POST /api/v1/photo-mockups/{mockup_id}/render` | Render artwork onto it |
| `POST /api/v1/image-to-psd/orders` | Open an Image to PSD order as an unpaid draft |
| `POST /api/v1/image-to-psd/orders/{order_id}/confirm` | Pay for it with the card on file |
| `GET /api/v1/folders` | List the folders in the library |
| `POST /api/v1/folders` | Create a folder |
| `POST /api/v1/folders/move` | Move mockups and folders into a folder |
| `POST /api/v1/fonts` | Upload a custom TTF or OTF |
| `POST /api/v1/remove-background` | Return a transparent PNG cutout |
| `POST /api/v1/check-seams` | Check whether a pattern tile repeats without a visible seam, free |
| `POST /api/v1/fix-seams` | Repair the seams of a pattern tile as a job, 60 credits |
| `GET /api/v1/jobs/{job_id}` | Status of one background job |
| `POST /api/v1/webhook-endpoints` | Register a callback URL |
| `GET /api/v1/me` | Account, plan and remaining credits |

The full set, including delete, list, webhook delivery inspection and Studio
sessions, is in the API reference.

#### Shape a render request

```json
{
  "mockup_uuid": "MOCKUP_UUID",
  "smart_objects": [
    {
      "uuid": "SMART_OBJECT_UUID",
      "asset": { "url": "https://example.com/artwork.png", "fit": "crop" }
    }
  ],
  "text_layers": [
    { "uuid": "TEXT_LAYER_UUID", "text": "Limited edition" }
  ],
  "export_options": { "image_format": "webp" }
}
```

`mockup_uuid` is the only required field. The response carries
`data.print_files[].export_path`, the URL of the finished image, and
`data.render_uuid`.

To leave layers out of one render, add `hidden_layers` with up to 50 layer
UUIDs from `GET /api/v1/psd-mockups/{uuid}/layers`. Hiding a group hides
everything inside it, and the template itself does not change. The list also
holds the layers inside a smart object's contents, and a layer hidden there
is hidden in every copy of that smart object. Over MCP, `get_psd_mockup` with
`include_layers` lists the same layers and `render_psd_mockup` takes the same
`hidden_layers`.

#### Place artwork inside a print area

| Mode | Behaviour | Use when |
|------|-----------|----------|
| `fit` | Scales inside the area and keeps proportions. Default. | The whole design has to stay visible |
| `fill` | Stretches to the bounds and distorts proportions | The artwork already matches the proportions of the area |
| `crop` | Covers the area, keeps proportions, cuts the overflow | All over prints and whole product designs |

Colour is set per smart object with a hex value or a name you saved earlier,
and `blending_mode` selects a Photoshop layer blend mode.

#### Repeat artwork as a pattern

Add `"tile": true` to a smart object's `asset` to repeat the artwork across the
whole area. `size` is then one tile, `fit` places the artwork inside each tile,
and `position` sets where the grid starts. A tile without a `size` returns
`422`. `tile_spacing` leaves a gap between tiles, as a percentage of the tile
size from 0 to 100: the horizontal gap is that percent of the tile width, the
vertical gap that percent of the tile height. It is used only when `tile` is
`true`.

Check the tile with `POST /api/v1/check-seams` (over MCP, `check_seams`)
before tiling it. It is free and answers in the same call with `status`:
`seamless`, `faint_seam` or `visible_seam`. Send `crop_aspect`, width over
height, when `fit` is `crop`. On `visible_seam`, offer `POST /api/v1/fix-seams`
(`fix_seams`): 60 credits, returns a `job_id`, read the repaired tile from
`result_url` on the job, and the credits come back if it fails. Ask before
spending them.

```json
{
  "uuid": "SMART_OBJECT_UUID",
  "asset": {
    "url": "https://example.com/pattern.png",
    "fit": "fill",
    "size": { "width": 600, "height": 600 },
    "tile": true,
    "tile_spacing": 25
  }
}
```

A video render built from a mockup takes the same two fields on its smart
objects. A photo mockup takes them in an entry's `placement`, where the sizing
answer is one tile: `fit` on a print area, `coverage` on a surface, or `width`
and `height` on either. Over MCP, `render_psd_mockup` takes them inside the
`asset`, and `render_photo_mockup` and `render_video` take them as parameters
of their own.

#### Set the output format and size

| Field | Values | Default |
|-------|--------|---------|
| `image_format` | `webp`, `png`, `jpg` | `webp` |
| `image_size` | 100 to 10000: the width on a PSD render, the longer side on a photo mockup render, with the other side following the template or the photograph. `original` on a PSD render for the file's own size and resolution | 2048, or 1024 while the account is in trial |
| `quality` | 1 to 100, ignored for PNG | 90 |

#### Receive a result by webhook

`render.succeeded`, `render.failed`, `upload.succeeded`, `video.succeeded`,
`video.failed`, `photo_mockup.ready`, `photo_mockup.rejected`,
`photo_mockup.failed`, `photo_mockup_render.succeeded`,
`photo_mockup_render.failed`, `seam_fix.succeeded`, `seam_fix.failed`, and
`webhook.test` from the test action.

A failed upload arrives as `render.failed`, so subscribe to it if you ingest
PSDs.

### Workflow

#### 1. Upload a PSD once

```bash
curl -X POST "https://api.sudomock.com/api/v1/psd/upload" \
  -H "x-api-key: sm_your_api_key" \
  -H "Content-Type: application/json" \
  -d '{ "psd_file_url": "https://example.com/tshirt.psd", "psd_name": "T-shirt front" }'
```

Store `data.uuid`, then the `uuid` of each smart object, text layer and group
layer. Everything after this is a render against those UUIDs.

A smart object that holds smart objects or text lists them in its own entry,
under `smart_objects` and `text_layers`, and a nested smart object can hold its
own in turn. A nested entry's `position` and `quad` are pixels in its parent
smart object's document, not on the canvas. Fill a nested slot by putting its
`uuid` in the render's `smart_objects` or `text_layers` array, like a top-level
one. Names repeat across parents, so map names to UUIDs per parent. Giving a
parent smart object an `asset` while also filling or hiding a layer inside it
returns `422` with `NESTED_SLOT_CONFLICT`.

#### 2. Render it many times

```bash
curl -X POST "https://api.sudomock.com/api/v1/renders" \
  -H "x-api-key: sm_your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "mockup_uuid": "MOCKUP_UUID",
    "smart_objects": [
      { "uuid": "SMART_OBJECT_UUID", "asset": { "base64": "iVBORw0KGgo...", "fit": "crop" } }
    ]
  }'
```

#### 3. Turn a product photo into a mockup

Send one photograph to `POST /api/v1/photo-mockups` as `source_url` or
`source_base64`. SudoMock proposes print areas on it. Confirm them, or replace
them with `PUT /api/v1/photo-mockups/{mockup_id}/print-areas`, which takes up to eight
four point quads. Then render with `POST /api/v1/photo-mockups/{mockup_id}/render`,
naming exactly one target per entry: a print area, or a whole surface, a
product or a room's main wall, for an all over print.

The mockup lists print areas in `quads`, each with a `print_area_id`, and
surfaces in `surfaces`, each with a `surface_uuid` and a `label` saying what the
surface is, such as `pillow` or `wall`. Read the label to pick the surface
you mean. The replace call takes an optional `print_area_id` on each area: an
area that sends one of this mockup's ids keeps it, an area without one gets a
new id, and an id from anywhere else returns `422`. Over MCP,
`update_photo_mockup_print_areas` takes the same field.

A photograph that cannot be used comes back rejected, and its credits are
returned.

#### 4. Take delivery of async work

1. Register the endpoint with `POST /api/v1/webhook-endpoints`.
2. Store the returned secret. It is shown in full once, on create and on
   rotate, and later reads mask it.
3. On every delivery read `X-SudoMock-Signature` and `X-SudoMock-Timestamp`.
   The signature is `HMAC-SHA256(secret, "{timestamp}.{rawBody}")`, hex
   encoded, over the raw body.
4. Compare in constant time, reject a timestamp older than five minutes, and
   only then act on the payload.
5. Inspect attempts with
   `GET /api/v1/webhook-endpoints/{endpoint_id}/deliveries` and replay a single
   one once the endpoint is fixed.
