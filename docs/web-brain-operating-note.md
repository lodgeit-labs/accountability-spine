# Web Brain operating note

How the public TheBrain graph relates to this repository, and the rules for updating it.

Status: operating note. Not canon. Adopted from Streamace's TheBrain/Web Brain management rule
for this programme.

## What the Brain is, and is not

The Brain is a **publication and status map**. It is not a second source of truth.

Canon is the repository: the Logical English rules, the SHACL shapes, the validation results,
`README.md`, and the PR history. Where the Brain and the repository disagree, the repository is
right and the Brain gets corrected.

Public entry point: <https://bra.in/4j3BPE>.

## Rules

**1. Single writer per phase.** For any phase exactly one surface is the source of truth: the
local desktop TheBrain, the web/public Brain, or a repo handoff file (`desired-web-brain.json` or
equivalent Markdown). Two agents writing local and web Brain at the same time is the failure mode
this rule exists to prevent.

**2. Snapshot before sync.** Before pulling web into local, pushing local to web, or rebuilding
the local graph, export a snapshot with a manifest and hashes. A rebuild without a snapshot is
data loss with extra steps.

**3. Public content must be safe.** The web Brain is public the moment it syncs. Before publishing:

- candidate/non-canon labels are visible on every thought that needs one;
- conceptual notes only;
- verification status stated, with links to the repository or PR artefacts;
- no secrets, credentials, client data, local filesystem paths, raw audit records, or private
  evidence.

`Public Red Lines` in the live graph carries the short form of this list.

**4. Local may be richer than web.** The local desktop Brain can hold working structure that never
publishes. It still does not hold private credentials or client data unless that has been
explicitly approved. Streamace manages the local graph through the TheBrain local API — thought
creation, notes, links, thought types. The local Accountability graph was built from
`desired-web-brain.json` and corrected to include thought types; treat that file, not an
ad-hoc series of clicks, as the reproducible input.

## Intended structure for this programme

```
Accountability Spine — Candidate External Ontology
├── Status / verification posture
├── Logical English spine
├── RDF/SHACL projection
├── Counterfactual tests
├── Evidence / provenance concepts
├── Public red lines
└── Promotion gate: when this becomes verified LE/RDF/SHACL canon
```

The tree is a shape, not a contract. Nodes may be added; the status and red-line nodes may not be
dropped, because they are what stops the map being read as a claim of canon.

## Update workflow

1. Repository artefacts change first. The Brain never leads.
2. Generate or update the handoff file (`desired-web-brain.json` or equivalent).
3. Review the public-safety boundaries above before anything syncs.
4. Publish or update the web Brain.
5. Record the public URL and the resulting status back into the repository or docs.
6. Never imply the Brain is canon. Say it mirrors current candidate/public status.

## Promotion gate

The Brain stops describing this as candidate when the repository stops describing itself that way:
Logical English, RDF/SHACL, and the validation results all verified, the README's "Known gaps"
section closed, and Andrew has said canon. Until then, every publish carries the candidate label.
