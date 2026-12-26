"""Buat penampil mandiri dari hasil notebook 09. Tanpa koneksi jaringan."""
from pathlib import Path
import pandas as pd
import json
import base64
ROOT=Path(__file__).resolve().parents[1]
out=ROOT/'results/uji_berpasangan'
data=ROOT/'data/processed/uji_berpasangan'
pred=pd.read_csv(out/'prediksi.csv')
parts=pd.read_csv(out/'skor_f2.csv')
scores=pd.read_csv(out/'metrik.csv')
chosen=pd.read_csv(out/'contoh_layar.csv')
names=['LinearSVC','LogisticRegression','LightGBM']
tags=['asli','rendah','berat']
payload=[]
for t in tags:
    x=pd.read_csv(data/(t+'.csv'),keep_default_na=False).set_index('id_baris')
    p=pred[pred.kondisi==t].set_index('id_baris').loc[x.index]
    b=parts[parts.kondisi==t].set_index('id_baris').loc[x.index]
    assert x.label.equals(p.label) and x.label.equals(b.label)
    keys=['UTS']+[f+'_'+m for f in ['F0','F1','F2'] for m in names]
    tab=pd.concat([x[['label','teks']],p[keys],b[['svm_skor','svm_angka','svm_bias','svm_kata','svm_karakter','svm_leksikal',
                                                      'lr_skor','lr_bias','lr_kata','lr_karakter','lr_leksikal','lr_p',
                                                      'lgb_pertama','lgb_lain','lgb_skor','lgb_p']].round(9)],axis=1)
    payload.append({str(k):v for k,v in zip(tab.index,tab.values.tolist())})
assert len(payload[0])==10032 and payload[0].keys()==payload[1].keys()==payload[2].keys()
obj=dict(rows=payload,chosen=[[tags.index(r.kondisi),names.index(r.hanya_benar),int(r.id_baris)] for r in chosen.itertuples()],
         ref=scores[scores.grup=='semua'].to_dict('records'))
page="""<!doctype html><html lang="id"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>A15 • Penelusuran hasil SuperSMS</title><style>
*{box-sizing:border-box}body{margin:0;background:#f7f8f6;color:#0b2a3b;font:18px/1.45 system-ui,sans-serif}
main{max-width:1150px;margin:auto;padding:24px}header{background:#0b2a3b;color:white}header main{display:flex;gap:18px;justify-content:space-between;align-items:center}strong,b{font-weight:700}
h1{font-size:27px;margin:0}h2{margin:5px 0 14px;line-height:1.12;font-size:28px}p{margin:8px 0 16px}.controls{display:flex;align-items:center;gap:10px;flex-wrap:wrap}select,input,button{border-radius:5px;border:1px solid #8fa5ac;color:#143f51;background:white;padding:8px 11px;font:inherit}button{cursor:pointer}button:hover,button:focus{background:#c8ede4}button[type=submit]{background:#00665d;color:white}input{max-width:130px}table{border-collapse:collapse;width:100%;font-variant-numeric:tabular-nums}td,th{padding:9px 12px;text-align:right;border-bottom:1px solid #cfdadd}th:first-child,td:first-child{text-align:left}th{background:#164054;color:white;font-size:16px}tr:nth-child(even){background:#e7efef}section{padding:10px 0 26px}small,.small{font-size:15px;color:#4a6575}.bad{color:#a1351b;font-weight:700}.good{color:#00655d;font-weight:700}#sent div{display:grid;grid-template-columns:100px 1fr;gap:15px;padding:12px 6px;border-bottom:1px solid #cfdadd}#sent span{overflow-wrap:anywhere;white-space:pre-wrap}#sent b{color:#00665d}.wrap{overflow-x:auto}#formulas{background:#e4f4ed;padding:13px 18px;margin-top:14px;line-height:1.55}#formulas p{margin:4px 0}summary{cursor:pointer;font-weight:700;color:#00665d}details{margin-top:14px}img{max-width:100%}#quick button{font-size:15px}#notfound{color:#9a3318}#model{max-width:100%}#top{color:#8ce1c6}label{font-weight:600;font-size:16px}hr{border:0;border-top:1px solid #adc2c2;margin:12px 0 24px}
@media(max-width:670px){main{padding:14px}header main{display:block}td,th{padding:7px}#sent div{display:block}#sent b{display:block}}
</style><header><main><h1>SuperSMS &nbsp; / &nbsp; Mengapa prediksinya berubah?</h1><span id="top">A15 &nbsp; · &nbsp; 10.032 ID uji</span></main></header><main>
<section><p class="small">Model final dipilih dari Macro-F1 validasi asli. Uji samaran dilakukan setelah ketiga kandidat dikunci. Pemilih fitur di bawah hanya memengaruhi tabel metrik.</p><h2>Telusuri satu ID</h2>
<form id="lookup" class="controls"><label for="sid">ID sumber</label><input id="sid" value="2005" type="number" min="0" required><button type="submit">Tampilkan</button><span id="notfound" aria-live="polite"></span></form>
<div class="controls" id="quick" style="margin-top:10px"></div>
<details><summary>Semua contoh dengan tepat satu model F2 benar</summary>
<div class="controls" style="margin-top:9px"><select id="which" aria-label="Kondisi contoh"></select><select id="who" aria-label="Satu kandidat benar"></select><select id="allid" aria-label="ID contoh"></select><button id="showcase">Lihat contoh</button><span id="many"></span></div></details>
<h3 id="lbl"></h3><div id="sent"></div>
<p class="small">Label 0 berarti ham dan 1 berarti spam. Teks lengkap berasal dari CSV uji. Jangan kunjungi tautan yang muncul dalam isi SMS.</p>
<div class="wrap"><table id="decisions"></table></div>
<details><summary>Bagaimana tiga fitur angka memengaruhi skor SVM F2?</summary><p>Skor lainnya mencakup intersep, kata, karakter dan tujuh ciri leksikal. Kontribusi angka mencakup jumlah digit, proporsi digit dan jumlah token campuran huruf-angka. Skor positif menghasilkan spam.</p><div class="wrap"><table id="weights"></table></div></details>
<h3>Jejak keputusan F2</h3>
<p>Setiap baris berasal dari prediksi yang sudah diperiksa terhadap model. Skor positif menghasilkan spam. Angka dibulatkan setelah penjumlahan.</p>
<div class="wrap"><table id="linears"></table></div>
<p class="small">SVM dan regresi logistik menjumlahkan bias serta semua nilai fitur × bobot. SVM melatih batas dengan penalti margin. Regresi logistik melatih peluang dengan log loss. Kolom peluang menampilkan sigmoid dari skor regresi logistik.</p>
<div class="wrap"><table id="boost"></table></div><p class="small">LightGBM memilih satu daun per pohon. Nilai pertama sudah memuat skor awal. Jumlah 100 daun menghasilkan skor yang diubah menjadi peluang. Peluang ini perkiraan model tanpa kalibrasi tambahan.</p>
<details><summary>Bagaimana bobot dan ambang didapat?</summary><p>Di train, 46.298 contoh diubah menjadi vektor kata, karakter dan 10 ciri gaya. Label mengoreksi bobot SVM dan regresi logistik melalui dua fungsi kerugian yang berbeda. LightGBM mencari ambang pemisah dan mempelajari nilai koreksi di tiap daun. Saat teks baru masuk, semua nilai tersebut tetap.</p><p>Coba ID 2005 dan 1534. Keduanya memuat kata “free”. Bandingkan jumlah kontribusi seluruh kata dan potongan karakter. Lalu buka 1305 untuk melihat pengaruh fitur angka. Notebook 09 memuat kontribusi per kolom dan percabangan yang dilewati.</p></details></section>
<hr><section><h2>Hitung ulang dari prediksi setiap ID</h2>
<div class="controls"><label for="cond">Kondisi</label><select id="cond"></select><label for="config">Fitur UAS</label><select id="config"><option>F0</option><option>F1</option><option selected>F2</option></select></div>
<p class="small">Model UTS memakai pipeline arsip. Pilihan fitur UAS memengaruhi tabel metrik di bawah saja. Semua model sudah terkunci.</p>
<div class="wrap"><table id="summary"></table></div>
<p class="controls"><label for="model">Buka perhitungan</label><select id="model"></select></p><div id="formulas"></div>
<details><summary>Aturan simulasi dan batas interpretasi</summary><p>Setiap tingkat memuat 10.032 ID yang sama. Di luar URL dan surel yang dikenali, setiap token alfabet Latin dengan minimal tiga huruf dan huruf a, e, i, o, s atau t berpeluang dipilih. Tingkat rendah memilih sepertiga kata yang memenuhi syarat, dibulatkan ke atas. Tiap kata terpilih mengalami satu penggantian angka dan satu penggandaan huruf lain. Tingkat berat memperluas pilihan menjadi dua pertiga dan menambah satu simbol per kata. Seed dasar 42, urutan tetap per ID. Semua kelas mendapat aturan yang sama. Ada 17 ham tanpa perubahan. Hasil ini menggambarkan simulasi tambahan pada test yang sudah dieksplorasi. Kami tidak memilih ulang model.</p></details>
<details><summary>Grafik hasil eksperimen dengan Matplotlib</summary><img src="data:image/png;base64,__PIC1__" alt="FP dan FN per kondisi"><img src="data:image/png;base64,__PIC2__" alt="Total kesalahan per konfigurasi"></details>
</section><small>Kelompok A15, Universitas Mikroskil. Semua hitungan memakai prediksi tersimpan dari notebook 09. Demo berjalan lokal tanpa server atau pelatihan ulang.</small></main>
<script type="application/json" id="payload">__JSON__</script>
<script>
const el=id=>document.getElementById(id), {rows,chosen,ref}=JSON.parse(el('payload').textContent),tags=['Asli','Rendah','Berat'],names=['SVM UTS','Linear SVM UAS','Regresi logistik','LightGBM'],lbl=['Ham','Spam'];
const fmt=(n,d=4)=>n.toLocaleString('id-ID',{minimumFractionDigits:d,maximumFractionDigits:d}),opt=(id,v)=>el(id).replaceChildren(...v.map((x,i)=>new Option(x,i)))
function table(id,headers,values){
 const a=el(id);a.replaceChildren()
 ;[headers,...values].forEach((r,i)=>{let tr=a.insertRow();r.forEach(v=>{let node=document.createElement(i?'td':'th');if(Array.isArray(v)){node.textContent=v[0];node.className=v[1]}else node.textContent=v;tr.append(node)})})
}
function present(id){
 if(!Object.hasOwn(rows[0],id)){el('notfound').textContent='ID di luar test. Contoh sebelumnya masih tampil.';return}
 el('notfound').textContent='';el('sid').value=id
 const y=rows[0][id][0];el('lbl').textContent='ID '+id+'    /    Label asli '+lbl[y].toLowerCase()
 el('sent').replaceChildren()
 const z=rows.map((d,i)=>{const a=document.createElement('div'),b=document.createElement('b'),m=document.createElement('span')
 b.textContent=tags[i];m.textContent=d[id][1];a.append(b,m);el('sent').append(a);return d[id]})
 table('decisions',['Kondisi',names[0],'SVM F2','Regresi logistik F2','LightGBM F2'],z.map((a,i)=>[tags[i],...[a[2],...a.slice(9,12)].map(q=>[lbl[q]+(q===y?' ✓':' ✕'),q===y?'good':'bad'])]))
 table('weights',['Kondisi','Skor lainnya','Kontribusi angka','Total skor','Prediksi'],z.map((a,i)=>[tags[i],fmt(a[12]-a[13]),fmt(a[13]),fmt(a[12]),lbl[a[9]]]))
 const pr=x=>fmt(x*100,3)+'%'
 table('linears',['Model','Kondisi','Bias','Kata','Karakter','Leksikal','Skor','P(spam)'],z.flatMap((a,i)=>[
  ['SVM',tags[i],...[14,15,16,17,12].map(j=>fmt(a[j],5)),'—'],
  ['Regresi logistik',tags[i],...[19,20,21,22,18].map(j=>fmt(a[j],5)),pr(a[23])]]))
 table('boost',['LightGBM','Pohon 1','Jumlah pohon 2–100','Skor','P(spam)'],z.map((a,i)=>[tags[i],...[24,25,26].map(j=>fmt(a[j],5)),pr(a[27])]))
}
el('lookup').onsubmit=e=>{e.preventDefault();present(el('sid').value)}
opt('which',tags);opt('who',names.slice(1));opt('cond',tags);opt('model',names)
el('which').value=2;el('model').value=1
function examples(){
 const i=+el('which').value,j=+el('who').value
 const ids=Object.keys(rows[i]).filter(id=>{let a=rows[i][id],ok=a.slice(9,12).map(v=>v===a[0]);return ok[j]&&ok.filter(Boolean).length===1})
 el('allid').replaceChildren(...ids.map(x=>new Option('ID '+x,x)));el('many').textContent=ids.length+' kasus';el('showcase').disabled=!ids.length
}
el('which').onchange=el('who').onchange=examples
el('showcase').onclick=()=>present(el('allid').value)
for(const [id,label] of [[2005,'free · promosi'],[1534,'free · percakapan'],[1305,'Ham berubah']]){let a=document.createElement('button');a.textContent=label+' ('+id+')';a.onclick=()=>present(id);el('quick').append(a)}
el('quick').insertAdjacentElement('afterend',document.createElement('div')).className='controls'
const uniq=el('quick').nextElementSibling
uniq.style.marginTop='12px';uniq.append('Berat, hanya benar di ')
for(let j=0;j<3;j++){let x=chosen.find(r=>r[0]===2&&r[1]===j);if(x){let a=document.createElement('button');a.textContent=names[j+1]+' ('+x[2]+')';a.onclick=()=>present(x[2]);uniq.append(a)}}
function counts(i,j){
 return [2,3+3*j,4+3*j,5+3*j].map(k=>{let m=[0,0,0,0];for(let a of Object.values(rows[i]))m[2*a[0]+a[k]]++
 const [tn,fp,fn,tp]=m,n=tn+fp+fn+tp,f=2*tp/(2*tp+fp+fn),h=2*tn/(2*tn+fp+fn)
 return {tn,fp,fn,tp,n,f,h,accuracy:(tn+tp)/n,macro_f1:(f+h)/2}})
}
function update(){
 const z=counts(+el('cond').value,el('config').selectedIndex)
 table('summary',['Model','TN','FP','FN','TP','Akurasi','Macro-F1'],z.map((r,i)=>[names[i],r.tn,r.fp,r.fn,r.tp,fmt(100*r.accuracy,2)+'%',fmt(r.macro_f1,6)]))
 const {tn,fp,fn,tp,n,f,h,accuracy,macro_f1}=z[+el('model').value]
 const a=['Akurasi = ('+tn+' + '+tp+') ÷ '+n+' = '+fmt(100*accuracy,2)+'%','F1 spam = '+2*tp+' ÷ ('+2*tp+' + '+fp+' + '+fn+') = '+fmt(f,6),'F1 ham = '+2*tn+' ÷ ('+2*tn+' + '+fp+' + '+fn+') = '+fmt(h,6),'Macro-F1 = ('+fmt(f,6)+' + '+fmt(h,6)+') ÷ 2 ≈ '+fmt(macro_f1,6)]
 el('formulas').replaceChildren(...a.map(v=>{let p=document.createElement('p');p.textContent=v;return p}))
}
for(const block of rows)for(const a of Object.values(block)){
 if(Math.max(Math.abs(a[12]-a[14]-a[15]-a[16]-a[17]),Math.abs(a[18]-a[19]-a[20]-a[21]-a[22]),Math.abs(a[26]-a[24]-a[25]))>1e-7||[12,18,26].some((idx,k)=>Number(a[idx]>0)!==a[9+k]))throw Error('Skor tidak cocok')
}
for(let i=0;i<3;i++)for(let j=0;j<3;j++)counts(i,j).forEach((r,k)=>{
 let t=ref.find(q=>q.kondisi===tags[i].toLowerCase()&&q.config===(k?'F'+j:'UTS')&&q.model===['LinearSVC','LinearSVC','LogisticRegression','LightGBM'][k])
 if(['tn','fp','fn','tp','accuracy','macro_f1'].some(c=>Math.abs(t[c]-r[c])>1e-10))throw Error('Hitungan tidak cocok')
})
el('model').onchange=el('config').onchange=el('cond').onchange=update
examples();present(2005);update();document.documentElement.dataset.checked='ok'
</script></html>"""
for i,name in enumerate(['01_kesalahan.png','02_fitur.png'],1):
    page=page.replace(f'__PIC{i}__',base64.b64encode((out/'grafik'/name).read_bytes()).decode())
page=page.replace('__JSON__',json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
(out/'Demo_A15.html').write_text(page,encoding='utf-8')
print('Demo siap',len(page))
