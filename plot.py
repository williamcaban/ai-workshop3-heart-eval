"""Figures and hypothesis checks. Usage: python plot.py rundir figdir"""
import argparse, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd

MODELS = ["logreg", "rf", "hgb"]
NAMES = {"logreg": "Logistic regression", "rf": "Random forest", "hgb": "Gradient boosting"}
COL = {"logreg": "#2a78d6", "rf": "#008300", "hgb": "#e87ba4"}
MARK = {"logreg": "o", "rf": "s", "hgb": "^"}
GREY, INK = "#8a8984", "#0b0b0b"
plt.rcParams.update({"figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "font.size": 10,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e6e5e0", "grid.linewidth": 0.8, "axes.axisbelow": True,
                     "text.color": INK, "legend.frameon": False, "axes.titlesize": 10.5})


def dots(ax, x, values, m, label=None):
    """Mean with the central 95% range of the resamples."""
    mean, lo, hi = values.mean(), values.quantile(0.025), values.quantile(0.975)
    ax.errorbar(x, mean, [[mean - lo], [hi - mean]], fmt=MARK[m], color=COL[m], ms=8,
                lw=2, capsize=3, label=label)


def finish(fig, title, note, path, handles_ax):
    h, l = handles_ax.get_legend_handles_labels()
    fig.suptitle(title, x=0.01, ha="left", fontsize=12.5, fontweight="bold")
    fig.legend(h, l, loc="lower center", ncol=len(l), bbox_to_anchor=(0.5, 0.045))
    fig.text(0.01, 0.012, note, fontsize=8.5, color="#52514e")
    fig.tight_layout(rect=(0, 0.1, 1, 0.94))
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main(run, out):
    cfg = json.load(open(f"{run}/config.json"))
    s1, s2, s3, s4 = (pd.read_csv(f"{run}/{n}.csv") for n in ["s1", "s2", "s3", "s4"])
    c = s1[s1.arm == "clean"]
    n = f"{cfg['seeds']} seeds"
    base_acc = s3[s3.model == "all_pos"].acc.mean()

    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4.6))
    rng = np.random.default_rng(0)
    for i, m in enumerate(MODELS):
        v = c[c.model == m].acc
        a.scatter(i + rng.uniform(-0.15, 0.15, len(v)), v, s=22, color=COL[m], marker=MARK[m], alpha=0.65, label=NAMES[m])
        a.hlines(v.mean(), i - 0.28, i + 0.28, color=INK, lw=2)
        for j, sex in enumerate(["F", "M"]):
            dots(b, j + (i - 1) * 0.18, c[c.model == m][f"recall_{sex}"], m)
    a.set_xticks(range(3), ["LogReg", "Forest", "Boosting"])
    a.set_title(f"Accuracy, one dot per split (bar = mean)\nEveryone-positive baseline: {base_acc:.2f} (below axis)")
    b.set_xticks([0, 1], [f"Women (~{c.npos_F.mean():.0f} positives per test)", f"Men (~{c.npos_M.mean():.0f})"])
    b.set_ylim(0, 1.05)
    b.set_title("Recall by sex (mean, 95% of splits)")
    finish(fig, "Scenario 1: one accuracy figure depends on the split and hides a sex gap",
           f"Random stratified 80/20, threshold 0.5, {n}. Ranges are resampling spread, not confidence intervals.",
           f"{out}/s1_standard.png", a)

    src = ["within", "shifted", "mixed"]
    fig, axes = plt.subplots(2, 2, figsize=(10, 6.8), sharex=True, sharey="col")
    for r, target in enumerate([">=55", "<55"]):
        for k, (col, lab) in enumerate([("auc", "AUC"), ("obs_minus_pred", "Observed minus predicted risk")]):
            ax = axes[r, k]
            for i, m in enumerate(MODELS):
                for j, s in enumerate(src):
                    v = s2[(s2.target == target) & (s2.model == m) & (s2.source == s)][col]
                    dots(ax, j + (i - 1) * 0.18, v, m, NAMES[m] if j == 0 else None)
            ax.set_title(f"Test patients aged {target}: {lab}")
            ax.set_xticks(range(3), ["Same age group", "Other age group", "Mixed ages"])
            if k:
                ax.axhline(0, color=GREY, lw=1.2)
    finish(fig, "Scenario 2: ranking holds across age groups, risk estimates shift",
           f"Same test patients, equal training size, {cfg['repeats']} x 5 folds. Mean and 95% of folds. Above zero = risk underestimated.",
           f"{out}/s2_age_shift.png", axes[0, 0])

    rules = [("0.5", "Fixed threshold 0.5"), ("theory", "Theoretical 1/(1+r)"), ("tuned", "Tuned on training folds")]
    ratios = sorted(s3.r.unique())
    base = s3[s3.model == "all_pos"].groupby("r").cost.mean()
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6), sharey=True)
    for ax, (rule, lab) in zip(axes, rules):
        for m in MODELS:
            v = s3[(s3.model == m) & (s3.rule == rule)].groupby("r").cost.mean()
            ax.plot(range(len(ratios)), v[ratios], color=COL[m], marker=MARK[m], lw=2, ms=8, label=NAMES[m])
        ax.plot(range(len(ratios)), base[ratios], color=GREY, ls="--", lw=2, label="Everyone positive")
        ax.set_xticks(range(len(ratios)), [f"{x}:1" for x in ratios])
        ax.set_title(lab)
        ax.set_xlabel("Cost of a miss : false alarm")
    axes[0].set_ylabel("Mean cost per patient (lower is better)")
    axes[0].set_ylim(0)
    finish(fig, "Scenario 3: with unequal costs, the threshold changes the verdict",
           f"Same {n} as Scenario 1. Cost = (r x misses + false alarms) / test patients.",
           f"{out}/s3_cost.png", axes[0])

    blocks = ["A", "B", "C", "D"]
    d = s4[s4.arm == "clean"]
    info = d.drop_duplicates("block").set_index("block")
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for i, m in enumerate(MODELS):
        v = d[d.model == m].set_index("block").loc[blocks]
        x = np.arange(4) + (i - 1) * 0.18
        axes[0].plot(x, v.auc, MARK[m], color=COL[m], ms=9, label=NAMES[m])
        axes[1].plot(x, v.obs_minus_pred, MARK[m], color=COL[m], ms=9)
    ref = c.groupby("model").auc.mean()
    axes[0].axhspan(ref.min(), ref.max(), color=GREY, alpha=0.3, label="Random-split mean AUC")
    axes[1].axhline(0, color=GREY, lw=1.2)
    for ax, t in zip(axes, ["AUC on the held-out block", "Observed minus predicted risk"]):
        ax.set_xticks(range(4), [f"{k}\nn={info.n[k]}\n{info.prev[k]:.0%} pos." for k in blocks])
        ax.set_title(t)
    finish(fig, "Scenario 4: on unseen source blocks, AUC is uneven and lower on average",
           "Train on three blocks, test on the fourth. Blocks are inferred from row order. One fit each: no spread shown.",
           f"{out}/s4_source_shift.png", axes[0])

    print("H1 95% seed range of accuracy", (c.groupby("model").acc.quantile(0.975) - c.groupby("model").acc.quantile(0.025)).round(4).to_dict())
    g = s2[s2.target == ">=55"].groupby(["model", "source"])[["auc", "obs_minus_pred"]].mean()
    for m in MODELS:
        print("H2", m, "AUC loss", round(g.auc[m, "within"] - g.auc[m, "shifted"], 4), "obs-pred", round(g.obs_minus_pred[m, "shifted"], 4))
    r5 = s3[s3.r == 5].groupby(["model", "rule"]).cost.mean()
    at5 = r5.xs("0.5", level="rule")
    print("H3 model gap at 0.5", round(at5.max() - at5.min(), 4), "tuning saves", {m: round(at5[m] - r5[m, "tuned"], 4) for m in MODELS})
    for r in [10, 20]:
        best = s3[(s3.r == r) & (s3.rule == "tuned")].groupby("model").cost.mean().min()
        print("H4 r", r, "best tuned saving vs everyone positive", round(1 - best / base[r], 4))
    a1 = s1.groupby(["arm", "model"]).auc.mean()
    a4 = s4.groupby(["arm", "model"]).auc.mean()
    for m in MODELS:
        print("H5", m, "S1", round(a1["clean", m], 4), "blocks", round(a4["clean", m], 4),
              "raw gain S1", round(a1["raw", m] - a1["clean", m], 4), "blocks", round(a4["raw", m] - a4["clean", m], 4))
    print("H6", c.groupby("model")[["recall_F", "recall_M"]].mean().round(4).to_dict("index"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("out")
    a = ap.parse_args()
    main(a.run, a.out)
