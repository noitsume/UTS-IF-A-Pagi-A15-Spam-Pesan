"""Jejak A15. Baca hasil fit, susun ulang skor, lalu cocokkan dengan predict."""
from collections import Counter
import json
import numpy as np
import pandas as pd

from .feature_engineering import (get_feature_group_slices, LEXICAL_FEATURE_NAMES,
                                  normalisasi_leetspeak_terjaga as normal)
from .models import ROOT, load_bundle
from .uji_berpasangan import OUT, COND, CAND, DATA

SVM, LR, LGB = CAND
CONTOH = [2005, 1534, 1305, 27052, 57590, 35, 20217, 8907, 7198, 1851]


def buka_f2():
    info = json.loads((ROOT / "models/model_config.json").read_text())
    enc, models = load_bundle("F2", info)
    for model in models.values():
        np.testing.assert_array_equal(model.classes_, [0, 1])
    assert models[SVM].loss == "squared_hinge" and models[LR].solver == "lbfgs"
    assert models[LGB].objective_ == "binary"
    return enc, models


def kamus(enc):
    vectorizers = enc.transformer_list[0][1].named_steps["tfidf"].transformer_list
    terms = [kind+"|"+str(term) for kind, v in vectorizers for term in v.get_feature_names_out()]
    terms.extend("leksikal|"+k for k in LEXICAL_FEATURE_NAMES)
    return terms, vectorizers[0][1]


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def bukti_latih(train, enc, models):
    """Bandingkan objektif pada w=b=0 dan hasil fit. Titik nol hanya acuan matematis."""
    names, vec = kamus(enc)
    X = enc.transform(train.teks)
    y = train.label.to_numpy()
    n = len(y)
    assert X.shape == (n, len(names))
    svm, lr, gb = [models[k] for k in CAND]
    assert svm.intercept_scaling == 1 and svm.penalty == "l2"
    assert lr.l1_ratio in (0, None)
    s = svm.decision_function(X)
    t = 2*y-1
    miss = np.maximum(0, 1-t*s)
    z = lr.decision_function(X)
    loss = np.logaddexp(0, -t*z)
    # Dibagi n agar terbaca. Untuk SVM, liblinear juga menghukum intersep.
    reg_s = (np.sum(svm.coef_**2) + svm.intercept_[0]**2)/(2*n*svm.C)
    reg_l = np.sum(lr.coef_**2)/(2*n*lr.C)
    bst = gb.booster_
    score = bst.predict(X, raw_score=True, num_threads=4)
    rows = [(SVM, "squared hinge + L2", 1., (miss**2).mean(), reg_s),
            (LR, "log loss + L2", np.log(2.), loss.mean(), reg_l),
            (LGB, "log loss data", np.log(2.), np.logaddexp(0,-t*score).mean(), 0.)]
    q = pd.DataFrame(rows, columns=["model","ukuran","acuan_nol","loss_data","penalti_dihitung"])
    q["hasil"] = q.loss_data+q.penalti_dihitung
    assert q.hasil.lt(q.acuan_nol).all()
    q.to_csv(OUT/"objektif_train.csv", index=False)

    j = vec.vocabulary_["free"]
    x = X[:, j].toarray().ravel()
    df = int((x>0).sum())
    idf = 1 + np.log((1+n)/(1+df))
    np.testing.assert_allclose(idf, vec.idf_[j], rtol=1e-6)
    # Arah perbaikan pada w=b=0, hanya bagian data. Tanda berlawanan dari dua kelas.
    detail = train[["id_baris","label"]].assign(
        x_free=x, skor_svm=s, margin=t*s, loss_svm=miss**2, skor_lr=z,
        p_lr=sigmoid(z), loss_lr=loss, arah_awal_svm=2*x*t, arah_awal_lr=x*(y-.5))
    detail.to_csv(OUT/"latih_per_id.csv", index=False)
    by = detail[detail.x_free>0].groupby("label").agg(
        sms=("x_free","size"), jumlah_x=("x_free","sum"), dalam_margin=("loss_svm",lambda v:(v>0).sum()),
        arah_svm=("arah_awal_svm","sum"), arah_lr=("arah_awal_lr","sum"))
    by.to_csv(OUT/"latih_free.csv")
    print("Bentuk matriks train", X.shape, "• nilai bukan nol", X.nnz)
    print("SVM, baris dengan margin < 1", int((miss>0).sum()), "• iterasi", svm.n_iter_)
    print("LR, iterasi", lr.n_iter_, "• LightGBM, pohon", bst.num_trees())
    print("free | DF", df, "| IDF", idf, "| bobot SVM", svm.coef_[0,j], "| bobot LR", lr.coef_[0,j])

    # Untuk model biner tanpa pembobotan atau penalti daun, skor awal sudah termuat di pohon 1.
    assert gb.reg_lambda == gb.reg_alpha == 0 and gb.subsample == 1
    p0 = y.mean()
    z0 = np.log(p0/(1-p0))
    leaves = bst.predict(X, pred_leaf=True, num_iteration=1, num_threads=4).reshape(-1)
    tree = pd.DataFrame({"daun":leaves, "spam":y}).groupby("daun").spam.agg(["size","sum","mean"])
    tree.columns = ["n","spam","proporsi_spam"]
    tree["awal"] = z0
    tree["koreksi"] = gb.learning_rate*(tree.proporsi_spam-p0)/(p0*(1-p0))
    tree["manual"] = z0 + tree.koreksi
    tree["model"] = [bst.get_leaf_output(0, int(k)) for k in tree.index]
    np.testing.assert_allclose(tree.manual, tree.model, rtol=0, atol=2e-6)
    assert tree.n.sum()==n
    tree.to_csv(OUT/"daun_pertama.csv")
    return q, by, tree


def cek_skor(frames, pred, enc, models):
    """Tiga skor untuk setiap versi SMS. Cocokkan dengan keluaran estimator per ID."""
    blocks = get_feature_group_slices(enc)
    bst = models[LGB].booster_
    trees = bst.dump_model()["tree_info"]
    # Indeks daun lokal untuk tiap pohon, urut mulai nol.
    lookup = [np.array([bst.get_leaf_output(k,j) for j in range(t["num_leaves"])])
              for k,t in enumerate(trees)]
    pieces = []
    for tag in COND:
        f = frames[tag]
        X = enc.transform(f.teks)
        reference = pred[pred.kondisi==tag].set_index("id_baris").loc[f.id_baris]
        tab = f[["id_baris","label"]].copy().assign(kondisi=tag, aktif=np.diff(X.tocsr().indptr))
        for name, prefix in [(SVM,"svm"),(LR,"lr")]:
            m = models[name]
            w = m.coef_[0].astype(float)
            tab[prefix+"_bias"] = m.intercept_[0]
            for block, sl in blocks.items():
                tab[prefix+"_"+block] = X[:,sl] @ w[sl]
            a = X[:,blocks["leksikal"]].toarray()*w[blocks["leksikal"]]
            tab[prefix+"_angka"] = a[:,[3,4,5]].sum(axis=1)
            total = tab[prefix+"_bias"] + sum(tab[prefix+"_"+b] for b in blocks)
            tab[prefix+"_skor"] = total
            np.testing.assert_allclose(total, m.decision_function(X), atol=2e-5, rtol=1e-6)
            np.testing.assert_array_equal(total>0,reference["F2_"+name])
        tab["lr_p"] = sigmoid(tab.lr_skor)
        np.testing.assert_allclose(tab.lr_p, models[LR].predict_proba(X)[:,1], atol=5e-6)
        ix = bst.predict(X, pred_leaf=True, num_threads=4)
        leaf_values = np.column_stack([v[ix[:,k]] for k,v in enumerate(lookup)])
        assert leaf_values.shape == (len(f),bst.num_trees())
        tab["lgb_pertama"] = leaf_values[:,0]
        tab["lgb_lain"] = leaf_values[:,1:].sum(axis=1)
        tab["lgb_skor"] = leaf_values.sum(axis=1)
        tab["lgb_p"] = sigmoid(tab.lgb_skor)
        np.testing.assert_allclose(tab.lgb_skor, bst.predict(X,raw_score=True,num_threads=4), atol=1e-9, rtol=0)
        np.testing.assert_allclose(tab.lgb_p, bst.predict(X,num_threads=4), atol=1e-9, rtol=0)
        np.testing.assert_array_equal(tab.lgb_skor>0,reference["F2_"+LGB])
        pieces.append(tab)
    table = pd.concat(pieces,ignore_index=True)
    table.to_csv(OUT/"skor_f2.csv",index=False)
    print(len(table)*3,"skor F2 diperiksa, seluruh label cocok dengan predict.")
    return table


def telusuri(ids, frames=None, bundle=None):
    """Buka SMS lengkap, semua kontribusi aktif dan jalur tiap pohon untuk ID test."""
    enc, models = buka_f2() if bundle is None else bundle
    if frames is None:
        frames = {t:pd.read_csv(DATA/f"{t}.csv",keep_default_na=False) for t in COND}
    ids = list(dict.fromkeys(ids))
    absent = set(ids)-set(frames["asli"].id_baris)
    if absent:
        raise ValueError(f"ID di luar test {sorted(absent)}")
    sample = pd.concat([frames[t].set_index("id_baris").loc[ids].reset_index().assign(kondisi=t)
                        for t in COND],ignore_index=True)
    sample["setelah_normalisasi"] = sample.teks.map(normal)
    X = enc.transform(sample.teks)
    names, vec = kamus(enc)
    bst = models[LGB].booster_
    trees = bst.dump_model()["tree_info"]
    ix = bst.predict(X, pred_leaf=True,num_threads=4)
    split_rows, terms, leaves, tfrows = [],[],[],[]
    for i,r in enumerate(sample.itertuples()):
        x = X[i].toarray().ravel()
        key = {"id_baris":r.id_baris, "kondisi":r.kondisi}
        for j in np.flatnonzero(x):
            a,b = [float(models[k].coef_[0,j]) for k in (SVM,LR)]
            terms.append(dict(**key, fitur=names[j], kolom=j, x=x[j], w_svm=a, kontribusi_svm=a*x[j],
                              w_lr=b, kontribusi_lr=b*x[j]))
        for k,t in enumerate(trees):
            node = t["tree_structure"]
            step = 0
            while "split_feature" in node:
                assert node["decision_type"]=="<="
                j, batas = node["split_feature"],node["threshold"]
                left = float(x[j])<=batas
                step += 1
                split_rows.append(dict(**key,pohon=k+1,langkah=step,fitur=names[j],nilai=x[j],
                                    ambang=batas,arah="kiri" if left else "kanan",
                                    n_train=node["internal_count"],gain=node["split_gain"]))
                node = node["left_child" if left else "right_child"]
            assert node["leaf_index"]==ix[i,k]
            leaves.append(dict(**key,pohon=k+1,daun=node["leaf_index"],nilai=node["leaf_value"],
                               n_train=node["leaf_count"]))
        # Susun TF-IDF dari hitungan n-gram dan IDF di kamus train, sebelum normalisasi L2.
        cnt = Counter(vec.build_analyzer()(r.setelah_normalisasi))
        raw = {u:(1+np.log(freq))*float(vec.idf_[vec.vocabulary_[u]])
               for u,freq in cnt.items() if u in vec.vocabulary_}
        den = np.sqrt(sum(v*v for v in raw.values()))
        for u,freq in cnt.items():
            j = vec.vocabulary_.get(u)
            nilai = raw.get(u,0)/den if den else 0.
            if j is not None:
                np.testing.assert_allclose(nilai,x[j],rtol=1e-6,atol=1e-7)
            tfrows.append(dict(**key,term=u,tf=freq,ada=j is not None,idf=vec.idf_[j] if j is not None else None,
                               sebelum_L2=raw.get(u,0),pembagi=den,x=nilai))
    return sample,pd.DataFrame(terms),pd.DataFrame(leaves),pd.DataFrame(split_rows),pd.DataFrame(tfrows)


def ekspor(frames,bundle):
    traces = telusuri(CONTOH,frames,bundle)
    for name,df in zip(["pesan","kontribusi","daun","jalur","tfidf"],traces):
        df.to_csv(OUT/f"jejak_{name}.csv",index=False,encoding="utf-8-sig")
    return traces


def ringkas(scores, pred, frames):
    """Hitung biaya kesalahan berpasangan. Ilustrasi selalu terpisah dari populasi."""
    s = scores[scores.grup=="semua"].copy()
    s["salah"] = s.fp+s.fn
    s["akurasi_persen"] = 100*s.accuracy
    s.to_csv(OUT/"hasil_semua.csv",index=False)
    d = s[s.config!="UTS"].set_index(["kondisi","model","config"])[["fp","fn","salah","macro_f1"]]
    wide = d.unstack("config")
    effects = wide.xs("F2",axis=1,level=1)-wide.xs("F1",axis=1,level=1)
    effects.to_csv(OUT/"delta_F2_minus_F1.csv")
    events = []
    for tag in COND:
        part = pred[pred.kondisi==tag].set_index("id_baris")
        m = frames[tag].set_index("id_baris")
        assert part.index.equals(m.index)
        v = part[["F2_"+c for c in CAND]]
        count = v.eq(part.label,axis=0).sum(axis=1)
        for c in CAND:
            wrong = v["F2_"+c]!=part.label
            event = part.loc[wrong,["label","kondisi"]].copy()
            event["model"]=c
            event["error"]=np.where(event.label==1,"FN","FP")
            event["teks"]=m.teks
            event["jumlah_model_benar"]=count
            events.append(event.reset_index())
    pd.concat(events,ignore_index=True).to_csv(OUT/"semua_error_F2.csv",index=False,encoding="utf-8-sig")
    return s,effects
