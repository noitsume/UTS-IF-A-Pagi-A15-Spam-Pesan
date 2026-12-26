"""Uji tiga kondisi A15. Inferensi pada model beku, tanpa fit."""
from pathlib import Path
from itertools import combinations, product
import random
import re
import json
import hashlib
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data_preprocessing import load_processed_splits
from src.models import load_bundle, predict_shared, FINAL, CFG
from src.data_preprocessing import verify_sha256
import joblib
from src.uts_reference import load_reference
from src.feature_engineering import normalisasi_leetspeak_terjaga as norm
from src.evaluation import metrics

DATA = ROOT / 'data/processed/uji_berpasangan'
OUT = ROOT / 'results/uji_berpasangan'
COND = ['asli', 'rendah', 'berat']
CAND = ['LinearSVC','LogisticRegression','LightGBM']
CONF = ['F0','F1','F2']
SEED = CFG['paired']['seed']
assert COND == CFG['paired']['conditions']
MAP = dict(zip('aeiost','431057'))
TOKEN = re.compile(r'https?://\S+|www\.\S+|\b[\w.+-]+@[\w.-]+\.\w+\b|(?P<word>\b[A-Za-z]{3,}\b)', re.I|re.ASCII)
SYMS = '._-*'

def variants(row_id, text):
    """Satu urutan acak per ID. Tidak membaca label atau prediksi."""
    rng = random.Random(SEED*1000000 + int(row_id))
    hits = [m for m in TOKEN.finditer(text) if m.lastgroup=='word' and any(a.lower() in MAP for a in m[0])]
    order = list(range(len(hits)))
    rng.shuffle(order)
    low,high = (len(order)+2)//3, (len(order)*2+2)//3
    repl = [{},{}]
    for rank,i in enumerate(order[:high]):
        w = hits[i][0]
        digit = rng.choice([j for j,a in enumerate(w) if a.lower() in MAP])
        rep = rng.choice([j for j in range(len(w)) if j!=digit])
        cut = rng.randrange(1,len(w))
        parts = [MAP[c.lower()] if j==digit else (2*c if j==rep else c) for j,c in enumerate(w)]
        if rank<low:
            repl[0][i] = ''.join(parts)
        repl[1][i] = ''.join(parts[:cut]) + rng.choice(SYMS) + ''.join(parts[cut:])
    def sub(d):
        result,at = [],0
        for i in sorted(d):
            result.extend((text[at:hits[i].start()],d[i]))
            at=hits[i].end()
        return ''.join(result)+text[at:]
    a,b = sub(repl[0]),sub(repl[1])
    assert len(a)-len(text)==low and len(b)-len(text)==2*high
    return len(hits),low,high,a,b

def prepare():
    DATA.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    train,val,t = load_processed_splits(ROOT)
    assert len(t)==10032 and len(train)==46298 and len(val)==9955
    assert not set(t.id_baris)&(set(train.id_baris)|set(val.id_baris))
    assert t.id_baris.is_unique and t.label.sum()==3845
    ref=pd.read_csv(ROOT/'data/external/uts/split.csv')
    assert set(t.id_baris)==set(ref[ref.split=='test'].id_baris)
    x=t[['id_baris','label','teks']].reset_index(drop=True).copy()
    v=pd.DataFrame([variants(r.id_baris,r.teks) for r in x.itertuples()],columns=['k','r','b','rendah','berat'])
    frames,counts={},[]
    seen = set(pd.concat([train.teks,val.teks]).map(norm).str.lower())
    for tag,col in zip(COND,[None,'r','b']):
        z = x.copy()
        if col: z['teks']=v[tag]
        z['layak']=v.k
        z['kata_diubah']=0 if col is None else v[col]
        z['berubah']=z.teks.ne(x.teks)
        assert z.berubah.equals(z.kata_diubah.gt(0))
        p=DATA/f'{tag}.csv'
        z.to_csv(p,index=False,encoding='utf-8-sig')
        check=pd.read_csv(p,keep_default_na=False)
        pd.testing.assert_frame_equal(z,check)
        frames[tag]=check
        counts.append(dict(kondisi=tag,n=len(z),ham=sum(z.label==0),spam=sum(z.label==1),
              berubah=int(z.berubah.sum()),ham_berubah=int(sum(z.berubah&(z.label==0))),
              spam_berubah=int(sum(z.berubah&(z.label==1))),kata_diubah=z.kata_diubah.sum(),
              kata_layak=z.layak.sum(),teks_sama_train_val_setelah_norm=int(z.teks.map(norm).str.lower().isin(seen).sum()),
              sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    assert frames['rendah'].teks.ne(frames['berat'].teks).equals(v.k.gt(0))
    info=pd.DataFrame(counts)
    info.to_csv(OUT/'audit.csv',index=False)
    return frames,info

def infer(frames):
    meta=json.loads((ROOT/'models/model_config.json').read_text())
    old=load_reference()
    bundles={f:load_bundle(f,meta) for f in CONF}
    best=json.loads((ROOT/'experiments/hyperparameter_tuning/best.json').read_text())
    rank=pd.read_csv(ROOT/'experiments/model_comparison/ranking.csv')
    assert meta['model']==rank.iloc[0].model and meta['config']==best['config']
    assert meta['params']==best['params'][meta['model']]
    assert list(CFG['initial'])==CAND and CFG['feature_sets']==CONF
    for enc,clfs in bundles.values():
        for m in CAND:
            assert all(clfs[m].get_params()[k]==v for k,v in best['params'][m].items())
    verify_sha256(FINAL,meta['sha256'])
    deployed=joblib.load(FINAL)
    records=[]
    for tag,z in frames.items():
        d=z[['id_baris','label','berubah']].copy()
        d['kondisi']=tag
        d['UTS']=old.predict(z.teks)
        for f in CONF:
            preds=predict_shared(bundles[f],z.teks)
            for model in CAND:
                d[f+'_'+model]=preds[model]
        np.testing.assert_array_equal(deployed.predict(z.teks),d[meta['config']+'_'+meta['model']])
        print(tag,'selesai',flush=True)
        records.append(d)
    p=pd.concat(records,ignore_index=True)
    assert len(p)==30096 and not p.duplicated(['id_baris','kondisi']).any()
    assert p.groupby('id_baris').label.nunique().eq(1).all()
    p.to_csv(OUT/'prediksi.csv',index=False)
    return p

def analyze(frames,p):
    rows,changes,duels,counts,example=[],[],[],[],[]
    ref=p[p.kondisi=='asli'].set_index('id_baris')
    y=ref.label.to_numpy()
    for tag in COND:
        d=p[p.kondisi==tag].set_index('id_baris').loc[ref.index]
        np.testing.assert_array_equal(y,d.label)
        cond=d.berubah.to_numpy()
        for f,m in [('UTS','LinearSVC')]+list(product(CONF,CAND)):
            name='UTS' if f=='UTS' else f+'_'+m
            a=ref[name].to_numpy()
            b=d[name].to_numpy()
            assert (a[~cond]==b[~cond]).all()
            for target,mask in [('semua',np.ones(len(y),bool)),('berubah',cond)]:
                if mask.any():
                    rows.append(dict(kondisi=tag,config=f,model=m,grup=target,**metrics(y[mask],b[mask])))
            changes.append(dict(kondisi=tag,config=f,model=m,fp_baru=sum((y==0)&(a==0)&(b==1)),
              fn_baru=sum((y==1)&(a==1)&(b==0)),fp_pulih=sum((y==0)&(a==1)&(b==0)),
              fn_pulih=sum((y==1)&(a==0)&(b==1))))
        # Contoh serta perbandingan pasangan khusus F2. Semua F0-F2 dihitung di atas.
        pred=d[['F2_'+m for m in CAND]].to_numpy()
        ok=pred==y[:,None]
        for a,b in combinations(range(3),2):
            aa,bb=pred[:,a],pred[:,b]
            duels.append(dict(kondisi=tag,model_A=CAND[a],model_B=CAND[b],
                selisih_FP_A_minus_B=int(aa[y==0].sum()-bb[y==0].sum()),
                selisih_FN_A_minus_B=int(bb[y==1].sum()-aa[y==1].sum()),
                hanya_A_benar=sum(ok[:,a]&~ok[:,b]),hanya_B_benar=sum(~ok[:,a]&ok[:,b]),
                keduanya_salah=sum(~ok[:,a]&~ok[:,b]),keduanya_benar=sum(ok[:,a]&ok[:,b])))
        for j,m in enumerate(CAND):
            mine=(ok.sum(axis=1)==1)&ok[:,j]
            counts.append(dict(kondisi=tag,hanya_benar=m,n=mine.sum(),ham=sum(mine&(y==0)),spam=sum(mine&(y==1))))
            for i in np.where(mine)[0]:
                example.append(dict(kondisi=tag,hanya_benar=m,id_baris=int(ref.index[i]),label=y[i],
                    asli=frames['asli'].teks.iloc[i],masukan=frames[tag].teks.iloc[i],
                    **dict(zip(CAND,pred[i]))))
    all_scores=pd.DataFrame(rows)
    all_scores.to_csv(OUT/'metrik.csv',index=False)
    pd.DataFrame(changes).to_csv(OUT/'perubahan.csv',index=False)
    pd.DataFrame(duels).to_csv(OUT/'selisih.csv',index=False)
    pd.DataFrame(counts).to_csv(OUT/'jumlah_unik.csv',index=False)
    cases=pd.DataFrame(example).sort_values(['kondisi','hanya_benar','id_baris'])
    cases.to_csv(OUT/'hanya_satu_benar.csv',index=False,encoding='utf-8-sig')
    # Untuk layar kelas, cegah alamat / kontak / pesan terlalu panjang. Semua contoh tetap disimpan.
    short=cases[~cases.asli.str.contains(r'(?i)http|www|@|\d{5}|[a-z]\.[a-z]{2,}|[<>]') &
                cases.asli.str.len().between(18,115) & cases.masukan.str.len().le(150)]
    picked=short.drop_duplicates(['kondisi','hanya_benar'])
    safe=cases[~cases.asli.str.contains(r'(?i)http|www|@|\d{5}|[a-z]\.[a-z]{2,}|[<>]')].copy()
    fallback=safe.assign(panjang=safe.masukan.str.len()).sort_values(['panjang','id_baris']).drop(columns='panjang')
    picked=pd.concat([picked,fallback]).drop_duplicates(['kondisi','hanya_benar'])
    picked.to_csv(OUT/'contoh_layar.csv',index=False,encoding='utf-8-sig')
    return all_scores,pd.DataFrame(counts)

def draw(scores):
    import matplotlib.pyplot as plt
    out=OUT/'grafik'
    out.mkdir(exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':13,'axes.spines.top':False,
                         'axes.spines.right':False,'axes.spines.left':False,'text.color':'#103047',
                         'axes.labelcolor':'#103047','xtick.color':'#103047','ytick.color':'#103047'})
    names=['SVM UTS','SVM UAS','Regresi logistik','LightGBM']
    colors=['#8192A1','#2850A6','#00776C','#B35022']
    data=scores.query("grup=='semua' and config in ['F2','UTS']")
    assert list(data.model[:4])==['LinearSVC']+CAND
    fig,axes=plt.subplots(1,2,figsize=(15,5.7))
    for ax,c,title in zip(axes,['fp','fn'],['Ham salah diblokir (FP)','Spam yang lolos (FN)']):
        for j in range(4):
            values=data[c].to_numpy().reshape(3,4)[:,j]
            bars=ax.bar(np.arange(3)+(j-1.5)*.21,values,.19,color=colors[j],label=names[j])
            ax.bar_label(bars,padding=3,fontsize=11)
        ax.set_xticks(range(3),['Asli','Rendah','Berat'])
        ax.set_title(title,loc='left',fontsize=16,fontweight='bold',color='#103047')
        ax.set_ylim(0,1.19*data[['fp','fn']].to_numpy().max())
        ax.grid(axis='y',alpha=.18)
        ax.set_axisbelow(True)
    fig.subplots_adjust(left=.06,right=.98,bottom=.24,top=.85,wspace=.19)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,.08))
    fig.text(.5,.04,'Gambar 3. Kesalahan per 10.032 SMS pada ID yang sama. Ketiga kandidat UAS memakai F2.',ha='center')
    fig.savefig(out/'01_kesalahan.png',dpi=155)
    plt.close(fig)
    data_all=scores[scores.grup=='semua']
    fig,axes=plt.subplots(1,3,figsize=(15,5.6),sharey=True)
    for j,(model,ax) in enumerate(zip(CAND,axes)):
        temp=scores[(scores.grup=='semua')&(scores.model==model)&(scores.config!='UTS')]
        m=(temp.fp+temp.fn).to_numpy().reshape(3,3)
        for i,f in enumerate(CONF):
            bars=ax.bar(np.arange(3)+(i-1)*.28,m[:,i],.25,color=colors[i],label=f)
            ax.bar_label(bars,padding=3,fontsize=10)
        ax.set_xticks(range(3),['Asli','Rendah','Berat'])
        ax.set_title(names[j+1],fontsize=16,color='#103047',fontweight='bold')
        ax.set_ylim(0,1.16*(data_all.fp+data_all.fn).max())
        ax.grid(axis='y',alpha=.16)
        ax.set_axisbelow(True)
    axes[0].set_ylabel('Jumlah kesalahan')
    fig.subplots_adjust(left=.07,right=.99,bottom=.24,top=.85,wspace=.10)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False,bbox_to_anchor=(.5,.08))
    fig.text(.5,.04,'Gambar 4. FP + FN per 10.032 SMS. Parameter setiap model sama pada F0, F1 dan F2.',ha='center')
    fig.savefig(out/'02_fitur.png',dpi=155)
    plt.close(fig)

def verify():
    """Pemeriksaan kedua dari CSV dan definisi TP, TN, FP, FN."""
    scores=pd.read_csv(OUT/'metrik.csv')
    p=pd.read_csv(OUT/'prediksi.csv')
    full=pd.read_csv(OUT/'hanya_satu_benar.csv',keep_default_na=False)
    assert len(scores)==50 and p.id_baris.nunique()==10032 and len(p)==30096
    assert not p.duplicated(['kondisi','id_baris']).any()
    ref=p[p.kondisi=='asli'].set_index('id_baris')
    base=pd.read_csv(DATA/'asli.csv',keep_default_na=False)
    verify_examples=set()
    for tag in COND:
        b=pd.read_csv(DATA/f'{tag}.csv',keep_default_na=False)
        d=p[p.kondisi==tag].set_index('id_baris').loc[ref.index]
        np.testing.assert_array_equal(b.id_baris,ref.index)
        np.testing.assert_array_equal(b.label,ref.label)
        np.testing.assert_array_equal(d.label,b.label)
        np.testing.assert_array_equal(b.teks.ne(base.teks),d.berubah)
        assert len(d)==len(b)==10032
        for r in scores[scores.kondisi==tag].itertuples():
            col='UTS' if r.config=='UTS' else r.config+'_'+r.model
            tmp=d if r.grup=='semua' else d[d.berubah]
            y=tmp.label.to_numpy()
            q=tmp[col].to_numpy()
            tn,fp,fn,tp=np.bincount(2*y+q,minlength=4)
            assert (tn,fp,fn,tp)==(r.tn,r.fp,r.fn,r.tp)
            assert len(tmp)==r.n and np.isclose(r.accuracy,(q==y).mean())
            assert np.isclose(r.macro_f1,tp/(2*tp+fp+fn)+tn/(2*tn+fp+fn))
        correct=d[['F2_'+c for c in CAND]].eq(d.label,axis=0)
        for m in CAND:
            ids=d.index[correct['F2_'+m]&(correct.sum(axis=1)==1)]
            verify_examples.update((tag,m,i) for i in ids)
        for z in full[full.kondisi==tag].itertuples():
            assert z.masukan==b.loc[b.id_baris==z.id_baris,'teks'].item()
            assert z.asli==base.loc[base.id_baris==z.id_baris,'teks'].item()
    assert len(verify_examples)==len(full) and verify_examples==set(zip(full.kondisi,full.hanya_benar,full.id_baris))
    print('Lulus verifikasi ID, label, 50 baris metrik, serta seluruh',len(full),'kasus satu model benar.')
