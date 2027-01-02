# Accountability Spine: rule decisions (v0.7)

**Status:** record of decisions. The rules remain an experimental candidate, not LodgeiT canon.

Earlier decisions D1 to D14 (v0.5 record) and the v0.6 working design W1 to W12 stand in
the repository history. The v0.7 rules are built on the rulings D15 to D25 (Andrew,
2 January 2027) and the proposed working design W-A to W-G below. Where a rule is
working design rather than a ruling, this file says so.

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

## Proposed working design for v0.7 (W-A to W-G). NOT ruled by Andrew.

Implemented as described unless marked. Views are ClawDog's.

| # | Item | As built | My view |
|---|---|---|---|
| W-A | Each material claim records who made the judgement and who checked it. The checker is a different person, authorised to check. | Done. A judgement is counted for a named person (`a person authored the judgement on a claim`); a check counts only from a different, authorised person without a conflict and not the judgement's maker. | Agree; flagged for Andrew. |
| W-B | Checking result: "Checked by a second person"; "One person's work"; "Has unchecked judgements" (list). | Done: `second_check`, `single_hand`, `unchecked_judgements`, one per report under assessment (the runner asserts exactly one). | Agree; flagged for Andrew. |
| W-C | A check by someone unauthorised or conflicted does not count; a notice names the reason. | Done in the check rules; the notices are the data-gate/notice vocabulary (`unusable_evidence_item`, `check_not_counted` on the claim). | Agree; flagged for Andrew. |
| W-D | If the result is not one the practice accepts, the job fails. | Done: `checking result not accepted` rejects the report as a whole. | Agree; flagged for Andrew. |
| W-E | A material claim outside the evidence policy with no person's judgement fails with its own reason. | Done: `judgement_missing`. | Agree; flagged for Andrew. |
| W-F | A judgement made by policy belongs to whoever set the policy and does not by itself make the job "more than one person". | Done: the policy setter is the named maker of the judgement for covered claims. | Agree; flagged for Andrew. |
| W-G | Flag for Andrew: a client ledger without source records is arrival 5, so cannot be trustworthy; an audit certificate captured from the auditor's email and read by AI without a second source does not meet the D24 floor. | Built as flagged: the rules do not decide these two cases' trust separately; they follow the ladders. Both are listed for Andrew. | Flagged for Andrew. |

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
  limit. The 11-link chain exceeds it when the interpreter times the whole query. The
  agreement run used a local copy of the classic clone with those two constants raised
  to 5 seconds; no other engine change. This is an environment note, not a rule change.
- "is different from" in LE2 works only when the two variables are introduced as
  different variables: the distinct-person rules use the all-caps id form (`a person P`,
  `a person Q`) and an explicit `P is different from Q`, and a rule that also needs a
  person carries the person with `the person is the actor`.
