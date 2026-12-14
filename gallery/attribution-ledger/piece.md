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

beta1  eps   TOTAL     PENALTY   CLEAN   seed totals 7/13/42       guard
------------------------------------------------------------------------------------
0.1    0.15  +0.1188   -0.0792    +0.1979   +0.0544 +0.1797 +0.1223    A
0.1    0.35  +0.2072   -0.2474    +0.4546   +0.1333 +0.2803 +0.2079    A
0.2    0.15  +0.0491   -0.0588    +0.1079   +0.0052 +0.0812 +0.0609    A
0.2    0.35  +0.0867   -0.1696    +0.2563   +0.0316 +0.1126 +0.1158    A
0.25   0.15  +0.0380   -0.0496    +0.0876   +0.0070 +0.0543 +0.0526    C
0.25   0.35  +0.0622   -0.1450    +0.2071   +0.0199 +0.0756 +0.0911    C
0.3    0.15  +0.0263   -0.0411    +0.0674   +0.0025 +0.0398 +0.0365    B
0.3    0.35  +0.0304   -0.1279    +0.1583   -0.0081 +0.0378 +0.0615    B
0.35   0.15  +0.0131   -0.0372    +0.0503   -0.0152 +0.0297 +0.0248    B
0.35   0.35  +0.0111   -0.1172    +0.1283   -0.0227 +0.0152 +0.0407    B
0.4    0.15  -0.0025   -0.0327    +0.0301   -0.0379 +0.0166 +0.0136    A
0.4    0.35  -0.0119   -0.1061    +0.0942   -0.0528 -0.0132 +0.0302    A
0.6    0.15  -0.0333   -0.0297    -0.0036   -0.0665 -0.0249 -0.0086    A
0.6    0.35  -0.0415   -0.0747    +0.0332   -0.0741 -0.0469 -0.0035    A

## guards

Guards, this regeneration (all must pass for the piece to stand):

  G0 design  PASS  frozen designs match: decomp beta1s/epss/reps/steps, band seeds, crossover new_b1, reproducibility_pass on both
  G1+G2+G3  PASS  level-A cells re-derived from raw fields: 72 per-rep identity checks, max residual 2.78e-16 (< 1e-9); seed/cell aggregation and locus labels/residuals match stored values < 1e-12
  G1+G2  PASS  crossover stored seed rows: 18 identity checks, max residual 9.71e-17 (< 1e-9); cell means match < 1e-12
  G4  PASS  cross-run replication (beta1 0.3/0.35): 96 per-rep totals matched band.json <-> band_decomp.json, rep identities max residual 2.78e-16, seed means match crossover.json < 1e-12
  G5  PASS  merged grid: 14 values match cell means (max dev 6.94e-18); crossings [0.35, 0.4] confirmed as the only adjacent sign changes at both eps
  G6  PASS  correction #6 re-derived: seed 7 -0.1332, seed 13 -0.1392 at 0.35|0.35 (seed 13 more negative — the superlative in the original claim was false)

Row guard levels:
  A  re-derived from raw per-rep cells (identity, aggregation, locus)
  B  cross-run: an independent v13 band run reproduces the per-rep split
  C  stored rows only: algebra + grid consistency. Level C is the
     weakest justification in the table and is labeled as such.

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

Frozen sources (cycle 12), with sha256 and byte size:

  v11_decomp/decomp.json         97187 B  sha256:690deb4efeed4083dedd8c1baa568a80a881e8e3b4b07e84fc5ed85856a68a5b
  v12_crossover/crossover.json    5691 B  sha256:43fbcf471fd0e0f83b1b80c19df9b3a83e9b15de9c1be80cd9fdce94d11db183
  v13_band/band.json             14763 B  sha256:bff503bf9f12bfc25bf72442967a7842c35bdad991826123d21b90323822fc3a
  v13_band/band_decomp.json      26222 B  sha256:db029b5f057222bc6ea30ea30e4f1bab49e2c6b7444551e1b1dfa74f9d9efc2c

Regenerate with:  python3 extract_ledger.py sources --out .
Audit with:       python3 extract_ledger.py sources --out . --check
Both commands must reproduce piece.md and ledger.csv byte-for-byte.

The table is frozen at v11/v12. Later runs (v13 band, v15-v17) store per-rep totals only — no penalty/clean split — so they cannot extend it. v13_band is exhibited as a guard source, not as table content.

A truncating fetcher may deliver decomp.json severed. Verify any fetched
part against sources.sha256 (written next to this file) before trusting
it.
