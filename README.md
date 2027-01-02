# Accountability Spine (Logical English kit)

**Status: experimental constraint candidate, v0.7. Not LodgeiT canon.**

Built on Andrew's rulings D15 to D25 (2 January 2027) and the proposed working
design W-A to W-G. See `docs/DECISIONS.md`.

## What it says

Every report under assessment gets an **own** and an **effective** accountability
value (accountable, accepted with exceptions, failed) and a **checking result**
(checked by a second person, one person's work, has unchecked judgements).

- A **judgement** is a point where a named person decided something; an agent's
  output becomes a judgement when a person adopts it (D19). A judgement covered
  by the practice evidence policy belongs to whoever set the policy (D25, W-F).
- A **check** counts only from a different natural person who is authorised and
  has no conflict (W-A, W-C). A report is "checked by a second person" when no
  material claim has a missing or unchecked judgement.
- The **practice** accepts a set of checking results, set by the Owner or Admin
  and recorded with who set it (D16); the practice evidence policy is set in the
  same way, with its dollar threshold (D25). A job cannot state either.
- **Two ladders** on every material claim (D23): **arrival** 1 direct feed, 2
  auto-captured from a known sender, 3 client portal upload, 4 attached by hand,
  5 no document; **reading** 1 structured data, 2 AI-read and matched to a second
  source, 3 AI-read unmatched, 4 read and typed by a person. The floor for
  trustworthy is arrival 1 or reading 2 (D24): below it is not a failure, only
  not trustworthy.
- **Trustworthy** needs an accountable report, an accepted checking result, a
  person's sign-off, completed assurance, no provisional opening, the floor met,
  and no link it rests on untrustworthy (D15).
- **The chain** (D18): a report rests on a prior report only through a frozen
  locked result with a lock identifier. Rules never recompute an earlier link.
  The Australian chain (D21) is profile data: source records, ledger, financial
  statements, tax reconciliation, tax return (and the individual-return and SMSF
  profile facts: audit certificate, provisional opening).

## Checks

```
python3 tests/run_all_layers.py --le2 <LogicalEnglish2> --classic <LogicalEnglish> --require-engines --check-generated
python3 tests/check_chain_timing.py
sha256sum -c SHA256SUMS.txt
python3 tests/check_rule_coverage.py --le2 <LogicalEnglish2>
```

The original Logical English engine has a built-in 0.5 s reasoner limit and 0.4 s
answer limit. The 11-link chain needs them raised (the CI workflow raises both to
5 s in its checkout of the engine; no other engine change).

## What has been verified (2 January 2027)

- 56 of 56 cases agree across LogicalEnglish2 (a3c2da7), the original Logical
  English engine (1b31805, limits raised to 5 s in the checkout), the Prolog
  mirror and the SHACL data gate. Zero LE unread_value warnings.
- Chain timing: 12 links through the mirror in 0.03 s (limit 2 s).
- Rule coverage: 113 of 146 condition removals noticed by the cases; 33 not yet
  noticed (listed in the handoff).
