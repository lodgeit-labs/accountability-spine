# LodgeiT integration notes: what the Accountability Spine needs from LodgeiT

**Status: DRAFT.** This lists every fact the spine asks for, and whether LodgeiT
records it today. It is a check-list for the LodgeiT side, not a specification of
LodgeiT's schema.

**How each line is marked.** Every claim carries one of four marks:

- **run** — checked by running something in this session.
- **read** — read from a file or a source in this session.
- **recalled** — from memory of LodgeiT / the spine work, not re-verified.
- **inferred** — reasoning from the spine's needs, not a check on LodgeiT.

In this draft nothing was checked against a live LodgeiT database or API, so no line
is marked **run**. All "today" answers are **recalled** or **inferred** and must be
confirmed against LodgeiT before the spine relies on them.

| # | Fact the spine needs | Where in the spine | Recorded by LodgeiT today? | Mark |
|---|---|---|---|---|
| 1 | Practice checking setting: which checking results the practice accepts (e.g. only checked-by-second-person, or one person's work too), and who set it. | D16; `the practice accepts checking result *a result*`; base/accountable rules | Not known to be recorded as a practice-level, attributed setting. Individual jobs may imply a review convention; who set it is not recorded today. | recalled / inferred |
| 2 | Practice evidence policy: which AI-read facts are accepted without a person reading them | D25; `the practice evidence policy covers *a claim*` | No. No evidence-policy record known today. | recalled / inferred |
| 3 | The dollar threshold of the evidence policy, and who set it and when | D25 (dollar amount, who, when) | No. Not recorded. | recalled / inferred |
| 4 | A "may check" permission for an actor (who is authorised to check a judgement) | W-A; `an actor is authorised to check *a claim*` | No "may check" permission as such today; authorisations exist for other actions. | recalled / inferred |
| 5 | Practitioner's sign-off, separate from the client's signature | D19; `a person validly signed off *a report*` | The client's e-signature is recorded. A separate practitioner sign-off attached to a report (not a client signature, not publishing/lodging) is not recorded today as a labelled act. | recalled / inferred |
| 6 | Who made each judgement and who checked it (a named person per judgement; checker different, authorised, not conflicted) | D19, W-A, W-B; `judged_by`, `checked_by` | Review/preparer activity is recorded on jobs, but a per-judgement maker/checker pair, on the judgement rather than the document, is not recorded today. | recalled / inferred |
| 7 | Arrival level and reading level of each piece of evidence (5 arrival steps, 4 reading steps) | D23, D24; `arrival_level`, `reading_level` | No. LodgeiT records the document and its source/uploader, not the two ladder levels. | recalled / inferred |
| 8 | The second independent source a fact was matched to | D23 reading 2; `matched to a second source` (profile data) | No. Not recorded today. | inferred |
| 9 | Origin of each tax fact in the tax reconciliation: copied from the ledger, or its own record | D21; tax reconciliation link | To be confirmed. Working assumption: tax facts are recorded, their origin (copied or own) is not a labelled field today. | inferred |
| 10 | Lock identifier for each link, plus the link's locked accountability, checking and trust values | D18; `rests_on_locked` | No. The spine's locked result and lock id do not exist in LodgeiT today. | inferred |
| 11 | Provisional opening: first year with no locked prior year | D21; `provisional` | No. There is no locked prior year record for the spine to read yet. | inferred |
| 12 | The chain links as data: source records, ledger, financial statements, tax reconciliation, tax return (and individual return, SMSF audit certificate) | D21; `at_link`, `link_requires` | Partial. LodgeiT records the job's statements, tax return and accounts, but not as an explicit named link per the spine's chain. | recalled / inferred |
| 13 | Person vs agent kind for every actor that prepares, judges, checks, signs off or accepts | D17; `person`, `agent` | Users are people; system/agent actors are not marked as a distinct kind on these acts today. | recalled / inferred |
| 14 | Arrival level 5 (no document) and the client-ledger-without-source-records record (D22: recorded, not a failure) | D22; `client ledger accepted without source` notice | No explicit record known. Whether the ledger is client supplied without source trace is not a labelled fact today. | recalled / inferred |
| 15 | Exceptions: which claim or report, the reason, who accepted it (a person, not an agent) | `unresolved_exception`, `accepted_exception`, `acceptance_reason`, `accepted` | Exceptions/notes exist in LodgeiT in some form; who accepted, on which claim, with a reason, is not confirmed. | recalled / inferred |

## Notes worth carrying to Andrew

- Items 1 to 3 are D16/D25 practice-level facts. If LodgeiT owns neither, then for the
  near term the practice setting and evidence policy must be supplied to the spine as
  profile data (as the Australian chain is) and recorded with who set them.
- Items 5, 6 and 13 are the ones the spine's checking result (W-B) cannot do without.
  Without a labelled practitioner sign-off and a per-judgement maker/checker pair,
  the spine can only report "unknown" for checking.
- Item 11 (provisional opening) is the only position the spine treats as neither
  failure nor trustworthy; it needs the first-year flag.
