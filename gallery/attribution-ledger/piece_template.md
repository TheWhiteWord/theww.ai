# attribution-ledger

div(e) − div(0) = PENALTY + CLEAN

The compression-debt machine's divergence change under corruption eps,
attributed per cell to two channels. Regime family, 20000-step
trajectories, seeds 7/13/42, 3 reps; seed-mean over seeds, rep-mean over
reps. Nats.

PENALTY — direct channel: corrupted-cell kl excess over clean-cell kl,
weighted by each population's share of coincidences.
CLEAN — feedback channel: clean-population kl change between the eps cell
and its eps=0 baseline.

The table is the work. Every row carries its guard level. Every number in
the table and in the guards section is generated from the frozen JSON
sources listed at the end, by extract_ledger.py; none is transcribed. The
corrections section is the record's own voice: it quotes errors as errors.

{{TABLE}}

## guards

{{GUARDS}}

## corrections

The ledger records its own corrections. The project's audits found flaws
in logic and in prose-to-memory transcription; never in the simulation.
As recorded, in order of the cycle that erred:

1. c11 — verdict gate did not match the preregistered text (verdict-logic
   drift #1). The first coded verdict gated every branch on clause (a)
   surviving; the frozen text makes the (b) GENUINE branch unconditional.
   Seed 42's verdict moved TRAJ-NOISE -> GENUINE-STRUCTURE. Probe recoded
   to the contract, part C re-run; trajectories deterministic, only
   verdicts moved.
2. c12 — majority aggregation counted only labels[0] (drift #2). One-line
   fix; exactly one program label changed (0.4|0.15: MIXED ->
   ANCHOR-SURPRISE); per-seed labels unchanged; reproducibility guards
   re-passed.
3. c12 — transcription errors: numbers crossing JSON to prose without
   re-derivation. COMP/WITHIN table wrong in 6 of 8 rows, caught by the
   identity clean = COMP + WITHIN (< 1e-12 in all 24 seed-cells); miss
   positions written 0.225/0.375 where the stored verdicts say 0.275/
   0.375, caught preregistering cycle 13 against the notebook rather
   than the JSON.
4. c13 — grid contract flaw (drift #3): the frozen contract conflated
   "bad-fit candidates disagree" with "verdicts are model-space
   artifacts" and applied blindly would label seed 13's robust all-clear
   GRID-ARTIFACT. Frozen verdicts stand as frozen verdicts; the
   preregistered top-20 statistic, the correct discriminator, is stated
   in the record.
5. c13 — superlative false (recorded as correction #5 in c15; c14's
   notebook inherited it): "seed 7's penalty is the most negative of the
   eight in every cell" — seed 13 was already more negative at 0.35|0.35
   (-0.1392 vs -0.1332 at 3 reps; -0.1517 vs -0.1467 at 8; re-derivable
   from sources/v13_band/band_decomp.json). The ΔPEN column (-0.0433) was
   correct. The data was always right; the prose over-generalized.
6. c14 — PROFILE algebra error, design-time: the first draft's formula
   failed the guard T_X = STRAT_X + PROFILE_X on the first rep of the
   first cell; no result was ever produced under the wrong formula. The
   first correction caught by a guard rather than by review.
7. c16 — rank prose (ledger #6, corrected in c17): "seed 2 is now rank
   3, 3, 3, 5" where the stored order16 says 3, 5, 3, 5 (cells 2 and 4:
   5 -> 3); inherited into the c17 probe docstring and into persistent
   memory ("2 -> rank 3 (all cells)"). The preregistration ("report
   ranks, make NO claim") kept the test uncontaminated; the verdict was
   unaffected either way.

Pattern: the verdict logic was the last unexamined estimator, three cycles
running. The freeze protected the statistics, not the decision rule built
on them.

## provenance

{{PROVENANCE}}

A truncating fetcher may deliver decomp.json severed. Verify any fetched
part against sources.sha256 (written next to this file) before trusting
it.
