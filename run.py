"""Workshop 3 evaluation scenarios. Usage: python run.py path/to/heart.csv outdir [--seeds N] [--repeats R]

Defaults are the full design (200 seeds, 20 repeats of 5-fold). Initial runs use --seeds 30 --repeats 6.
"""
import argparse, json, warnings
import numpy as np, pandas as pd
from tqdm import tqdm
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import (RepeatedStratifiedKFold, StratifiedKFold,
                                     cross_val_predict, train_test_split)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = ["Age", "RestingBP", "Cholesterol", "FastingBS", "MaxHR", "Oldpeak"]
CAT = ["Sex", "ChestPainType", "RestingECG", "ExerciseAngina", "ST_Slope"]
RATIOS = [1, 2, 5, 10, 20]


def models():
    return {
        "logreg": LogisticRegression(C=1.0, max_iter=5000),
        "rf": RandomForestClassifier(n_estimators=500, min_samples_leaf=5, random_state=0, n_jobs=-1),
        "hgb": HistGradientBoostingClassifier(learning_rate=0.05, max_iter=150, min_samples_leaf=20,
                                              early_stopping=False, random_state=0),
    }


def pipe(est):
    num = Pipeline([("i", SimpleImputer(strategy="median")), ("s", StandardScaler())])
    pre = ColumnTransformer([("n", num, NUM), ("c", OneHotEncoder(handle_unknown="ignore"), CAT)])
    return Pipeline([("pre", pre), ("m", est)])


def prep(d, arm):
    x = d[NUM + CAT].copy()
    if arm == "clean":
        for c in ["Cholesterol", "RestingBP"]:
            x[c] = x[c].replace(0, np.nan)
    return x


def metrics(y, p, t=0.5):
    h = p >= t
    return dict(acc=(h == y).mean(), auc=roc_auc_score(y, p), recall=h[y == 1].mean(),
                spec=(~h[y == 0]).mean(), brier=brier_score_loss(y, p), obs_minus_pred=y.mean() - p.mean())


def cost(y, h, r):
    return (r * ((y == 1) & ~h).sum() + ((y == 0) & h).sum()) / len(y)


def best_threshold(y, p, r):
    grid = np.linspace(0.01, 0.99, 99)
    return grid[np.argmin([cost(y, p >= t, r) for t in grid])]


def main(path, out, seeds=200, repeats=20):
    with open(f"{out}/config.json", "w") as f:
        json.dump({"seeds": seeds, "repeats": repeats}, f)
    d = pd.read_csv(path)
    y = d.HeartDisease.to_numpy()
    X = {a: prep(d, a) for a in ["clean", "raw"]}
    idx = np.arange(len(d))

    s1, s3 = [], []
    for seed in tqdm(range(seeds), desc="S1+S3 seeds", unit="seed"):
        tr, te = train_test_split(idx, test_size=0.2, stratify=y, random_state=seed)
        for name, est in models().items():
            for arm in ["clean", "raw"]:
                m = pipe(est).fit(X[arm].iloc[tr], y[tr])
                p = m.predict_proba(X[arm].iloc[te])[:, 1]
                row = dict(seed=seed, model=name, arm=arm, **metrics(y[te], p))
                for sex in "FM":
                    k = (d.Sex.to_numpy()[te] == sex) & (y[te] == 1)
                    row[f"recall_{sex}"] = (p[k] >= 0.5).mean()
                    row[f"npos_{sex}"] = k.sum()
                s1.append(row)
                if arm != "clean":
                    continue
                oof = cross_val_predict(pipe(est), X[arm].iloc[tr], y[tr], method="predict_proba",
                                        cv=StratifiedKFold(5, shuffle=True, random_state=seed))[:, 1]
                for r in RATIOS:
                    for rule, t in [("0.5", 0.5), ("theory", 1 / (1 + r)), ("tuned", best_threshold(y[tr], oof, r))]:
                        h = p >= t
                        fnr, fpr = (~h[y[te] == 1]).mean(), h[y[te] == 0].mean()
                        s3.append(dict(seed=seed, model=name, r=r, rule=rule, t=t, cost=cost(y[te], h, r),
                                       acc=(h == y[te]).mean(), fnr=fnr, fpr=fpr,
                                       cost10=0.1 * r * fnr + 0.9 * fpr))
        for r in RATIOS:
            h = np.ones(len(te), bool)
            s3.append(dict(seed=seed, model="all_pos", r=r, rule="all_pos", t=0, cost=cost(y[te], h, r),
                           acc=y[te].mean(), fnr=0.0, fpr=1.0, cost10=0.9))

    s2 = []
    old = (d.Age >= 55).to_numpy()
    bar = tqdm(total=2 * 5 * repeats, desc="S2 age folds", unit="fold")
    for target, mask in [(">=55", old), ("<55", ~old)]:
        tgt, other = idx[mask], idx[~mask]
        cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=repeats, random_state=0)
        for fold, (a, b) in enumerate(cv.split(tgt, y[tgt])):
            rng = np.random.default_rng(fold)
            te, within = tgt[b], tgt[a]
            n = min(len(within), len(other))
            sources = {"within": rng.choice(within, n, replace=False),
                       "shifted": rng.choice(other, n, replace=False),
                       "mixed": rng.choice(np.setdiff1d(idx, te), n, replace=False)}
            for src, tr in sources.items():
                for name, est in models().items():
                    p = pipe(est).fit(X["clean"].iloc[tr], y[tr]).predict_proba(X["clean"].iloc[te])[:, 1]
                    s2.append(dict(target=target, source=src, model=name, fold=fold, n_train=n,
                                   **metrics(y[te], p)))
            bar.update()
    bar.close()

    naive = []
    for label, trm in [("train<55,test>=55", ~old), ("train>=55,test<55", old)]:
        for name, est in models().items():
            p = pipe(est).fit(X["clean"][trm], y[trm]).predict_proba(X["clean"][~trm])[:, 1]
            naive.append(dict(split=label, model=name, **metrics(y[~trm], p)))

    s4 = []
    bounds = {"A": (0, 293), "B": (293, 416), "C": (416, 616), "D": (616, 918)}
    for block, (lo, hi) in tqdm(bounds.items(), desc="S4 blocks", unit="block"):
        te, tr = idx[lo:hi], np.r_[idx[:lo], idx[hi:]]
        for arm in ["clean", "raw"]:
            for name, est in models().items():
                p = pipe(est).fit(X[arm].iloc[tr], y[tr]).predict_proba(X[arm].iloc[te])[:, 1]
                s4.append(dict(block=block, arm=arm, model=name, n=len(te), prev=y[te].mean(), **metrics(y[te], p)))

    s1, s2, s3, s4, naive = map(pd.DataFrame, (s1, s2, s3, s4, naive))
    for n, t in [("s1", s1), ("s2", s2), ("s3", s3), ("s4", s4), ("s2_naive", naive)]:
        t.to_csv(f"{out}/{n}.csv", index=False, float_format="%.4f")

    pd.set_option("display.width", 200)
    c = s1[s1.arm == "clean"]
    print("\nS1 mean", c.groupby("model")[["acc", "auc", "recall", "spec", "recall_F", "recall_M", "npos_F"]].mean().round(3))
    print("S1 acc 2.5/97.5", c.groupby("model").acc.quantile([0.025, 0.975]).unstack().round(3))
    for col in ["acc", "auc"]:
        w = c.pivot(index="seed", columns="model", values=col)
        win = w.eq(w.max(axis=1), axis=0)
        print("S1 win share (ties split)", col, win.div(win.sum(axis=1), axis=0).mean().round(3).to_dict())
    print("recall_F 2.5/97.5", c.groupby("model").recall_F.quantile([0.025, 0.975]).unstack().round(3))
    print("S1 arms", s1.groupby(["arm", "model"])[["acc", "auc"]].mean().round(4))
    print("\nS2", s2.groupby(["target", "model", "source"])[["n_train", "acc", "auc", "recall", "spec", "brier", "obs_minus_pred"]].mean().round(3).to_string())
    print("S2 naive", naive.round(3).to_string(index=False))
    g = s3.groupby(["r", "model", "rule"])[["cost", "acc", "fnr", "fpr", "t", "cost10"]].mean().round(3)
    print("\nS3", g.to_string())
    for r in RATIOS:
        w = s3[(s3.r == r) & (s3.rule == "tuned")].pivot(index="seed", columns="model", values="cost")
        base = s3[(s3.r == r) & (s3.model == "all_pos")].set_index("seed").cost
        print("r", r, "share of seeds beating all-positive", w.lt(base, axis=0).mean().round(3).to_dict())
    print("\nS4", s4.round(3).to_string(index=False))
    print("S4 mean", s4.groupby(["arm", "model"])[["acc", "auc", "recall", "spec"]].mean().round(4))


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=UserWarning)
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("out")
    ap.add_argument("--seeds", type=int, default=200)
    ap.add_argument("--repeats", type=int, default=20)
    a = ap.parse_args()
    main(a.path, a.out, a.seeds, a.repeats)
