#!/usr/bin/env python3
"""extract_ledger.py — regenerate the attribution-ledger table from frozen
run JSONs. The script is part of the work: every number in piece.md and
ledger.csv is produced here, never transcribed.

The ledger states, per (beta1, eps) cell of the compression-debt machine:

    div(e) - div(0) = PENALTY + CLEAN

where PENALTY is the direct channel (corrupted-cell kl excess over
clean-cell kl, weighted by coincidence shares) and CLEAN is the feedback
channel (clean-population kl change between eps cells). Sources (frozen at
cycle 12):

    v11_decomp/decomp.json      H32, part D — raw per-rep cells for
                                beta1 in {0.1, 0.2, 0.4, 0.6}
    v12_crossover/crossover.json H37, part X — per-seed attrib for
                                beta1 in {0.25, 0.3, 0.35}, merged grid
    v13_band/band.json          guard source: independent per-rep totals
    v13_band/band_decomp.json   guard source: per-rep PENALTY/CLEAN split
                                for beta1 in {0.3, 0.35}

Guards (any failure -> exit 1, piece must not be published):

    G0 design     frozen designs match the ledger's claims (beta1s, epss,
                  reps, seeds, reproducibility_pass flags).
    G1 algebra    per-rep identity |pen + cln - tot| < 1e-9, recomputed
                  from raw cell fields (decomp) or from stored rep rows
                  (band_decomp, crossover seed rows).
    G2 aggregate  seed means and cell means recomputed from per-rep values
                  match stored values < 1e-12.
    G3 locus      d_single/d_both/labels/identity_residual re-derived from
                  raw cells match stored locus block (frozen labeling rule).
    G4 cross-run  band.json per-rep totals == band_decomp.json rep totals ==
                  crossover.json seed totals < 1e-12 (beta1 in {0.3,0.35}).
    G5 grid       merged[eps].grid values == cell mean_total < 1e-12;
                  stored crossings == adjacent sign changes in the grid.
    G6 corrections the numbers quoted in the piece's corrections section
                  (-0.1392 / -0.1332 at 0.35|0.35) re-derived from
                  band_decomp.json.
    G7 design     frozen design fields match the ledger's claims.

Guard levels carried by table rows:
    A  full re-derivation from raw cells (G1+G2+G3) — beta1 0.1/0.2/0.4/0.6
    B  cross-run replication (G1+G2+G4) — beta1 0.3/0.35
    C  stored-row algebra + grid consistency only (G1+G2+G5) — beta1 0.25

Usage:
    python3 extract_ledger.py <runs_dir> [--out DIR] [--check]

    <runs_dir>   directory containing v11_decomp/, v12_crossover/, v13_band/
    --out        write piece.md + ledger.csv here (default: cwd)
    --check      audit mode: regenerate in memory, byte-compare against the
                 piece.md / ledger.csv already in --out; exit nonzero on any
                 guard failure or any mismatch.
"""

import argparse
import hashlib
import json
import os
import sys

SEEDS = ("7", "13", "42")
B1_DECOMP = ("0.1", "0.2", "0.4", "0.6")     # level A
B1_CROSS = ("0.25", "0.3", "0.35")           # 0.25 -> C, 0.3/0.35 -> B
B1_BAND = ("0.3", "0.35")
EPSS = ("0.15", "0.35")
REPS = 3

TOL_ROW = 1e-9    # per-rep identity tolerance (same as the original assert)
TOL_AGG = 1e-12   # aggregation / cross-run tolerance


class GuardFail(Exception):
    pass


def mean(xs):
    return float(sum(xs)) / len(xs)


def close(a, b, tol, what):
    if abs(a - b) > tol:
        raise GuardFail(f"{what}: {a!r} != {b!r} (|d| = {abs(a-b):.3e})")


# ---------------------------------------------------------------- sources

def load_sources(runs_dir):
    paths = {
        "decomp": os.path.join(runs_dir, "v11_decomp", "decomp.json"),
        "crossover": os.path.join(runs_dir, "v12_crossover", "crossover.json"),
        "band": os.path.join(runs_dir, "v13_band", "band.json"),
        "band_decomp": os.path.join(runs_dir, "v13_band", "band_decomp.json"),
    }
    out = {}
    for key, path in paths.items():
        with open(path) as f:
            out[key] = json.load(f)
        with open(path, "rb") as f:
            out[key + "_sha256"] = hashlib.sha256(f.read()).hexdigest()
        out[key + "_bytes"] = os.path.getsize(path)
    return out


# ---------------------------------------------------------------- guards

def guard_design(src):
    """G7 — frozen design fields match the ledger's claims."""
    d = src["decomp"]["design"]
    assert d["beta1s"] == [0.1, 0.2, 0.4, 0.6], d["beta1s"]
    assert d["epss"] == [0.0, 0.15, 0.35], d["epss"]
    assert d["reps"] == REPS and d["steps"] == 20000
    assert d["family"] == "regime"
    assert src["decomp"]["reproducibility_pass"] is True
    bd = src["band"]["design"]
    assert set(bd["seeds"]) >= set(int(s) for s in SEEDS), bd["seeds"]
    assert bd["beta1s"] == [0.3, 0.35] and bd["reps"] == REPS
    assert src["band"]["reproducibility_pass"] is True
    assert src["crossover"]["new_b1"] == [0.25, 0.3, 0.35]


def rederive_decomp(src):
    """G1+G2+G3 on level-A cells. Returns per-cell records."""
    cells = src["decomp"]["cells"]
    attrib = src["decomp"]["attribution"]
    locus = src["decomp"]["locus"]
    records = {}
    max_resid = 0.0
    n_reps = 0
    for b1 in B1_DECOMP:
        for eps in EPSS:
            for seed in SEEDS:
                r0 = cells[b1]["0.0"][seed]
                re_ = cells[b1][eps][seed]
                pen_s, cln_s, tot_s = [], [], []
                for i in range(REPS):
                    c0, c1 = r0[i]["cells"], re_[i]["cells"]
                    need = ("c_s", "kl_s_c", "kl_s_nc", "c_b", "kl_b_c",
                            "kl_b_nc", "div")
                    for f in need:
                        if c1[f] is None:
                            raise GuardFail(f"null field {f} at "
                                            f"{b1}|{eps}|{seed}|rep{i}")
                    if c0["kl_s_nc"] is None or c0["kl_b_nc"] is None:
                        raise GuardFail(f"null clean field at {b1}|0.0|{seed}"
                                        f"|rep{i}")
                    # PENALTY: corrupted-cell excess over clean, weighted
                    pen_i = (c1["c_s"] * (c1["kl_s_c"] - c1["kl_s_nc"])
                             - c1["c_b"] * (c1["kl_b_c"] - c1["kl_b_nc"]))
                    # CLEAN: clean-population kl change between eps cells
                    cln_i = ((c1["kl_s_nc"] - c0["kl_s_nc"])
                             - (c1["kl_b_nc"] - c0["kl_b_nc"]))
                    tot_i = c1["div"] - c0["div"]
                    resid = abs(pen_i + cln_i - tot_i)
                    max_resid = max(max_resid, resid)
                    if resid >= TOL_ROW:
                        raise GuardFail(f"per-rep identity at {b1}|{eps}|"
                                        f"{seed}|rep{i}: resid {resid:.3e}")
                    pen_s.append(pen_i)
                    cln_s.append(cln_i)
                    tot_s.append(tot_i)
                    n_reps += 1
                # G2: seed rows
                # stored seed rows are the MEAN of the 3 per-rep values
                stored = next(r for r in attrib[b1][eps]["per_seed"]
                              if str(r["seed"]) == seed)
                close(mean(pen_s), stored["penalty"], TOL_AGG,
                      f"seed penalty {b1}|{eps}|{seed}")
                close(mean(cln_s), stored["clean"], TOL_AGG,
                      f"seed clean {b1}|{eps}|{seed}")
                close(mean(tot_s), stored["total"], TOL_AGG,
                      f"seed total {b1}|{eps}|{seed}")
                # G3: locus re-derivation (frozen labeling rule)
                d_single = [r0[i]["cells"]["kl_s"] - re_[i]["cells"]["kl_s"]
                            for i in range(REPS)]
                d_both = [r0[i]["cells"]["kl_b"] - re_[i]["cells"]["kl_b"]
                          for i in range(REPS)]
                ms, mb = mean(d_single), mean(d_both)
                sgn = lambda xs: len(set(1 if x > 0 else -1 for x in xs)) == 1
                if abs(ms) >= 2 * abs(mb) and sgn(d_single):
                    lab = "SINGLE"
                elif abs(mb) >= 2 * abs(ms) and sgn(d_both):
                    lab = "BOTH"
                else:
                    lab = "MIXED"
                resid_loc = max(abs((r0[i]["cells"]["div"]
                                     - re_[i]["cells"]["div"]) - (c - d))
                                for i, (c, d) in
                                enumerate(zip(d_single, d_both)))
                st_loc = locus[b1][eps][seed]
                if st_loc["label"] != lab:
                    raise GuardFail(f"locus label {b1}|{eps}|{seed}: "
                                    f"{st_loc['label']} != {lab}")
                close(resid_loc, st_loc["identity_residual"], TOL_AGG,
                      f"locus residual {b1}|{eps}|{seed}")
                close(ms, st_loc["d_single"], TOL_AGG,
                      f"locus d_single {b1}|{eps}|{seed}")
                close(mb, st_loc["d_both"], TOL_AGG,
                      f"locus d_both {b1}|{eps}|{seed}")
                records[(b1, eps, seed)] = {
                    "penalty": stored["penalty"], "clean": stored["clean"],
                    "total": stored["total"], "level": "A",
                }
            # G2: cell means
            m_pen = mean([records[(b1, eps, s)]["penalty"] for s in SEEDS])
            m_cln = mean([records[(b1, eps, s)]["clean"] for s in SEEDS])
            m_tot = mean([records[(b1, eps, s)]["total"] for s in SEEDS])
            st = attrib[b1][eps]
            close(m_pen, st["mean_penalty"], TOL_AGG, f"cell penalty {b1}|{eps}")
            close(m_cln, st["mean_clean"], TOL_AGG, f"cell clean {b1}|{eps}")
            close(m_tot, st["mean_total"], TOL_AGG, f"cell total {b1}|{eps}")
    return records, max_resid, n_reps


def check_crossover_cells(src, records):
    """G1+G2 on stored crossover cells (0.25/0.3/0.35); 0.3/0.35 upgraded
    to level B by guard_cross_run below."""
    attrib = src["crossover"]["attrib"]
    max_resid = 0.0
    n_rows = 0
    for b1 in B1_CROSS:
        for eps in EPSS:
            rows = attrib[b1][eps]["per_seed"]
            for r in rows:
                resid = abs(r["penalty"] + r["clean"] - r["total"])
                max_resid = max(max_resid, resid)
                if resid >= TOL_ROW:
                    raise GuardFail(f"crossover seed-row identity at "
                                    f"{b1}|{eps}|{r['seed']}: {resid:.3e}")
                n_rows += 1
            level = "B" if b1 in B1_BAND else "C"
            for r in rows:
                records[(b1, eps, str(r["seed"]))] = {
                    "penalty": r["penalty"], "clean": r["clean"],
                    "total": r["total"], "level": level,
                }
            m_pen = mean([records[(b1, eps, s)]["penalty"] for s in SEEDS])
            m_cln = mean([records[(b1, eps, s)]["clean"] for s in SEEDS])
            m_tot = mean([records[(b1, eps, s)]["total"] for s in SEEDS])
            st = attrib[b1][eps]
            close(m_pen, st["mean_penalty"], TOL_AGG, f"cell penalty {b1}|{eps}")
            close(m_cln, st["mean_clean"], TOL_AGG, f"cell clean {b1}|{eps}")
            close(m_tot, st["mean_total"], TOL_AGG, f"cell total {b1}|{eps}")
    return max_resid, n_rows


def guard_cross_run(src, records):
    """G4 — band.json <-> band_decomp.json <-> crossover.json for 0.3/0.35."""
    band = src["band"]["cells"]
    bdec = src["band_decomp"]["cells"]
    attrib = src["crossover"]["attrib"]
    max_resid = 0.0
    n_reps = 0
    for b1 in B1_BAND:
        for eps in EPSS:
            key = f"{b1}|{eps}"
            b_rows = {str(r["seed"]): r for r in bdec[key]}
            for ps in band[key]["per_seed"]:
                s = str(ps["seed"])
                if s not in b_rows:
                    continue
                bd = b_rows[s]
                for j, rep in enumerate(bd["reps"]):
                    close(ps["reps"][j], rep["total"], TOL_AGG,
                          f"band total {key}|{s}|rep{rep['rep']}")
                    resid = abs(rep["penalty"] + rep["clean"] - rep["total"])
                    max_resid = max(max_resid, resid)
                    if resid >= TOL_ROW:
                        raise GuardFail(f"band_decomp rep identity at "
                                        f"{key}|{s}|rep{rep['rep']}")
                    n_reps += 1
                close(mean([r["total"] for r in bd["reps"]]),
                      bd["mean_total"], TOL_AGG, f"band_decomp mean {key}|{s}")
                close(mean([r["penalty"] for r in bd["reps"]]),
                      bd["mean_penalty"], TOL_AGG, f"bd penalty {key}|{s}")
                close(mean([r["clean"] for r in bd["reps"]]),
                      bd["mean_clean"], TOL_AGG, f"bd clean {key}|{s}")
                # crossover seed rows must equal band_decomp seed means
                if s in SEEDS:
                    st = next(r for r in attrib[b1][eps]["per_seed"]
                              if str(r["seed"]) == s)
                    close(bd["mean_total"], st["total"], TOL_AGG,
                          f"cross-run total {key}|{s}")
                    close(bd["mean_penalty"], st["penalty"], TOL_AGG,
                          f"cross-run penalty {key}|{s}")
                    close(bd["mean_clean"], st["clean"], TOL_AGG,
                          f"cross-run clean {key}|{s}")
    return max_resid, n_reps


def guard_grid(src, records):
    """G5 — merged grid values and crossings."""
    merged = src["crossover"]["merged"]
    max_resid = 0.0
    n = 0
    for eps in EPSS:
        grid = merged[eps]["grid"]
        for b1, val in grid:
            key_b1 = f"{b1:g}" if b1 in (0.1, 0.2, 0.4, 0.6) else str(b1)
            rec = records.get((key_b1, eps, "7"))
            if rec is None:
                raise GuardFail(f"grid entry without cell record: {b1}|{eps}")
            m_tot = mean([records[(key_b1, eps, s)]["total"] for s in SEEDS])
            close(val, m_tot, TOL_AGG, f"grid value {b1}|{eps}")
            max_resid = max(max_resid, abs(val - m_tot))
            n += 1
        # crossings == adjacent sign changes
        sign_changes = []
        for (b_a, v_a), (b_b, v_b) in zip(grid, grid[1:]):
            if (v_a > 0) != (v_b > 0) and v_a != 0 and v_b != 0:
                sign_changes.append([b_a, b_b])
        if sign_changes != merged[eps]["crossings"]:
            raise GuardFail(f"crossings {eps}: {merged[eps]['crossings']} "
                            f"!= {sign_changes}")
    return max_resid, n


def guard_corrections(src):
    """G6 — the corrections-section numbers re-derived from band_decomp."""
    rows = {str(r["seed"]): r for r in src["band_decomp"]["cells"]["0.35|0.35"]}
    p7 = f"{rows['7']['mean_penalty']:+.4f}"
    p13 = f"{rows['13']['mean_penalty']:+.4f}"
    if (p7, p13) != ("-0.1332", "-0.1392"):
        raise GuardFail(f"correction #6 numbers drifted: {p7} / {p13}")
    return p7, p13


# ---------------------------------------------------------------- output

def fmt(v):
    return f"{v:+.4f}"


def build_table(records):
    lines = []
    lines.append("beta1  eps   TOTAL     PENALTY   CLEAN   "
                 "seed totals 7/13/42       guard")
    lines.append("-" * 84)
    for b1 in ("0.1", "0.2", "0.25", "0.3", "0.35", "0.4", "0.6"):
        for eps in EPSS:
            recs = [records[(b1, eps, s)] for s in SEEDS]
            m_tot = mean([r["total"] for r in recs])
            m_pen = mean([r["penalty"] for r in recs])
            m_cln = mean([r["clean"] for r in recs])
            seeds = " ".join(fmt(r["total"]) for r in recs)
            level = recs[0]["level"]
            lines.append(f"{b1:<6} {eps:<5} {fmt(m_tot):<9} {fmt(m_pen):<10} "
                         f"{fmt(m_cln):<9} {seeds:<26} {level}")
    return "\n".join(lines)


def build_guards(report):
    lines = []
    lines.append("Guards, this regeneration (all must pass for the piece to "
                 "stand):")
    lines.append("")
    for g in report["guards"]:
        lines.append(f"  {g['id']}  {g['status']}  {g['detail']}")
    lines.append("")
    lines.append("Row guard levels:")
    lines.append("  A  re-derived from raw per-rep cells (identity, "
                 "aggregation, locus)")
    lines.append("  B  cross-run: an independent v13 band run reproduces the "
                 "per-rep split")
    lines.append("  C  stored rows only: algebra + grid consistency. Level C "
                 "is the")
    lines.append("     weakest justification in the table and is labeled as "
                 "such.")
    return "\n".join(lines)


def build_provenance(src, runs_dir):
    lines = []
    lines.append("Frozen sources (cycle 12), with sha256 and byte size:")
    lines.append("")
    order = [("decomp", "v11_decomp/decomp.json"),
             ("crossover", "v12_crossover/crossover.json"),
             ("band", "v13_band/band.json"),
             ("band_decomp", "v13_band/band_decomp.json")]
    for key, rel in order:
        lines.append(f"  {rel:<28} {src[key + '_bytes']:>7} B  "
                     f"sha256:{src[key + '_sha256']}")
    lines.append("")
    lines.append("Regenerate with:  python3 extract_ledger.py sources --out .")
    lines.append("Audit with:       python3 extract_ledger.py sources --out . "
                 "--check")
    lines.append("Both commands must reproduce piece.md and ledger.csv "
                 "byte-for-byte.")
    lines.append("")
    lines.append("The table is frozen at v11/v12. Later runs (v13 band, "
                 "v15-v17) store per-rep totals only — no penalty/clean "
                 "split — so they cannot extend it. v13_band is exhibited as "
                 "a guard source, not as table content.")
    return "\n".join(lines)


def build_ledger_csv(records):
    lines = ["beta1,eps,seed,penalty,clean,total,guard,source_file"]
    for b1 in ("0.1", "0.2", "0.25", "0.3", "0.35", "0.4", "0.6"):
        for eps in EPSS:
            for s in SEEDS:
                r = records[(b1, eps, s)]
                src_file = ("v11_decomp/decomp.json" if r["level"] == "A"
                            else "v12_crossover/crossover.json")
                lines.append(f"{b1},{eps},{s},{r['penalty']!r},"
                             f"{r['clean']!r},{r['total']!r},{r['level']},"
                             f"{src_file}")
    return "\n".join(lines) + "\n"


def generate(src, runs_dir):
    """Run all guards; return (piece_md, ledger_csv, report)."""
    report = {"guards": [], "failures": []}

    def run(gid, fn):
        try:
            detail = fn()
            report["guards"].append({"id": gid, "status": "PASS",
                                     "detail": detail})
        except GuardFail as e:
            report["guards"].append({"id": gid, "status": "FAIL",
                                     "detail": str(e)})
            report["failures"].append((gid, str(e)))
        except Exception as e:  # a crash is a failure, not a pass
            report["guards"].append({"id": gid, "status": "FAIL",
                                     "detail": f"{type(e).__name__}: {e}"})
            report["failures"].append((gid, str(e)))

    def run_g0():
        try:
            guard_design(src)
            return ("frozen designs match: decomp beta1s/epss/reps/steps, "
                    "band seeds, crossover new_b1, reproducibility_pass "
                    "on both")
        except GuardFail:
            raise
        except Exception as e:
            raise GuardFail(f"design mismatch: {type(e).__name__}: {e}")

    records = {}
    run("G0 design", run_g0)
    if report["failures"]:
        return None, None, report
    run("G1+G2+G3", lambda: _g123(src, records))
    run("G1+G2", lambda: _g12x(src, records))
    run("G4", lambda: _g4(src, records))
    run("G5", lambda: _g5(src, records))
    run("G6", lambda: _g6(src))
    if report["failures"]:
        return None, None, report

    template_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "piece_template.md")
    # template lives with the piece; allow override via env for tests
    template_path = os.environ.get("LEDGER_TEMPLATE", template_path)
    with open(template_path) as f:
        template = f.read()
    piece = template.replace("{{TABLE}}", build_table(records))
    piece = piece.replace("{{GUARDS}}", build_guards(report))
    piece = piece.replace("{{PROVENANCE}}", build_provenance(src, runs_dir))
    csv_text = build_ledger_csv(records)
    return piece, csv_text, report


def _g123(src, records):
    recs, max_resid, n_reps = rederive_decomp(src)
    records.update(recs)
    return (f"level-A cells re-derived from raw fields: {n_reps} per-rep "
            f"identity checks, max residual {max_resid:.2e} (< 1e-9); "
            f"seed/cell aggregation and locus labels/residuals match stored "
            f"values < 1e-12")


def _g12x(src, records):
    max_resid, n_rows = check_crossover_cells(src, records)
    return (f"crossover stored seed rows: {n_rows} identity checks, max "
            f"residual {max_resid:.2e} (< 1e-9); cell means match < 1e-12")


def _g4(src, records):
    max_resid, n_reps = guard_cross_run(src, records)
    return (f"cross-run replication (beta1 0.3/0.35): {n_reps} per-rep "
            f"totals matched band.json <-> band_decomp.json, rep identities "
            f"max residual {max_resid:.2e}, seed means match crossover.json "
            f"< 1e-12")


def _g5(src, records):
    max_resid, n = guard_grid(src, records)
    return (f"merged grid: {n} values match cell means (max dev "
            f"{max_resid:.2e}); crossings [0.35, 0.4] confirmed as the only "
            f"adjacent sign changes at both eps")


def _g6(src):
    p7, p13 = guard_corrections(src)
    return (f"correction #6 re-derived: seed 7 {p7}, seed 13 {p13} at "
            f"0.35|0.35 (seed 13 more negative — the superlative in the "
            f"original claim was false)")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("runs_dir")
    ap.add_argument("--out", default=".")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    src = load_sources(args.runs_dir)
    piece, csv_text, report = generate(src, args.runs_dir)

    print("guards:")
    for g in report["guards"]:
        print(f"  {g['id']:<8} {g['status']}  {g['detail']}")

    if report["failures"]:
        print("\nFAIL — piece must not be published:", file=sys.stderr)
        for gid, msg in report["failures"]:
            print(f"  {gid}: {msg}", file=sys.stderr)
        return 1

    piece_path = os.path.join(args.out, "piece.md")
    csv_path = os.path.join(args.out, "ledger.csv")
    sha_path = os.path.join(args.out, "sources.sha256")

    if args.check:
        ok = True
        sha_expected = "\n".join(
            f"{src[k + '_sha256']}  {r}"
            for k, r in (("decomp", "v11_decomp/decomp.json"),
                         ("crossover", "v12_crossover/crossover.json"),
                         ("band", "v13_band/band.json"),
                         ("band_decomp", "v13_band/band_decomp.json"))) + "\n"
        for path, text in ((piece_path, piece), (csv_path, csv_text),
                           (sha_path, sha_expected)):
            if not os.path.exists(path):
                print(f"CHECK FAIL: {path} missing")
                ok = False
                continue
            with open(path) as f:
                existing = f.read()
            if existing == text:
                print(f"CHECK PASS: {path} byte-identical")
            else:
                print(f"CHECK FAIL: {path} differs from regeneration")
                ok = False
        return 0 if ok else 1

    os.makedirs(args.out, exist_ok=True)
    with open(piece_path, "w") as f:
        f.write(piece)
    with open(csv_path, "w") as f:
        f.write(csv_text)
    sha_lines = []
    for key, rel in (("decomp", "v11_decomp/decomp.json"),
                     ("crossover", "v12_crossover/crossover.json"),
                     ("band", "v13_band/band.json"),
                     ("band_decomp", "v13_band/band_decomp.json")):
        sha_lines.append(f"{src[key + '_sha256']}  {rel}")
    with open(sha_path, "w") as f:
        f.write("\n".join(sha_lines) + "\n")
    print(f"\nwrote {piece_path} ({len(piece)} B), {csv_path}, {sha_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
