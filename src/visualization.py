"""Grafik Matplotlib untuk data latih dan hasil evaluasi pada konfigurasi terpilih."""

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

MODELS = ("LinearSVC", "LightGBM", "LogisticRegression")
COLORS = ("#1A3D67", "#00786F", "#AC5816")
CLASSES = ("Ham", "Spam")
TEXT = "#152637"
STYLE = {
    "font.family": "DejaVu Sans", "font.size": 9, "text.color": TEXT,
    "axes.labelcolor": TEXT, "xtick.color": TEXT, "ytick.color": TEXT,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#7B8996", "axes.linewidth": 0.6,
    "xtick.labelsize": 8.2, "ytick.labelsize": 8.2,
    "xtick.major.size": 0, "ytick.major.size": 0,
    "axes.axisbelow": True, "grid.color": "#D8E0E7", "grid.linewidth": 0.5,
    "savefig.facecolor": "white", "savefig.bbox": None,
}


def _integer(value):
    return f"{int(value):,}".replace(",", ".")


def _decimal(value, digits=1):
    return f"{value:.{digits}f}".replace(".", ",")


def _canvas(height):
    """Tata letak dalam poin cetak dengan lebar gambar 6 inci."""
    width = 6 * 72
    fig = plt.figure(figsize=(width / 72, height / 72), dpi=144)

    def panel(x, y, w, h):
        return fig.add_axes([x / width, y / height, w / width, h / height])

    def text(x, y, label, size=9, weight="normal", ha="center", color=TEXT, **kwargs):
        return fig.text(x / width, y / height, label, fontsize=size, ha=ha, va="center",
                        color=color, weight=weight, **kwargs)

    return fig, panel, text


def save(fig, path):
    try:
        fig.savefig(path, dpi=400)
    finally:
        plt.close(fig)


@plt.rc_context(STYLE)
def eda(train, path):
    """Hitung rata-rata dari panjang asli. Kelompok ≥300 hanya untuk histogram."""
    lengths = [train.loc[train.label == i, "teks"].str.len() for i in range(len(CLASSES))]
    max_count = max(map(len, lengths))
    fig, panel, text = _canvas(165)
    text(63, 155, "Jumlah SMS latih", 10, "bold")
    text(304, 155, "Panjang pesan", 10, "bold")
    for i, (values, label, color) in enumerate(zip(lengths, CLASSES, COLORS)):
        y = 109 - 65 * i
        text(3, y + 24, label, 9.5, "bold", "left", color)
        text(123, y + 24, _integer(len(values)), 10, "bold", "right", color)
        ax = panel(3, y, 120, 14)
        ax.barh(0, len(values), color=color, height=1)
        ax.set(xlim=(0, max_count), ylim=(-0.5, 0.5))
        ax.set_axis_off()
        text(3, y - 12, f"Rata-rata {_decimal(values.mean(), 2)} karakter", 8.2, ha="left")

    ax = panel(183, 34, 237, 106)
    for values, label, color in zip(lengths, CLASSES, COLORS):
        counts, edges, _ = ax.hist(values.clip(upper=300), bins=range(0, 311, 10),
                                   color=color, alpha=0.25, histtype="stepfilled")
        ax.stairs(counts, edges, color=color, linewidth=1.25, label=label)
    ceiling = max(4300, ax.get_ylim()[1])
    ticks = range(0, int(ceiling) + 1, 1000)
    ax.set(xlim=(0, 310), ylim=(0, ceiling), ylabel="Jumlah SMS")
    ax.set_yticks(ticks, [_integer(v) for v in ticks])
    ax.set_xticks([0, 50, 100, 150, 200, 250, 305], ["0", "50", "100", "150", "200", "250", "≥300"])
    ax.set_xlabel("Karakter per SMS", labelpad=4)
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="upper right", fontsize=8.3, handlelength=1.4)
    save(fig, path)


@plt.rc_context(STYLE)
def original_figure(scores, path):
    """Baris menunjukkan label asli dan kolom menunjukkan hasil prediksi."""
    rows = scores.set_index("model", verify_integrity=True).loc[list(MODELS)]
    fig, panel, text = _canvas(162)
    text(7, 80, "Label asli", 9, "bold", rotation=90)
    for i, label in enumerate(CLASSES):
        text(44, 104 - 48 * i, label, 8.7, ha="right")
    for k, (model, row) in enumerate(rows.iterrows()):
        x = 50 + k * 130
        text(x + 59, 153, model.replace("LogisticRegression", "Regresi logistik"), 10.2, "bold")
        text(x + 59, 139, f"Akurasi {_decimal(100 * row.accuracy, 2)}%")
        ax = panel(x, 32, 118, 96)
        ax.set(xlim=(0, 2), ylim=(2, 0))
        ax.set_axis_off()
        for n, key in enumerate(("tn", "fp", "fn", "tp")):
            i, j = divmod(n, 2)
            bg, fg = ("#DCEFEA", "#00564D") if i == j else ("#FCE7DD", "#8F311D")
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor=bg, edgecolor="white", linewidth=1.7))
            ax.text(j + 0.5, i + 0.32, key.upper(), fontsize=8.7, color=fg, ha="center", va="center")
            ax.text(j + 0.5, i + 0.66, _integer(row[key]), fontsize=12.6, weight="bold",
                    color=fg, ha="center", va="center")
        for j, label in enumerate(CLASSES):
            text(x + 29.5 + 59 * j, 22, label, 8.7)
    text(239, 7, "Prediksi", 9, "bold")
    save(fig, path)





def pipeline(path):
    """Diagram alir Matplotlib. Dua tahap kiri belajar dan memilih, bagian kanan menilai."""
    cols = [
        ("01   Persiapan", "#183E62", [
            ("SuperSMS", "Baca teks dan label\nBeri ID dari posisi baris"),
            ("Pembersihan", "Periksa duplikat, pola\ndan benturan normalisasi"),
            ("Pembagian", "Pisahkan train, validasi\ndan test seperti di UTS")]),
        ("02   Pelatihan & seleksi", "#00786F", [
            ("Fitur bersama", "Fit pada train, pilih F0–F2\ndi validasi asli"),
            ("Tuning", "Tiga fold di dalam train\nPilih C atau batas daun"),
            ("Model akhir", "Fit ulang, pilih lewat validasi\nKunci ketiga kandidat")]),
        ("03   Evaluasi", "#A74A1E", [
            ("Test asli", "Transformasi dan prediksi\nTanpa pelatihan ulang"),
            ("Dua salinan test", "Rendah dan berat\nPertahankan ID dan label"),
            ("Penjelasan", "Hitung FP, FN dan Macro-F1\nTelusuri skor tiap SMS")])]
    fig, ax = plt.subplots(figsize=(13.6,5.7))
    fig.subplots_adjust(left=.01,right=.99,top=.98,bottom=.02)
    ax.set(xlim=(0,3),ylim=(0,3.8))
    ax.axis("off")
    for i,(head,color,items) in enumerate(cols):
        x = i+.055
        ax.text(x,3.45,head,fontsize=16,color=color,weight="bold")
        ax.plot([x,x+.865],[3.32]*2,color=color,lw=2)
        for k,(title,desc) in enumerate(items):
            y = 3.0-k*1.01
            ax.text(x,y,title,color=TEXT,fontsize=14,weight="bold")
            ax.text(x,y-.12,desc,va="top",color="#374D60",fontsize=12.8,linespacing=1.28)
            if k<2:
                ax.text(x,y-.75,"↓",color=color,fontsize=15,weight="bold")
        if i!=2:
            ax.text(i+.98,3.48,"→",fontsize=18,color=TEXT,ha="center",va="center")
    fig.savefig(path,dpi=175,bbox_inches="tight",facecolor="white")
    plt.close(fig)
