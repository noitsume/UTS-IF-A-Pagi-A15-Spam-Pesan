"""Periksa angka tersimpan tanpa memilih ulang model menggunakan test."""
import hashlib
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import f1_score

from src.data_preprocessing import load_processed_splits, verify_sha256
from src.feature_engineering import normalisasi_leetspeak_terjaga as normalize
from src.feature_selection import rank_features, rank_models
from src.models import ROOT, FINAL, CFG, load_bundle, predict_shared
from src.uts_reference import SRC, bersihkan, check_splits, load_reference
from src.uji_berpasangan import verify, COND, CONF, DATA, OUT as PAIRED, variants

EXP = ROOT / "experiments"
OUT = ROOT / "results"
EVAL = OUT / "evaluation"
NAMES = list(CFG["initial"])


def check_counts(y, pred, record):
    """Hitung langsung dari label. Makro F1 dibandingkan dengan scikit-learn."""
    assert len(y) == record.n == record.tp + record.tn + record.fp + record.fn
    assert np.isin(pred, [0, 1]).all()
    assert ((y == 1) & (pred == 1)).sum() == record.tp
    assert ((y == 0) & (pred == 0)).sum() == record.tn
    assert ((y == 0) & (pred == 1)).sum() == record.fp
    assert ((y == 1) & (pred == 0)).sum() == record.fn
    np.testing.assert_allclose([record.accuracy,record.macro_f1,record.recall_spam],
                               [(y==pred).mean(), f1_score(y,pred,average="macro"),
                                record.tp/(record.tp+record.fn)],rtol=0,atol=1e-12)


def check_identity(frame, expected):
    np.testing.assert_array_equal(frame[["id_baris","label"]], expected[["id_baris","label"]])
    assert frame.id_baris.is_unique


def seleksi():
    if not __debug__:
        raise RuntimeError("Jalankan tanpa flag -O.")
    train, val, test = load_processed_splits()
    d = pd.concat([train,val,test],ignore_index=True)
    assert d.id_baris.is_unique and d.teks.str.casefold().is_unique
    assert d.groupby("kelompok").split.nunique().max() == 1
    normal = d.teks.map(normalize).str.lower()
    assert d.groupby(normal).kelompok.nunique().max() == 1
    original_test = pd.read_csv(ROOT / "data/raw/pembagian_awal.csv").query("split=='test'")
    assert set(original_test.id_baris)==set(test.id_baris)
    ids = list(d.id_baris)
    for file in ["baris_dikeluarkan", "pola_lintas_split_dikeluarkan", "karantina_normalisasi"]:
        ids.extend(pd.read_csv(ROOT / f"data/processed/{file}.csv").id_baris)
    assert sorted(ids)==list(range(67010))
    print("Semua ID mentah terlacak. Tidak ada irisan pola atau teks hasil normalisasi.")

    assert set(NAMES)=={"LinearSVC","LogisticRegression","LightGBM"}
    feats = EXP / "feature_experiments"
    ab = pd.read_csv(feats / "ablation.csv")
    all_pred = pd.read_csv(feats / "predictions.csv")
    for r in ab.itertuples():
        sub = all_pred[all_pred.config==r.config]
        check_identity(sub,val)
        check_counts(val.label.to_numpy(), sub[r.model].to_numpy(), r)
    tuning = EXP / "hyperparameter_tuning"
    best = json.loads((tuning/"best.json").read_text())
    assert rank_features(ab).iloc[0].config==best["config"]
    folds = pd.read_csv(tuning/"fold_ids.csv")
    check_identity(folds, train)
    assert folds.groupby(train.kelompok).fold.nunique().max()==1
    cv = pd.read_csv(tuning/"fold_scores.csv")
    assert len(cv)==27 and set(cv.model)==set(NAMES)
    assert cv.groupby(["model","trial"]).fold.nunique().eq(3).all()
    assert cv.n_fit.add(cv.n_check).eq(len(train)).all()
    details = pd.read_csv(tuning / "fold_metrics.csv")
    assert len(details) == len(cv)
    for idx, r in enumerate(cv.itertuples()):
        subset = folds[folds.fold == r.fold]
        assert len(subset) == r.n_check
        predicted = subset[f"{r.model}_{r.trial}"].to_numpy()
        record = details.iloc[idx]
        assert (record.model, record.params, record.fold) == (r.model, r.params, r.fold)
        check_counts(subset.label.to_numpy(), predicted, record)
        assert abs(record.macro_f1 - r.macro_f1) < 1e-12
    means=cv.groupby(["model","trial","params"],as_index=False).macro_f1.mean()
    means=means.sort_values(["model","macro_f1","trial"],ascending=[True,False,True])
    pd.testing.assert_frame_equal(means.reset_index(drop=True),pd.read_csv(tuning/"grid.csv"))
    assert best["params"]=={r.model:json.loads(r.params) for r in means.drop_duplicates("model").itertuples()}
    comp = EXP / "model_comparison"
    rank = pd.read_csv(comp/"ranking.csv")
    pred = pd.read_csv(comp/"validation_predictions.csv")
    check_identity(pred,val)
    assert set(rank.model)==set(NAMES)
    for r in rank.itertuples():
        check_counts(val.label.to_numpy(),pred[r.model].to_numpy(),r)
    info=json.loads((ROOT/"models/model_config.json").read_text())
    winner=info["model"]
    config=info["config"]
    assert winner==rank_models(rank).iloc[0].model and info["params"]==best["params"][winner]
    assert config==best["config"] and info["train_rows"]==len(train)
    print("Tiga kandidat, 27 fit CV dan keputusan validasi cocok.",winner,config)

    check_splits(train,val,test)
    # Rekonstruksi peringkat tanpa mengasumsikan nama pemenang.
    all_scores = rank_features(ab).rename_axis(columns=None)
    pd.testing.assert_frame_equal(all_scores.reset_index(drop=True),pd.read_csv(feats/"feature_ranking.csv"))
    assert info["params"]==best["params"][winner] and rank.iloc[0].model==winner
    assert (rank.config==config).all() and set(info["hash_controls"])==set(CONF)
    return info


def audit():
    info = seleksi()
    verify()
    train,val,test = load_processed_splits()
    pred = pd.read_csv(PAIRED/"prediksi.csv")
    scores = pd.read_csv(PAIRED/"metrik.csv")
    check_identity(pd.read_csv(EXP/"model_comparison/validation_predictions.csv"),val)
    ref = pd.read_csv(SRC/"validasi.csv")
    old = load_reference()
    check_identity(ref,val)
    np.testing.assert_array_equal(old.predict(val.teks),ref.prediksi_uts)
    verify_sha256(FINAL,info["sha256"])
    final = joblib.load(FINAL)
    controls = {k:load_bundle(k,info) for k in CONF}
    x = [variants(r.id_baris,r.teks) for r in test.itertuples()]
    valid = pd.read_csv(EXP/"model_comparison/validation_predictions.csv")
    for m,labels in predict_shared(controls[info["config"]],val.teks).items():
        np.testing.assert_array_equal(labels,valid[m])
    for i,tag in enumerate(COND):
        p = pred[pred.kondisi==tag].reset_index(drop=True)
        f = pd.read_csv(DATA/f"{tag}.csv",keep_default_na=False)
        check_identity(p,test)
        check_identity(f,test)
        np.testing.assert_array_equal(f.teks,test.teks if i==0 else [r[i+2] for r in x])
        np.testing.assert_array_equal(f.kata_diubah,[r[i] if i else 0 for r in x])
        np.testing.assert_array_equal(p.UTS,old.predict(f.teks))
        np.testing.assert_array_equal(p[info["config"]+"_"+info["model"]],final.predict(f.teks))
        for k,bundle in controls.items():
            for m,labels in predict_shared(bundle,f.teks).items():
                np.testing.assert_array_equal(labels,p[k+"_"+m])
        part = scores[scores.kondisi==tag]
        assert not part.duplicated(["model","config","grup"]).any()
        for r in part.itertuples():
            col = "UTS" if r.config=="UTS" else r.config+"_"+r.model
            d = p if r.grup=="semua" else p[p.berubah]
            check_counts(d.label.to_numpy(),d[col].to_numpy(),r)
    print("Seluruh input, 300.960 keputusan termasuk arsip UTS dan semua matriks cocok.")


if __name__=="__main__":
    audit()
