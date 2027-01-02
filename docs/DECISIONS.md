# Accountability Spine: rule decisions (v0.7)

**Status:** record of decisions. The rules remain an experimental candidate, not LodgeiT canon.

Earlier decisions D1 to D14 (v0.5 record) and the v0.6 working design W1 to W12 stand in
the repository history. The v0.7 rules are built on the rulings D15 to D25 and D26 to D31
(Andrew, 2 January 2027) and the working design below. Where a rule is working design
rather than a ruling, this file says so.

## Ruled by Andrew, 2 January 2027 (D15 to D25)

- **D15.** A report is trustworthy only if every link it rests on is trustworthy.
- **D16.** Which checking results a practice accepts is set by the LodgeiT Owner or Admin, recorded with who set it. A job cannot state or change it.
- **D17.** Only a person can be the responsible actor or the checker.
- **D18.** Assess one link at a time. A link's result is locked and passed forward as a recorded fact. Rules never recompute an earlier link.
- **D19.** Checking is about judgements. Every judgement has a named person. A judgement is any point where a person decided something, including accepting a document as evidence or accepting an exception. An agent's output becomes a judgement when a person adopts it. Publishing, lodging and the client's signature are system steps, not checks and not the practitioner's sign-off.
- **D20.** Evidence that arrives by a traced route needs no judgement about how it arrived. A document a person decides is acceptable is a judgement.
- **D21.** Australian chain, as profile data: source records rest on nothing; ledger rests on source records where held and on last year's locked financial statements for opening balances; financial statements rest on the ledger; tax reconciliation is its own link resting on the financial statements, and every tax fact in it states its origin (copied from the ledger, or its own record); tax return rests on the tax reconciliation (individual with business or investments, company, trust, partnership, SMSF); an individual with no business or investments: tax return rests on source records; lodgement is an event on the tax return after the client signs, not a link; SMSF: the audit certificate is required evidence before lodgement; first year with no locked prior year is "provisional opening", not a failure and not trustworthy until the prior year is locked.
- **D22.** Accepting a client ledger without tracing to source records is not a failure. It is recorded.
- **D23.** Two ordered ladders replace the single evidence level. No numeric weights.
  - **Arrival:** 1 direct feed from the source system; 2 captured automatically from a known sender, fingerprint stored; 3 uploaded by the client through the portal; 4 attached by hand by staff; 5 no document.
  - **Reading:** 1 already structured data; 2 read by AI with page and position recorded and matched to a second independent source; 3 read by AI, not matched; 4 read and typed by a person.
- **D24.** Floor for trustworthy: every material claim is arrival 1 or reading 2. Anything less is not a failure, only not trustworthy.
- **D25.** The practice's evidence policy is set by the Owner or Admin, with who and when. It states which AI-read facts are accepted without a person reading them, up to what dollar amount. That policy is the named judgement for every fact it covers. A fact outside it needs a person's own judgement.

## Ruled by Andrew, 2 January 2027, afternoon (D26 to D31)

- **D26.** A second person who prepares a claim, or is named responsible for it, means the job is not "one person's work".
- **D27.** A fact carried from an earlier locked link needs no arrival or reading level of its own. It takes that link's trust. Built as a per-claim input fact `a claim is carried from a prior report`; only a claim whose report rests on that prior through a lock and which has no evidence item of its own is exempt (review-2 fix 1).
- **D28.** A sole practitioner makes the judgements and gets a clean sign-off. The job is recorded as "Prepared, not independently reviewed". That is not a failure and not an exception.
- **D29.** Where opening balances cannot be verified against last year's closing balances, a practice setting (Owner or Admin) may allow a person to accept the opening balances. The acceptance is recorded with who and why. Ruled outcome (same day, 16:32): accepted opening balances show as "accepted with exceptions".
- **D30.** "Has unchecked judgements" can never be trustworthy, whatever the practice accepts. (Ruled 2 January 2027, 16:32; raised as W-H.)
- **D31.** "One person's work" is shown as "Prepared, not independently reviewed": a clean result and a separate label from Trustworthy. (Ruled 2 January 2027, 16:32; raised as W-I.) Trustworthy needs the checking result "checked by a second person"; a report that is "Prepared, not independently reviewed" meets every other trust condition; a chain shows the weaker of its links' labels. The lock record carries the locked top label (trustworthy / prepared_not_independently_reviewed / none); "rests on a link prepared without independent review" reads that label; the data gate rejects a label that contradicts the lock's other values (review-2 fix 4).

## Working design for v0.7 (W-A to W-K). Where working, NOT ruled by Andrew.

Implemented as described unless marked. Views are ClawDog's.

| # | Item | As built | My view |
|---|---|---|---|
| W-A | Each material claim records who made the judgement and who checked it. The checker is a different person, authorised to check. | Done. A judgement is counted for a named person (`a person authored the judgement on a claim`); a check counts only from a different, authorised person without a conflict and not the judgement's maker. | Agree; flagged for Andrew. |
| W-B | Checking result: "Checked by a second person"; "One person's work" (shown as "Prepared, not independently reviewed", D31); "Has unchecked judgements" (list). | Done: `second_check`, `single_hand`, `unchecked_judgements`, one per report under assessment (the runner asserts exactly one). The two top labels (D31) are separate: `trustworthy` and `prepared_not_independently_reviewed`. | Agree; the label is ruled as D31. |
| W-C | A check by someone unauthorised or conflicted does not count; a notice names the reason. | Done in the check rules; the notices are the data-gate/notice vocabulary (`unusable_evidence_item`, `check_not_counted` on the claim). | Agree; flagged for Andrew. |
| W-D | If the result is not one the practice accepts, the job fails. | Done: `checking result not accepted` rejects the report as a whole. | Agree; flagged for Andrew. |
| W-E | A material claim outside the evidence policy with no person's judgement fails with its own reason. | Done: `judgement_missing`. | Agree; flagged for Andrew. |
| W-F | A judgement made by policy belongs to whoever set the policy and does not by itself make the job "more than one person". | Done: the policy setter is the named maker of the judgement for covered claims. | Agree; flagged for Andrew. |
| W-G | Flag for Andrew: a client ledger without source records is arrival 5, so cannot be trustworthy; an audit certificate captured from the auditor's email and read by AI without a second source does not meet the D24 floor. | Built as flagged: the rules do not decide these two cases' trust separately; they follow the ladders. Both are listed for Andrew. | Flagged for Andrew. |
| W-H | "Has unchecked judgements" can never be trustworthy, whatever the practice accepts. | RULED as D30. Built: trust needs the checking result "checked by a second person". | Ruled. |
| W-I | Top results. "Trustworthy" needs the checking result "checked by a second person". "One person's work" meeting every other trust condition is shown as "Prepared, not independently reviewed": clean, but a separate label from Trustworthy. A chain shows the weaker of its links' labels. | RULED as D31. Built: `a report is trustworthy` (effective accountable, checked by second person, practice accepts second check, sign-off, assurance, no provisional opening, floor, every link trustworthy) and `a report is prepared not independently reviewed` (accountable, accepted checking result, sign-off, assurance, no provisional opening, floor, not unchecked, not trustworthy, every link at least prepared-not-independently-reviewed). Query `check_top_label`. | Ruled. |
| W-J | What a second person checks is the judgements, not the arithmetic: evidence a person accepted, coding and classification choices, tax treatments and elections, estimates, accepted exceptions and their reasons, materiality marks, and accepted opening balances. Facts from a direct feed, matched to a second source, or covered by the evidence policy are not in the checker's queue. | WORKING DESIGN, not ruled. Recorded in `docs/LODGEIT_INTEGRATION_NOTES.md` (item 16) and here. A judgement carries no kind in the data model, so the rules cannot yet remove a direct-feed, matched or policy-covered fact from the checker's queue; every person-made judgement is treated as one a second person checks. Flagged for Andrew. | Agree with the queue; needs a judgement-kind fact to build. Flagged. |
| W-K | Provisional opening is derived, not declared: a ledger link that does not rest on a locked prior-year financial statements link is provisional. Under D29, if the practice setting allows it and a person accepts the opening balances with a reason, the result is "accepted with exceptions" instead of provisional. Neither is trustworthy. | The "derived, not declared" part is WORKING DESIGN, not ruled: built. `a report has a provisional opening` now holds for a report at link ledger that does not rest on a locked financial statements link; the `provisional` input fact is gone. Under D29 the ruled outcome is built: a practice setting (with who set it) plus a natural person's acceptance with a reason gives "accepted with exceptions"; neither is trustworthy. | D29 outcome ruled; derived part working, flagged. |

## How the v0.7 rules are put together

- **Core** holds evidence and provenance, judgements and checks, people and sign-off,
  the checking result, the practice setting and evidence policy, exceptions, the chain,
  failures and notices, the two results (accountability and trust).
- **Australian profile** is data: link names and their `link requires` facts, the SMSF
  audit-certificate requirement, the individual-return link, the provisional opening,
  and the "shown as lodged" display. The chain is never hard-coded in the core rules.
- **The chain (D18).** A report rests on a prior report only through a
  `rests_on_locked` fact carrying the prior's locked accountability, checking, trust
  values and a lock identifier. Rules never recompute the prior link.
- **People (D17).** `an actor is a natural person` (person and not agent) is the one
  helper every person check uses: responsible actor, judgement maker, checker, sign-off,
  accepting an exception.
- **Ladders (D23, D24).** Arrival 1 to 5 and reading 1 to 4 on material claims; the trust
  floor is arrival 1 or reading 2 (see `a claim is below the reading floor`).
- **Positive accountability definition.** `a report has an acceptable base` (the shared
  conditions); `accountable report` (base, no validly accepted own exception);
  `accepted with exceptions` (base and a validly accepted exception, or a locked
  accepted exception). The runner asserts, on every case and layer, that a report's value
  is `accountable` exactly when it is neither `failed` nor `accepted_with_exceptions`.

## Departures from the brief

- The classic Logical English engine's own tokenizer rejects an apostrophe in a template
  ("one person's work"); the wording is `is work by one person`.
- The classic engine does not treat two "a person" phrases in one rule as the same
  variable; the second reference uses "the person". The classic engine also needs the
  reason/notice constants written as separate words for a negation to match; rule
  constants are written spaced (the runner normalises).
- The classic engine has a built-in 0.5 second reasoner limit and 0.4 second answer
  limit. The 11-link chain (q13_chain_of_11_links) exceeds it when the interpreter times
  the whole query. The pinned classic engine is NOT edited. The long chain is kept out of
  the classic run (cases.json marks q13 `"classic_skipped": true`); the 8-link chain and
  the mirror timing test (12 links) still run. The runner treats a classic time limit
  warning, or an answer with an unbound variable, as a tooling error, so a timeout can
  never pass as an answer.
- W-J's checker's-queue categories (coding and classification choices, tax treatments and
  elections, estimates, materiality marks, accepted opening balances) are not facts in
  the data model yet; the rules treat every person-made judgement as one the second
  person checks. Flagged for Andrew.
- The SHACL data gate reads a report's locked values as flat triples on the report, so
  "two different locks for the same prior link" is detected as a report carrying two
  different lock identifiers (`conflicting_locks`). The current chains are linear (one
  prior per report), so the flat form is not ambiguous in any case.
- "is different from" in LE2 works only when the two variables are introduced as
  different variables: the distinct-person rules use the all-caps id form (`a person P`,
  `a person Q`) and an explicit `P is different from Q`, and a rule that also needs a
  person carries the person with `the person is the actor`.
