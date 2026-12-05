# JSON Schemas (experimental)

Two draft JSON Schema (2020-12) files:

| File | Purpose |
|---|---|
| `fbt_accountable_claim_envelope.schema.json` | The accountable-claim envelope: one material claim, its evidence items, provenance chain and derived assurance gate. |
| `fbt_accountable_claim_envelope.input.schema.json` | The input-only projection, for callers that must not send derived fields. |

Both are well-formed drafts. They have **not** been validated against real
payloads, and they are not LodgeiT canon.

## About the `$id` values

The `$id` in each file is:

```
https://lodgeit.org/schemas/experimental/fbt-accountable-claim-envelope-v0.1.schema.json
https://lodgeit.org/schemas/experimental/fbt-accountable-claim-envelope-input-v0.1.schema.json
```

These are **identifiers only**. They do not resolve today: nothing is served at
those paths on lodgeit.org. A validator that tries to dereference them will get
a 404.

This is deliberate. The schema files in this repository are the single source of
truth. Publishing a second copy under `lodgeit.org/schemas/` would create a
mirror that drifts silently the moment either copy is edited. If these URLs are
ever made to resolve, they should be generated from this repository at publish
time rather than hand-copied.

Until then, resolve the schemas by relative path:

```python
import json, pathlib
schema = json.loads(pathlib.Path("schemas/fbt_accountable_claim_envelope.schema.json").read_text())
```
