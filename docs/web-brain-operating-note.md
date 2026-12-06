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

## Two Brain patterns, both in use

The wider programme runs two related but different maps. Knowing which one you are editing
decides what belongs in it.

**Knowledge-space / agent-operating map.** Maps how agents, roles, memories, repo boundaries,
execution surfaces and verification disciplines relate. Its subject is *the work*, not the domain:
peer-of, part-of, governed-by, source-of. It is a navigation layer — it helps a human or an agent
decide where a thing belongs *before* asking which repo or proof surface should carry authority.
Meaning lives in the thought title, the note text, the labels and the type, never in colour alone.

**Domain / legislation map.** Maps a knowledge domain — for example AU tax legislation — into a
structure that can later feed Logical English, schemas, RDF/SHACL and counterfactual tests. It
separates legal sources, interpretations, vocabulary, computations and executable rule files. It
is a vocabulary and source-topology map *before* it is an executable rule base, and a lens for
selecting what becomes executable rather than an import of the domain. Imported source vocabulary
is quarantined first, crosswalked second, and only a reduced executable spine graduates into
Logical English — where the proof and counterfactual tests, not the map, are the promotion gate.

The Accountability Spine map in this repository is the second kind. Agent, role and operating
concerns belong on the first kind; do not load them into the domain map.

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
├── Domain layer
│   ├── Claim
│   ├── Evidence
│   ├── Provenance
│   ├── Responsible actor
│   ├── Authorised independent review
│   ├── Unresolved exception
│   ├── Assurance procedure
│   ├── Trust derived / not asserted
│   ├── RDF/SHACL projection
│   ├── Logical English proof spine
│   └── Counterfactual tests
├── Operational layer
│   ├── What is candidate
│   ├── What is verified
│   ├── What is LE-native verified
│   ├── What is SHACL-validated
│   ├── What is still external ontology / not imported
│   └── Which PR, commit or result file is the canonical evidence
├── Public red lines
└── Promotion gate: when this becomes verified LE/RDF/SHACL canon
```

The domain layer describes the model; the operational layer says how far each part has actually
got. Keeping them apart is what stops "we mapped it" reading as "we verified it".

The tree is a shape, not a contract. Nodes may be added; the status and red-line nodes may not be
dropped, because they are what stops the map being read as a claim of canon.

## Handoff files are directive posture

A `desired-web-brain.json` or equivalent handoff is a **directive** artefact: it tells an observer
how to act on the map. It is not a graph node and carries no authority of its own.

The wider architecture separates that from deterministic node YAML, which carries identity, type,
provenance, hashes, temporal intervals and executable status, and *is* machine-readable truth for
deterministic tooling. Nothing in this repository currently carries node posture. If that changes,
the two must stay visibly distinct: directive YAML asks how the observer should behave, node YAML
answers what fact, rule, state or provenance exists.

## Wording for the map itself

Use this where the public map needs to describe its own standing:

> The Brain map is a public navigation/status map for the Accountability Spine. It mirrors the
> current candidate structure and verification posture, but it is not the canonical artifact.
> Canonical authority lives in this repository: Logical English rules, RDF/SHACL shapes, schemas,
> tests, validation outputs, and reviewed PR history. External ontologies and legislative
> vocabularies are treated as candidate inputs until reduced to an executable spine and verified
> through Logical English and/or SHACL gates.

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
