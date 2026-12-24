"""How well do shape and the seasons tell evergreens and species apart? Trains on inventory trees, reports, saves models.
Folds are 200 m blocks of ground, so neighbours of a test tree (same picture, same Sentinel pixel) are never in its training set."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ[v] = "4"
import pickle, glob, numpy as np, collections
from sklearn.ensemble import HistGradientBoostingClassifier as GB, RandomForestClassifier as RF
from sklearn.model_selection import GroupKFold
from sklearn.metrics import confusion_matrix, roc_auc_score
from cfg import *
from species import key, EVER, KEYS
from c4a_learn_feats import feats, NAMES
def cv(mk, X, y, g, proba=False):
    o = None
    for a, b in GroupKFold(5).split(X, y, g):
        m = mk().fit(X[a], y[a]); p = m.predict_proba(X[b])
        if o is None: o = np.zeros((len(y), p.shape[1])); cl = m.classes_
        o[b] = p
    return o, cl
if __name__ == "__main__":
    R = [r for f in sorted(glob.glob(f"{OUT}/crown/*.pkl")) for r in pickle.load(open(f, "rb")) if not r.get("unseen")]
    X = np.array([feats(r) for r in R], "f4"); assert X.shape[1] == len(NAMES), (X.shape, len(NAMES))
    lab = [key(r["inv"]["bot"], r["inv"]["com"]) if r["inv"] else None for r in R]; I = np.array([l is not None for l in lab]) & (X[:, 0] > 2.5)
    ye = np.array([l[0] in EVER and l[1] != "ginkgo_c" for l, i in zip(lab, I) if i]); yk = np.array([l[1] if l[1] == "ginkgo_c" else l[0] for l, i in zip(lab, I) if i]); XI = X[I]; P = np.array([[r["x"], r["y"]] for r, i in zip(R, I) if i]); g = (P[:, 0]//200*1000+P[:, 1]//200).astype(int)
    print(X.shape, "labelled", I.sum(), "evergreen", ye.sum())
    big = XI[:, 0] > 6; au = []
    for i, n in enumerate(NAMES): k = np.isfinite(XI[:, i]) & big; a = roc_auc_score(ye[k], XI[k, i]); au.append((max(a, 1-a), n))
    print("best single clues for evergreen, trees above 6 m (0.5 = useless, 1 = perfect):", ", ".join(f"{n} {a:.2f}" for a, n in sorted(au)[::-1][:16]))
    mk = lambda: GB(max_iter=300, learning_rate=.05, l2_regularization=2.0, max_leaf_nodes=20, min_samples_leaf=25); p, _ = cv(mk, XI, ye, g); p = p[:, 1]
    for t in (.5, .35, .25): q = p > t; print("evergreen, threshold %.2f: accuracy %.3f, found %.2f of the real ones, %.2f of the calls right | above 6 m: %.3f %.2f %.2f" % (t, (q == ye).mean(), q[ye].mean(), ye[q].mean(), (q == ye)[big].mean(), q[ye & big].mean(), ye[q & big].mean()))
    print("AUC %.3f, above 6 m %.3f" % (roc_auc_score(ye, p), roc_auc_score(ye[big], p[big])))
    mk2 = lambda: RF(n_estimators=300, min_samples_leaf=2, max_features=.25, class_weight="balanced_subsample", n_jobs=8, random_state=3); q, cl = cv(mk2, XI, yk, g); w = cl[q.argmax(1)]; K = sorted(set(yk)); M = confusion_matrix(yk, w, labels=K)
    print("species accuracy", (w == yk).mean().round(3), "in the top three", np.mean([yk[i] in cl[np.argsort(-q[i])[:3]] for i in range(len(yk))]).round(3)); print("recall", {k: round(M[i, i]/max(M[i].sum(), 1), 2) for i, k in enumerate(K)})
    np.savez_compressed(f"{OUT}/cv.npz", p=p, ye=ye, xy=P, h=XI[:, 0]); pickle.dump(dict(ce=mk().fit(XI, ye), ck=mk2().fit(XI, yk)), open(f"{OUT}/models.pkl", "wb")); print("C4A_DONE")
