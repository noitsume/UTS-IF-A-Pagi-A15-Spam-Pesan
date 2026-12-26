"""Susun PDF dari keluaran notebook 01–09. Tanpa fit dan tanpa mengedit tabel sumber."""
from pathlib import Path
import csv, json, os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/"results/uji_berpasangan"
E=ROOT/"experiments"
OUT=ROOT/"reports/final_report/A15_Dari_SMS_ke_Keputusan.pdf"
OUT.parent.mkdir(exist_ok=True,parents=True)
W,H=A4
L=46
R=W-L
B=R-L
def read(name,base=D):
    with (base/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))
def select(rows,**keys):
    return [r for r in rows if all(r[k]==str(v) for k,v in keys.items())]
def one(rows,**keys):
    x=select(rows,**keys)
    if len(x)!=1: raise ValueError((keys,len(x)))
    return x[0]
def fmt(x,n=0):
    return f"{float(x):,.{n}f}".replace(",","_").replace(".",",").replace("_",".").replace("-","−")
def signed(x,n=0):
    return ("+" if float(x)>0 else "")+fmt(x,n)
def pct(x,n=2):
    return fmt(100*float(x),n)+"%"
def link(text,url):
    global y
    draw(L,y,text,11,"Bold",teal)
    c.linkURL(url,(L,H-y-3,L+width(text,11,"Bold"),H-y+11),relative=0)
    y+=19
font=Path(os.environ.get("WINDIR","C:/Windows"))/"Fonts"
if (font/"calibri.ttf").exists():
    paths=[font/f for f in ("calibri.ttf","calibrib.ttf","consola.ttf")]
else:
    import matplotlib
    font=Path(matplotlib.get_data_path())/"fonts/ttf"
    paths=[font/f for f in ("DejaVuSans.ttf","DejaVuSans-Bold.ttf","DejaVuSansMono.ttf")]
for key,path in zip(["Text","Bold","Mono"],paths):
    pdfmetrics.registerFont(TTFont(key,str(path)))
black="#142F44"
blue="#214E79"
teal="#056B61"
orange="#9C4219"
grey="#445E71"
light="#ECF4F4"
rule="#CCDBDF"
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle("A15 • Dari SMS ke keputusan | UAS Machine Learning IF2116")
c.setAuthor("Kelompok A15 • IF A Pagi • Universitas Mikroskil")
def width(s,size,f):
    return pdfmetrics.stringWidth(str(s),f,size)
def draw(x,top,s,size=11.8,f="Text",color=black,align="left"):
    c.setFillColor(HexColor(color))
    c.setFont(f,size)
    op={"left":c.drawString,"right":c.drawRightString,"center":c.drawCentredString}[align]
    op(x,H-top,str(s))
def line(x1,x2,top,col=rule,lw=.75):
    c.setStrokeColor(HexColor(col))
    c.setLineWidth(lw)
    c.line(x1,H-top,x2,H-top)
def fill(x,t,w,h,col):
    c.setFillColor(HexColor(col))
    c.rect(x,H-t-h,w,h,fill=1,stroke=0)
def wrap(s,w,size,f):
    lines=[]
    for par in s.split("\n"):
        row=""
        for part in par.split(" "):
            new=(row+" "+part) if row else part
            if width(new,size,f)>w and row:
                lines.append(row)
                row=part
            else: row=new
        lines.append(row)
    return lines
def para(s,size=12.2,lead=16.8,after=10,col=black,f="Text",x=L,w=B):
    global y
    for row in wrap(s,w,size,f):
        draw(x,y,row,size,f,col)
        y+=lead
    y+=after
def small(s):
    para(s,10.9,14,9,grey)
def sub(s):
    global y
    y+=6
    draw(L,y,s,15.4,"Bold",teal)
    y+=22
def cap(s):
    global y
    y+=3
    para(s,11.6,14,5,blue,"Bold")
def box(text,tone="teal",mono=False):
    global y
    bg,fg=("#E8F4F0",teal) if tone=="teal" else ("#FBEFE5",orange)
    f="Mono" if mono else "Bold"
    size=11.5 if mono else 12.7
    items=wrap(text,B-30,size,f)
    h=20+16*len(items)
    fill(L,y-11,B,h,bg)
    fill(L,y-11,3,h,fg)
    for i,s in enumerate(items):
        draw(L+14,y+5+i*16,s,size,f,fg)
    y+=h+13
def table(header,rows,weights,left=(0,),marked=(),height=23,sz=11.3):
    global y
    w=[B*k/sum(weights) for k in weights]
    assert len(w)==len(header)
    top=y-9
    for idx,row in enumerate([header]+rows):
        assert len(w)==len(row)
        ishead=idx==0
        bold=ishead or idx in marked
        bg=black if ishead else "#DBF0EB" if bold else "#F0F5F7" if idx%2==0 else "#FFFFFF"
        fill(L,top,B,height,bg)
        x=L
        for k,s in enumerate(row):
            size=sz-.3 if ishead else sz
            f="Bold" if bold else "Text"
            while width(s,size,f)>w[k]-12:
                size-=.2
            if size<8.5: print("Periksa lebar",no,s,size)
            color="#FFFFFF" if ishead else teal if bold else black
            draw(x+7 if k in left else x+w[k]-7,top+.5*height+.32*size,s,size,f,color,"left" if k in left else "right")
            x+=w[k]
        top+=height
    line(L,R,top)
    y=top+20
def img(path,w=B,gap=10):
    global y
    im=ImageReader(str(path))
    iw,ih=im.getSize()
    h=w*ih/iw
    c.drawImage(im,L+(B-w)/2,H-y-h+8,w,h,mask="auto")
    y+=h+gap
def page(num,section,title,subtitle=None):
    global y,no
    no=num
    c.bookmarkPage(f"p{no}")
    c.addOutlineEntry(title,f"p{no}")
    draw(L,38,"A15     /     IF2116     •     MACHINE LEARNING",10,"Bold",teal)
    draw(R,38,section.upper(),10,"Bold",grey,"right")
    line(L,R,50,teal,1.2)
    y=90
    size=27.6
    while width(title,size,"Bold")>B: size-=.3
    draw(L,y,title,size,"Bold")
    y+=29
    if subtitle: para(subtitle,13.7,18,13,grey)
def end(src):
    global y
    print(no,"akhir",round(y),"sisa",round(794-y))
    if y>800: print("PERIKSA TINGGI",no)
    line(L,R,791)
    draw(L,810,src,9.4,"Text",grey)
    draw(R,810,f"{no:02d}    /    14",10.5,"Bold",teal,"right")
    c.showPage()

names={"LinearSVC":"Linear SVM","LogisticRegression":"Regresi logistik","LightGBM":"LightGBM"}
S,LR,G=names.keys()
tags=["asli","rendah","berat"]
metrics=read("hasil_semua.csv")
def metric(model,tag="asli",conf="F2"):
    return one(metrics,kondisi=tag,config=conf,model=model)
def label(x):
    return "Spam" if int(x) else "Ham"
texts=read("jejak_pesan.csv")
def sms(i,t="asli"):
    return one(texts,id_baris=i,kondisi=t)["teks"]
scored={(int(a["id_baris"]),a["kondisi"]):a for a in read("skor_f2.csv") if int(a["id_baris"]) in [2005,1534,1305,57590,27052,35]}
ranking=read("model_comparison/ranking.csv",E)
decision=json.loads((ROOT/"models/model_config.json").read_text())
if (decision["config"],decision["model"])!=("F2",S):
    raise RuntimeError("Peringkat berubah. Perbarui narasi analisis sebelum menerbitkan PDF.")
rooturl="https://github.com/noitsume/UTS-IF-A-Pagi-A15-Spam-Pesan"
m1=read("baseline/uts_examples.csv",E)
a=metric(S)
page(1,"Proyek akhir   /   IF A Pagi","Apakah samaran bisa mengecoh filter SMS?",
     "Kelompok A15 membandingkan Linear SVM dan regresi logistik dari UTS dengan LightGBM pada SuperSMS. Setiap pesan diuji dalam tiga bentuk.")
for r in [v for v in m1 if "40%" in v["Pesan"]]:
    para(r["Pesan"],14.2,18,1,black,"Mono")
    para("SVM arsip UTS     "+signed(r["skor"],6)+"     →     "+r["prediksi"].upper(),12.8,17,11,teal if r["prediksi"]=="Spam" else orange,"Bold")
para("Dalam percakapan gim, orang bisa menulis 5.TUP1D untuk menyamarkan kata stupid. Pada contoh di atas, tiga penggantian huruf sudah cukup untuk membalik keputusan SVM lama. Apakah ini juga terjadi pada SMS berlabel?")
small("Kedua kalimat diskon adalah input buatan kelompok yang tersimpan di UTS. Tanpa label acuan, keduanya hanya membuka pertanyaan dan tidak masuk perhitungan metrik.")
para("Di UTS, akurasi 99,02% berasal dari validasi 9.955 SMS. Baru di UAS kami menjalankan arsip itu pada 10.032 SMS test dan mendapat 99,45%. Kedua angka berasal dari bagian data yang berbeda.")
sub("Keputusan untuk UAS")
box("Linear SVM dengan F2 dan C = 0,25 dipilih melalui Macro-F1 validasi asli. Di test asli, model ini salah pada "+a["salah"]+" dari "+fmt(a["n"])+" SMS.")
para("Pada dua tingkat samaran, regresi logistik memiliki total kesalahan paling sedikit di antara tiga kandidat F2. LightGBM paling sedikit melewatkan spam pada tingkat berat, dengan konsekuensi paling banyak salah memblokir pesan biasa. Ketiganya menjawab pertanyaan yang berbeda.")
sub("Identitas kelompok")
para("Universitas Mikroskil   •   S-1 Teknik Informatika   •   IF A Pagi   •   IF2116",11.7,16,3)
para("Julian Caesar Eben Ezer Simorangkir   /   231111575\nHoward Farrel Hura   /   231111644\nKevin Luther Kiyosaki Gultom   /   231111131",11.9,16,9)
link("github.com/noitsume/UTS-IF-A-Pagi-A15-Spam-Pesan/tree/UAS",rooturl+"/tree/UAS")
small("Cabang UAS menyimpan proyek kelompok. Paket lokal ini menyatukan evaluasi tiga kondisi. Halaman 14 memuat cara reproduksi dan rujukan.")
end("Sumber pembuka   /   01_data_understanding.ipynb dan arsip UTS 82140d9")

page(2,"Data   /   01–03","Satu ID berarti satu pesan sumber",
     "SuperSMS [1] berisi kolom SMSes dan Labels. ID adalah posisi baris, mulai dari nol. Label 0 berarti ham atau pesan biasa. Label 1 berarti spam.")
para("Kami memeriksa sidik berkas CSV lalu membacanya sebagai cp1252. Normalisasi Unicode NFKC dan perapian spasi mempertahankan angka dan tanda baca. Dari 67.010 baris, 116 gugur saat pembersihan, 606 dikarantina karena pola lintas bagian dan 3 ID train bertabrakan setelah normalisasi ejaan. Tersisa 66.285 SMS.")
splits=read("results/tables/03_split.csv",ROOT)
cap("Tabel 1. Peran setiap bagian setelah pemeriksaan pola")
table(["Bagian","Ham","Spam","Total","Dipakai untuk"],
    [[k,fmt(r["0"]),fmt(r["1"]),fmt(r["All"]),tujuan] for k,slug,tujuan in
     [("Latih","train","Mempelajari fitur dan model"),("Validasi","validation","Memilih fitur dan kandidat"),("Uji","test","Mengukur hasil akhir")]
     for r in [one(splits,split=slug)]],[74,65,65,64,205],left=(0,4))
small("Pembagian awal mengikuti UTS [2]. Pola menyamakan URL dan surel, lalu mengabaikan angka dan karakter di luar a–z. Jika satu pola melintasi bagian, urutan prioritasnya test, validasi, train. Kunci pola tidak dipakai sebagai fitur.")
img(ROOT/"results/figures/01_eda.png",B-12)
cap("Gambar 1. Distribusi dan panjang SMS pada data latih")
para("Rata-rata spam memuat 142,33 karakter dan 2,64 digit. Ham memuat 65,62 karakter dan 0,30 digit. Ini alasan untuk menguji ciri gaya tulisan. Pola tersebut juga menimbulkan risiko saat angka sengaja ditambahkan ke ham.")
small("Seluruh ID mentah dapat ditelusuri ke satu bagian atau catatan pengeluaran. Pemeriksaan lintas bagian memakai teks dan pola. Kemiripan makna antar-SMS masih mungkin tersisa.")
end("Bukti   /   data/processed/pembagian_data.csv dan results/tables/02_eda_train.csv")

page(3,"Representasi   /   03–06","Apa yang masuk ke model?",
     "Pisahkan aturan yang ditulis manusia, statistik yang dipelajari dari teks, dan keputusan yang dipelajari dari label.")
sub("F0     Kata dan potongan karakter")
para("TF-IDF menghitung kata tunggal, pasangan kata, serta potongan 3–5 karakter. Kami menetapkan syarat minimal dua dokumen, batas 10.000 fitur kata dan 15.000 fitur karakter. Kosakata yang lolos dipelajari dari train. Setiap blok dinormalisasi sendiri. Kombinasi kata baru masih dapat berbagi potongan karakter dengan pesan latih.")
sub("F1     Pemulihan ejaan sebelum TF-IDF")
para("Aturan mengubah 0, 1, 3, 4, 5, 7 menjadi o, i, e, a, s, t pada token campuran yang memenuhi syarat. Minimal dua huruf, proporsi huruf ≥40% dan semua digit harus dikenali. Angka murni, satuan tertentu, URL dan surel yang dikenali dilindungi. Huruf ganda dan simbol tidak otomatis dihapus.")
sub("F2     Tambahkan sepuluh ciri gaya")
para("Sebelum pemulihan ejaan, hitung panjang karakter, jumlah kata, rasio kapital, jumlah dan rasio digit, jumlah token campuran, indikator URL, indikator mata uang atau persen, jumlah tanda seru dan tanda tanya. Bagi tiap nilai dengan maksimum absolut kolom itu di train. Sepuluh kolom ini digabung dengan F1.")
box("46.298 baris train × 25.010 kolom F2. Label dan ID disimpan terpisah dari matriks masukan.")
sub("Di mana training terjadi?")
para("features.fit_transform(train.teks) membangun kamus, IDF dan skala dari teks train. classifier.fit(X, train.label) menggunakan label untuk mempelajari bobot atau struktur pohon. Saat menerima SMS baru, transform memakai statistik tadi dan predict memakai model yang sudah dilatih.")
para("Contohnya, aturan menghitung panjang pesan bisa ditulis tanpa label. Namun seberapa jauh panjang pesan ikut menaikkan atau menurunkan skor dipelajari melalui fit. Karena itu, kode prediksi dapat berjalan tanpa membuka kembali seluruh data train.")
small("TF-IDF mengikuti scikit-learn [3]. Istilah F1 pada konfigurasi berbeda dari F1-score. F0 adalah baseline UAS dengan batas kosakata baru. SVM arsip UTS memakai C = 1, batas 30.000 kata dan 50.000 karakter, serta 46.301 SMS train.")
end("Kode   /   src/feature_engineering.py dan src/models.py")

page(4,"Pelatihan   /   04–08","Mengapa bobot perlu dipelajari?",
     "Kata free ada di 2.746 spam dan 562 ham pada train. Satu aturan “jika ada free, beri label spam” akan salah pada semua 562 ham itu.")
sub("Linear SVM mencari batas pemisah")
para("Skor s adalah intersep ditambah jumlah nilai fitur dikali bobot. Ubah label menjadi t = +1 untuk spam dan −1 untuk ham. LinearSVC [4] memberi kerugian max(0, 1 − t × s)². Spam dengan skor +0,2 sudah benar, tetapi penaltinya 0,64. Pada +1,2 penaltinya nol. Semakin dekat ke sisi yang salah, semakin besar dorongan untuk memperbaiki skor.")
para("Sesudah fit, 6.972 baris train memiliki t × s < 1. Baris ini masih menyumbang penalti data. Penalti L2 juga membatasi besarnya bobot dan intersep. C yang lebih kecil berarti pembatasan relatif lebih kuat.")
sub("Regresi logistik mempelajari peluang")
para("Skor z memakai bobot tersendiri. Peluang spam p = 1 / (1 + exp(−z)). Kerugian spam = −ln(p), kerugian ham = −ln(1−p). Kesalahan yang sangat yakin mahal. Solver lbfgs meminimalkan log loss ditambah penalti L2 pada bobot. Prediksi positif ketika p > 0,5 [5].")
cost=read("biaya_bobot_free.csv")
cap("Tabel 2. Perubahan biaya train ketika hanya bobot kata free digeser")
rows=[]
for v in ["balik tanda","nol","hasil fit","dua kali"]:
    b1,b2=[one(cost,model=k,perlakuan=v) for k in [S,LR]]
    rows.append([v.capitalize(),fmt(b1["bobot"],5),signed(b1["delta_objektif"],4),fmt(b2["bobot"],5),signed(b2["delta_objektif"],4)])
table(["Bobot free","w SVM","Δ biaya SVM","w logistik","Δ biaya logistik"],rows,[104,81,100,88,110],marked=(3,))
para("Setiap percobaan mempertahankan label, intersep dan semua bobot lain. Hitung selisih jumlah kerugian ditambah perubahan w²/(2C). Ketiga perubahan menaikkan biaya di kedua model. Bandingkan hanya di dalam satu model.")
para("Ketika sebuah spam masih mendapat skor terlalu rendah, fitur aktif pada SMS itu mendorong skor naik. Pada ham yang skornya terlalu tinggi, arahnya terbalik. Pengaruh setiap SMS berubah seiring perubahan skor. Solver mencari kompromi di seluruh data train.")
small("Tabel 2 adalah pemeriksaan lokal sesudah fit. Solver sebenarnya memperbarui banyak bobot bersama sampai memenuhi syarat berhenti. Empat nilai ini tidak membuktikan optimum eksak.")
end("Bukti   /   latih_per_id.csv, biaya_bobot_free.csv dan objektif_train.csv")

page(5,"Desain eksperimen   /   06–08","Tiga keputusan dengan data yang berbeda",
     "Kami memilih satu paket fitur bersama, mencari parameter tiap kandidat, lalu menetapkan satu model akhir. Pemilihan selesai sebelum pengujian samaran.")
feat=read("feature_experiments/feature_ranking.csv",E)
cap("Tabel 3. Macro-F1 validasi asli sebelum tuning")
table(["Fitur","SVM","Logistik","LightGBM","Rata-rata"],
      [[r["config"]]+[fmt(r[k],6) for k in [S,LR,G,"mean_macro_f1"]] for r in feat],
      [70,100,100,100,100],marked=(1,),height=21)
small("Awalnya kedua model linear memakai C = 1 dan LightGBM maksimal 31 daun. Rerata tertinggi memilih F2 sebagai masukan bersama. Jika seri, pilih paket paling sederhana.")
grid=read("hyperparameter_tuning/grid.csv",E)
def gridscore(m,value):
    return next(r["macro_f1"] for r in grid if r["model"]==m and list(json.loads(r["params"]).values())[0]==value)
cap("Tabel 4. Macro-F1 rata-rata tiga fold train untuk setiap nilai yang dicoba")
table(["Model","Pilihan 1","Pilihan 2","Pilihan 3"],[[names[k]]+
      [("C " if k!=G else "Daun ")+str(v).replace(".",",")+"   /   "+fmt(gridscore(k,v),6) for v in ([1,0.25,4] if k!=G else [31,15,63])]
      for k in names],[102,132,132,132],height=22,sz=10.7)
small("Setiap kombinasi mempelajari ulang kamus, IDF dan skala hanya dari dua fold latih. Fold ketiga memeriksa hasil. Kelompok pola tidak dipecah. Tiga model × tiga nilai × tiga fold menghasilkan 27 fit. Pilih rerata tertinggi per baris, jika seri pilih entri pertama.")
small("Contoh SVM dengan C = 0,25. Macro-F1 per fold 0,99005149, 0,99107870 dan 0,99066577. Jumlahkan ketiganya lalu bagi tiga untuk mendapat 0,990599 setelah pembulatan.")
cap("Tabel 5. Peringkat akhir dari 9.955 SMS validasi asli")
pars={S:"C = 0,25",LR:"C = 4",G:"31 daun"}
table(["Kandidat","Parameter","FP","FN","Salah","Macro-F1"],
      [[names[r["model"]],pars[r["model"]],r["fp"],r["fn"],int(r["fp"])+int(r["fn"]),fmt(r["macro_f1"],6)] for r in ranking],
      [124,88,50,50,62,97],left=(0,1),marked=(1,),height=22)
para("Setelah dilatih ulang pada seluruh train, Linear SVM unggul 0,000518 Macro-F1 atas LightGBM. SVM memblokir 13 ham lebih sedikit tetapi meloloskan 8 spam lebih banyak. Prioritas saat seri adalah FP lebih sedikit, lalu nama model.")
small("LightGBM memiliki rerata CV tertinggi di tabel 4. CV memilih parameter per kandidat. Tabel 5 memilih model pada satu set validasi bersama. Validasi sudah membantu memilih fitur, sehingga performa validasi bisa optimistis.")
end("Bukti   /   experiments/feature_experiments, hyperparameter_tuning dan model_comparison")

page(6,"Interpretasi   /   09","Kata yang sama, dua keputusan",
     "Setiap model menerima vektor fitur. Kata free muncul sekali pada tiap SMS berikut. Keduanya berasal dari test dan tidak masuk train kandidat UAS.")
for code in [2005,1534]:
    para("ID "+str(code)+"    /    "+label(scored[code,"asli"]["label"])+"    •    "+sms(code),12.4,16,7,blue,"Bold")
sub("Dari satu kemunculan ke satu nilai fitur")
para("DF adalah jumlah SMS train yang memuat kata itu. TF efektif = 1 + ln(jumlah kemunculan). Di sini TF = 1 dan DF = 3.308. IDF = 1 + ln(46.299 / 3.309) = 3,63847. Bagi TF × IDF dengan panjang vektor kata sebelum normalisasi L2. Pada ID 2005, hasilnya 3,63847 / 21,48437 = 0,16935.")
tf=read("jejak_tfidf.csv")
terms=read("jejak_kontribusi.csv")
cap("Tabel 6. Kontribusi satu kata pada skor SVM, x dikali w")
table(["ID","Pembagi L2","x free","w free","Kontribusi","Skor total"],
    [[i,fmt(q["pembagi"],5),fmt(q["x"],5),fmt(r["w_svm"],5),signed(r["kontribusi_svm"],5),signed(scored[i,"asli"]["svm_skor"],5)]
     for i in [2005,1534] for q in [one(tf,id_baris=i,kondisi="asli",term="free")]
     for r in [one(terms,id_baris=i,kondisi="asli",fitur="kata|free")]],
    [52,92,75,75,96,87])
small("Bobotnya sama. Kontribusi free justru sedikit lebih tinggi pada ham. Pembagi L2 bergantung pada seluruh kata dan pasangan kata dalam pesan.")
cap("Tabel 7. Skor lengkap kedua model linear")
rows=[]
for z,title in [("svm","SVM"),("lr","Logistik")]:
    for i in [2005,1534]:
        v=scored[i,"asli"]
        rows.append([title+" · "+str(i)]+[signed(v[z+"_"+q],4) for q in ["bias","kata","karakter","leksikal","skor"]]+[label(float(v[z+"_skor"])>0)])
table(["Model · ID","Bias","Kata","Karakter","Gaya","Skor","Label"],rows,[108,65,65,75,65,69,62],sz=10.8,height=22)
para("SVM memberi ID 2005 skor positif karena gabungan 111 fitur aktif mengimbangi bias negatif. Pada 1534, jumlah seluruh kontribusi terlalu kecil. Regresi logistik menghasilkan peluang spam 98,73% dan 2,60% untuk kedua SMS itu.")
small("Bias adalah skor saat semua fitur nol. Skor SVM adalah nilai keputusan, bukan persentase. Besar skor mentah kedua model tidak sebanding. Perhitungan memakai presisi penuh sebelum pembulatan.")
end("Bukti   /   jejak_tfidf.csv, jejak_kontribusi.csv dan skor_f2.csv")

page(7,"Interpretasi   /   09","Bagaimana LightGBM membaca ID 2005?",
     "Satu pohon memilih satu daun. Pohon berikutnya memperbaiki skor yang sudah ada. Hasil akhir adalah penjumlahan nilai daun dari 100 pohon.")
para("Saat fit, model mulai dari proporsi spam train, p₀ = 18.117 / 46.298. Dari gradien dan kelengkungan log loss, LightGBM memilih pemisahan yang paling mengurangi perkiraan kerugian, lalu mengembangkan daun dengan perbaikan terbesar [6].")
small("Konfigurasi memakai laju belajar 0,12, maksimal 31 daun per pohon, minimum 30 contoh per daun, 31 bin, serta 15% fitur per pohon. Batas daun dipilih lewat CV.")
path=select(read("jejak_jalur.csv"),id_baris=2005,kondisi="asli",pohon=1)
cap("Tabel 8. Jalur nyata ID 2005 pada pohon pertama")
table(["Fitur","Nilai x","Ambang","Cabang","SMS di simpul"],
      [[r["fitur"].replace("|"," / "),fmt(r["nilai"],6),fmt(r["ambang"],6),r["arah"],fmt(r["n_train"])] for r in path],
      [142,84,84,72,105],height=23)
small("Nilai ≤ ambang bergerak ke kiri. Potongan lima karakter offer terdapat di dalam offers. Nilainya lebih besar dari ambang sehingga SMS masuk cabang kanan. Pada 1534 nilainya nol dan cabangnya kiri.")
sub("Hitung kembali nilai daun 9")
leaf=one(read("daun_pertama.csv"),daun=9)
para("Daun ini menampung "+leaf["n"]+" SMS train, termasuk "+leaf["spam"]+" spam. Dengan q = 168/187, penyesuaian pertama diperoleh dari 0,12 × (q − p₀) / (p₀ × (1 − p₀)). Rumus ini berlaku untuk putaran pertama konfigurasi biner tanpa bobot kelas dan tanpa penalti daun.")
v=scored[2005,"asli"]
box("Skor awal "+fmt(leaf["awal"],6)+" + koreksi "+fmt(leaf["koreksi"],6)+" = "+fmt(leaf["model"],6)+".\nTambah 99 daun berikutnya dengan jumlah "+fmt(v["lgb_lain"],6)+".\nSkor akhir "+fmt(v["lgb_skor"],6)+" menghasilkan peluang spam "+pct(v["lgb_p"])+".")
para("Setiap daun berikutnya memakai kesalahan yang tersisa pada putarannya. Skor awal sudah masuk pohon pertama. Menambahkannya lagi atau menghitung suara terbanyak akan memberi perhitungan yang keliru.")
para("Pada versi berat, o*ff3rss tidak lagi memuat potongan offer sesudah normalisasi. Nilainya nol dan jalurnya beralih ke kiri hingga daun 0. Total skor 100 pohon turun ke −0,01286. Perubahan pohon pertama hanya menjelaskan sebagian selisih.")
small("Notebook mencocokkan semua nilai pohon pertama dengan statistik train, lalu memeriksa jumlah nilai daun seluruh pohon pada tiap SMS F2.")
end("Bukti   /   daun_pertama.csv, jejak_jalur.csv dan jejak_daun.csv")

page(8,"Evaluasi   /   09","Dari 10.032 prediksi ke satu angka",
     "Beri label pada setiap SMS asli, kemudian bandingkan dengan label sumber. Sel yang benar berada di diagonal. Satu ID masuk tepat satu sel per model.")
img(ROOT/"results/figures/02_original.png",B)
cap("Gambar 2. Matriks kesalahan pada test asli dengan fitur F2")
small("TN adalah ham benar, TP spam benar, FP ham yang salah diblokir, FN spam yang lolos. Urutan baris mengikuti label asli dan kolom mengikuti prediksi.")
sub("Perhitungan Linear SVM")
para("Benar = 6.172 + 3.809 = 9.981. Salah = 15 + 36 = 51. Maka akurasi = 9.981 / 10.032 = 99,4916%. Presisi spam = 3.809 / (3.809 + 15). Recall spam = 3.809 / (3.809 + 36). F1 adalah rerata harmonik presisi dan recall.")
box("F1 spam   =   7.618 / (7.618 + 15 + 36)   =   "+fmt(a["f1_spam"],6)+"\nF1 ham     =   12.344 / (12.344 + 15 + 36)   =   "+fmt(a["f1_ham"],6)+"\nMacro-F1   =   (F1 spam + F1 ham) / 2   =   "+fmt(a["macro_f1"],6))
small("Kedua kelas mendapat bobot sama pada Macro-F1. Simpan angka penuh saat menghitung dan bulatkan hasil akhirnya. F1-score yang tinggi tidak memberitahu berapa pesan biasa yang diblokir.")
sub("Apa arti selisih satu kesalahan?")
para("Dari 10.032 ID, SVM dan regresi logistik sama-sama benar 9.975 kali dan sama-sama salah 46 kali. Pada 6 ID hanya SVM benar di antara keduanya, pada 5 ID hanya regresi logistik benar. Selisih totalnya satu SMS meski keputusan mereka berbeda pada 11 SMS.")
end("Bukti   /   prediksi.csv, hasil_semua.csv dan selisih.csv")

page(9,"Uji ketahanan   /   09","Satu SMS, tiga bentuk ejaan",
     "Setelah model terkunci, kami membuat dua salinan test tanpa mengubah label. Aturan hanya membaca teks dan ID. Ham dan spam diperlakukan sama.")
for tag in tags:
    z=one(texts,id_baris=2005,kondisi=tag)
    para(tag.capitalize()+"    /    ID 2005    •    "+z["kata_diubah"]+" dari "+z["layak"]+" kata layak diubah",11.6,15,1,teal,"Bold")
    para(z["teks"],12.3,17,9,black,"Mono")
sub("Aturan yang bisa diulang")
para("Abaikan URL dan surel yang dikenali. Ambil kata alfabet ASCII minimal tiga huruf dengan salah satu huruf a, e, i, o, s, t. Acak urutannya dengan seed 42 × 1.000.000 + ID. Gunakan urutan yang sama untuk kedua tingkat.")
para("Rendah memilih sepertiga kata layak, dibulatkan ke atas. Pada tiap kata terpilih, ganti satu huruf dengan angka 4, 3, 1, 0, 5 atau 7 sesuai urutan huruf tadi, lalu gandakan satu huruf lain. Berat memperluas pilihan menjadi dua pertiga dan menyisipkan satu simbol per kata berupa titik, garis bawah, tanda hubung atau bintang.")
cap("Tabel 9. Cakupan pengujian, dengan 6.187 ham dan 3.845 spam per kondisi")
table(["Kondisi","ID","SMS berubah","Ham berubah","Spam berubah","Kata diubah"],
   [[r["kondisi"].capitalize()]+[fmt(r[k]) for k in ["n","berubah","ham_berubah","spam_berubah","kata_diubah"]] for r in read("audit.csv")],
   [74,60,95,92,99,88],height=21)
small("Sebanyak 17 ham tidak memiliki kata layak dan tetap dihitung. Tiga kondisi menghasilkan 30.096 baris dari 10.032 ID unik. Label diwarisi dari sumber. Kesetaraan makna setiap salinan belum diperiksa manusia.")
sub("Mengapa salinan tidak masuk train?")
para("Pertanyaannya adalah apakah model yang sudah dilatih tetap bekerja ketika ejaan berubah. Memasukkan salinan test ke train membocorkan isi evaluasi. Untuk menguji manfaat augmentasi, pisahkan dahulu datanya lalu buat variasi hanya dari train. Itu pertanyaan berbeda.")
end("Protokol   /   src/uji_berpasangan.py dan data/processed/uji_berpasangan/")

page(10,"Perbandingan   /   09","Spam lolos dan ham salah blokir",
     "Semua kandidat UAS di bawah memakai F2. Arsip SVM UTS memberi titik pembanding historis dengan data latih, kosakata dan parameter lamanya.")
cap("Tabel 10. Akurasi dan Macro-F1 pada seluruh ID, per kondisi dan model")
rows=[]
for tag in tags:
    for k,f in [(S,"UTS"),(S,"F2"),(LR,"F2"),(G,"F2")]:
        r=metric(k,tag,f)
        rows.append([tag.capitalize(),names[k] if f=="F2" else "Arsip UTS",r["fp"],r["fn"],r["salah"],pct(r["accuracy"]),fmt(r["macro_f1"],6)])
table(["Kondisi","Model","FP","FN","Salah","Akurasi","Macro-F1"],rows,[76,121,45,45,54,76,86],left=(0,1),height=18.9,sz=10.8)
img(D/"grafik/01_kesalahan.png",B-8,6)
para("Pada tingkat berat, regresi logistik salah 8 kali lebih sedikit daripada SVM. Ada 18 ham lebih sedikit diblokir, dengan tambahan 10 spam lolos. LightGBM melewatkan 2 spam lebih sedikit daripada SVM, tetapi salah memblokir 54 ham lebih banyak.",11.8,15.8,7)
small("Lihat perubahan per ID. Pada SVM, FN berat = 36 awal + 8 baru − 22 pulih = 22. FP berat = 15 awal + 102 baru − 2 pulih = 115. Total kesalahan naik karena banyak ham beralih menjadi spam.")
end("Bukti   /   hasil_semua.csv, selisih.csv dan perubahan.csv")

page(11,"Perbandingan fitur   /   09","Siapa yang terbantu oleh fitur leksikal?",
     "F0 dan F1 adalah pembanding. Setiap konfigurasi dilatih ulang dengan parameter pilihan F2 untuk model itu. Tidak ada tuning khusus untuk F0 atau F1.")
img(D/"grafik/02_fitur.png",B,6)
cap("Tabel 11. Perubahan jumlah kesalahan saat F1 diganti F2")
delta=read("delta_F2_minus_F1.csv")
table(["Kondisi","SVM","Logistik","LightGBM"],
     [[k.capitalize()]+[signed(one(delta,kondisi=k,model=m)["salah"]) for m in names] for k in tags],
     [118,106,115,120],height=22)
small("Angka negatif berarti kesalahan berkurang. Hasil asli membaik untuk ketiganya. Pada samaran rendah hanya regresi logistik yang membaik. Pada tingkat berat ketiganya membaik.")
sub("Ada harga untuk menangkap lebih banyak spam")
para("Pada tingkat berat, penambahan ciri leksikal menurunkan FN LightGBM dari 231 ke 20, tetapi FP naik dari 13 ke 169. Perubahannya bersih 55 kesalahan lebih sedikit. Pada SVM, 133 FN berkurang dan 101 FP bertambah. Pada regresi logistik, 158 FN berkurang dan 78 FP bertambah.")
para("Normalisasi juga punya peran. Di tingkat berat, SVM F0 membuat 254 kesalahan, F1 membuat 169, lalu F2 membuat 137. F1 membantu memulihkan sebagian huruf yang diganti angka. Duplikasi dan simbol dapat tetap memecah kata.")
small("Perbandingan ini mencakup perubahan parameter internal setelah pelatihan ulang. Dua kondisi samaran sekaligus mengubah cakupan kata dan keberadaan simbol. Efek simbol saja tidak bisa disimpulkan.")
end("Bukti   /   delta_F2_minus_F1.csv dan hasil_semua.csv")

page(12,"Analisis kesalahan   /   09","Ketika hanya satu model yang benar",
     "Ketiga contoh asli berikut ditentukan setelah penilaian. Masing-masing memperlihatkan satu kandidat F2 yang cocok dengan label dataset. Isinya ditampilkan utuh.")
for i,m in [(57590,S),(27052,LR),(35,G)]:
    s=scored[i,"asli"]
    para(f"ID {i}      /      Label sumber {label(s['label']).lower()}      /      Hanya {names[m]} benar",12.4,15,2,teal,"Bold")
    para(sms(i),12.4,16,2,black)
    small("Skor SVM "+signed(s["svm_skor"],5)+"      •      P(spam) logistik "+pct(s["lr_p"])+"      •      P(spam) LightGBM "+pct(s["lgb_p"]))
para("Pada ID 27052, skor SVM sangat dekat dengan nol. Regresi logistik sedikit melampaui 50%. ID 35 terdengar informatif tetapi label sumbernya spam. Evaluasi mengukur kecocokan dengan label, tanpa mengklaim niat pengirim atau mengganti label yang meragukan.")
cap("Tabel 12. Jumlah kasus saat dua model lain sama-sama salah")
uniq=read("jumlah_unik.csv")
table(["Kondisi","Hanya SVM","Hanya logistik","Hanya LightGBM"],
      [[k.capitalize()]+[one(uniq,kondisi=k,hanya_benar=m)["n"] for m in names] for k in tags],
      [108,95,122,134],height=21)
small("Total 118 pasangan ID dan kondisi. Indikator ini mengabaikan kasus ketika dua model benar atau ketiganya salah. Banyak keberhasilan unik tidak menjamin total kesalahan rendah.")
sub("Satu ham yang ikut terkena dampak")
para("ID 1305    /    "+sms(1305)+"\nBerat    /    "+sms(1305,"berat"),11.5,15,5,blue,"Bold")
para("SVM berubah dari −0,61875 menjadi +0,15148. Jumlah digit, rasio digit dan jumlah token campuran menyumbang +0,40822 pada versi berat. Tanpa tiga suku itu, skor aritmetisnya −0,25674 dengan bobot lain tetap. LightGBM tetap memprediksi ham.",11.7,15,4)
end("Bukti   /   hanya_satu_benar.csv, jumlah_unik.csv dan semua_error_F2.csv")

page(13,"Kesimpulan   /   A15","Kapan tiap model bekerja paling baik?",
     "Gunakan Linear SVM F2 dengan C = 0,25 sebagai hasil pemilihan UAS. Kriteria yang ditetapkan adalah Macro-F1 validasi SMS asli.")
sub("Linear SVM     /     paling sedikit salah pada test asli")
para("Di antara kandidat F2, SVM memblokir paling sedikit ham asli. Selisih total kesalahan dengan regresi logistik hanya satu SMS. Ketika angka ditambahkan ke ham, sumbangan ciri gaya dapat mendorong skor melewati nol. Skornya bukan peluang terkalibrasi.")
sub("Regresi logistik     /     total salah terendah pada samaran")
para("Pada dua tingkat simulasi, regresi logistik menghasilkan Macro-F1 tertinggi. Dibanding SVM pada tingkat berat, lebih banyak ham terlindungi tetapi 10 spam tambahan lolos. Kedua model linear menjumlahkan kontribusi fitur, sehingga interaksi yang tidak direpresentasikan bisa terlewat.")
sub("LightGBM     /     paling sedikit spam lolos pada tingkat berat")
para("Pohon dapat memisahkan kombinasi ciri melalui ambang berurutan. Namun, perubahan kecil bisa memindahkan jalur. Pada ID 2005, peluang spam turun dari 97,09% menjadi 49,68%. Pada tingkat berat, 169 ham salah diblokir. Pilihan ini memiliki konsekuensi nyata bagi pesan biasa.")
img(ROOT/"results/figures/05_pipeline.png",B-18,4)
cap("Gambar 5. Tahap pemilihan selesai sebelum tiga kondisi dinilai")
small("Test sudah pernah dieksplorasi di versi sebelumnya. Ini evaluasi ulang deskriptif. Satu seed, data SuperSMS berbahasa Inggris dan aturan yang beririsan dengan pemulihan angka membatasi generalisasi ke chat nyata atau pesan berbahasa Indonesia.")
end("Alur   /   notebooks/01_data_understanding.ipynb hingga 09_final_model_evaluation.ipynb")

page(14,"Reproduksi   /   Rujukan","Cara memeriksa setiap hasil",
     "Gunakan Python 3.12 dan lingkungan terpisah. Dari akar paket, pasang dependensi sesuai requirements.txt. Jalankan seluruh notebook melalui runner.")
box("python -m pip install -r requirements.txt\npython reproducibility/run_all.py\npython reproducibility/run_all.py --verify",mono=True)
para("Perintah kedua menjalankan 01–09, mengaudit hasil, lalu membuat demo offline. Perintah terakhir hanya memeriksa artefak. Untuk memeriksa satu pesan, jalankan notebook 09 dan ubah ID serta KONDISI di bagian 9. Lokasi berkas bukti tanpa awalan di kaki halaman adalah results/uji_berpasangan/.")
sub("Apa yang diperiksa?")
para("Cek seluruh 67.010 ID, keutuhan kelompok pola, 27 hasil fold, pemilihan validasi dan hash model tersimpan. Bentuk ulang ketiga input. Bandingkan prediksi baru dengan CSV untuk arsip dan sembilan kombinasi UAS. Ada 300.960 keputusan, bukan sebanyak itu pesan independen.")
para("Susun ulang 90.288 skor F2 dari bobot atau nilai daun. Hitung semua matriks kesalahan dari label. Simpan seluruh 118 kasus ketika satu kandidat benar. Langkah ini dapat mendeteksi ketidakcocokan. Rerun tidak bisa menyingkirkan kemungkinan bahwa hasil test terdahulu memengaruhi desain.")
sub("Sumber dan implementasi")
small("Tautan berikut dapat diklik. Angka eksperimen berasal dari notebook A15. Aturan samaran merupakan desain kelompok.")
for text,url in [
    ("[1]  Salman, Ikram & Kaafar (2024). Investigating Evasive Techniques in SMS Spam Filtering.", "https://ieeexplore.ieee.org/document/10431737"),
    ("       Super SMS Dataset, repositori penelitian", "https://github.com/smspamresearch/spstudy"),
    ("[2]  Kelompok A15. Repositori UTS dan UAS, cabang UAS", rooturl+"/tree/UAS"),
    ("[3]  Scikit-learn. Representasi teks dan pembobotan TF-IDF", "https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting"),
    ("[4]  Scikit-learn. LinearSVC, squared hinge dan intersep", "https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html"),
    ("[5]  Scikit-learn. Regresi logistik biner dan fungsi kerugian", "https://scikit-learn.org/stable/modules/linear_model.html#logistic-regression"),
    ("[6]  LightGBM. Pertumbuhan pohon, pemilihan daun dan pemisahan", "https://lightgbm.readthedocs.io/en/stable/Features.html"),
    ("       LightGBM. Model biner dan skor awal", "https://github.com/lightgbm-org/LightGBM/blob/master/src/objective/binary_objective.hpp"),
    ("       LightGBM. Perhitungan nilai daun", "https://github.com/lightgbm-org/LightGBM/blob/master/src/treelearner/feature_histogram.hpp")]:
    link(text,url)
small("Bantuan AI digunakan untuk penataan kode, pemeriksaan dan penyusunan penjelasan. Seluruh grafik dihitung dan digambar melalui Matplotlib dari keluaran eksperimen.")
end("Versi pustaka   /   reproducibility/environment.txt     •     Aturan   /   experiment_config.json")
c.save()


