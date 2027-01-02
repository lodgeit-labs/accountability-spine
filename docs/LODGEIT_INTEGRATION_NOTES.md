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
| 15 | Exceptions: which claim or report, the reason, who accepted it (a person, not an agent) | D19; `unresolved_exception`, `accepted_exception`, `acceptance_reason`, `accepted` | Exceptions/notes exist in LodgeiT in some form; who accepted, on which claim, with a reason, is not confirmed. | recalled / inferred |
| 16 | The checker's queue (W-J, working): what a second person checks is the judgements, not the arithmetic — evidence a person accepted, coding and classification choices, tax treatments and elections, estimates, accepted exceptions and their reasons, materiality marks, and accepted opening balances. Facts from a direct feed, matched to a second source, or covered by the evidence policy are not in the checker's queue. | W-J (working, not ruled); `docs/DECISIONS.md` | No. LodgeiT does not record a judgement's kind today (coding choice, estimate, materiality mark, ...), so the spine cannot tell a queue item from an arithmetic fact or a direct feed. A judgement-kind field would be needed. | inferred |
| 17 | D26: a second person who prepared a claim or is named responsible for it means the job is not "one person's work" | D26; `preparedBy`, `responsibleActor`; `another person involved` | Preparer and responsible actor are recorded on jobs; whether they are a *natural person* and whether they differ from the signer is not a labelled fact today. | recalled / inferred |
| 18 | D27: a carried fact (from an earlier locked link) takes that link's trust and needs no arrival or reading level of its own | D27; `rests_on_locked`, `support from a link` | Partly. The lock record does not exist in LodgeiT today (item 10); once it does, the spine treats a claim in a report resting on a locked accountable link as carried. | inferred |
| 19 | D29 opening-balance practice setting: whether the Owner or Admin allows a person to accept opening balances when they cannot be verified against last year's closing balances, and who set that setting | D29; `practice allows a person to accept opening balances`, `opening_setting_set_by` | No. No opening-balance acceptance setting is known in LodgeiT today. | inferred |
| 20 | D29 opening-balance acceptance: who accepted the opening balances and the reason; result shown as "accepted with exceptions" | D29; `accepted_opening`, `opening_acceptance_reason` | No. Not recorded today as a labelled acceptance with who and why. | inferred |
| 21 | The two top labels (D31): "Trustworthy" and "Prepared, not independently reviewed", with a chain showing the weaker of its links' labels | D30, D31; `check_top_label`, `trustworthy`, `prepared_not_independently_reviewed` | No. LodgeiT does not show these labels today; the spine derives them. | inferred |
| 22 | Opening-balance derivation (W-K working): a ledger link that does not rest on a locked prior-year financial statements link is provisional | W-K (derived, working); `at_link ledger`, `rests_on_locked` | No. There is no locked prior-year financial statements link for the spine to read yet (item 11). | inferred |

## Notes worth carrying to Andrew

- Items 1 to 3 are D16/D25 practice-level facts. If LodgeiT owns neither, then for the
  near term the practice setting and evidence policy must be supplied to the spine as
  profile data (as the Australian chain is) and recorded with who set them.
- Items 5, 6 and 13 are the ones the spine's checking result (W-B) cannot do without.
  Without a labelled practitioner sign-off and a per-judgement maker/checker pair,
  the spine can only report "unknown" for checking.
- Item 11 (provisional opening) is no longer a declared flag: under W-K it is
  derived from a ledger link with no locked prior-year financial statements link.
  Under D29 a practice setting (with who set it) plus a natural person's acceptance
  with a reason turns it into "accepted with exceptions"; both are not trustworthy.
- D31 gives two top labels: "Trustworthy" (needs checked by a second person) and
  "Prepared, not independently reviewed" (one person's work meeting every other
  trust condition). "Has unchecked judgements" can never be trustworthy (D30),
  whatever the practice accepts. A chain shows the weaker of its links' labels.
- W-J (the checker's queue) is working design, not ruled: the rules treat every
  person-made judgement as one the second person checks until a judgement-kind is
  recorded.
- Review-2 facts: each lock is its own record (prior report, locked accountability,
  checking, trustworthy, lock identifier, and the locked top label — trustworthy,
  prepared_not_independently_reviewed or none) so a report can rest on several prior
  links; and a carried claim names the prior report it is carried from (D27). A
  natural person other than the signer who accepts an exception or accepts the
  opening balances is another person involved (D26).
