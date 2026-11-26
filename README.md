# Buana Kosmetik – Dashboard Stok & Kedaluwarsa

Dashboard statis (HTML/CSS/JS) untuk memantau batch mendekati kedaluwarsa (FEFO), prediksi permintaan,
kualitas supplier, dan rencana aksi. Data dummy, tanggal acuan 26 November 2026.

## Membuka di VS Code
1. File → Open Folder → pilih folder `buana-kosmetik`.
2. Pasang ekstensi yang direkomendasikan (Live Server).
3. Klik kanan `index.html` → **Open with Live Server** (atau klik dua kali `index.html` untuk membukanya di browser).

Chart.js sudah disertakan lokal (`assets/vendor`), jadi hanya font Google yang butuh internet (ada font cadangan).

## Struktur
```
index.html            halaman utama
css/style.css         gaya
js/app.js             logika dashboard (FEFO, grafik, tabel, laporan)
data/data.js          data hasil analisis (dimuat oleh index.html)
data/data.json        data yang sama dalam format JSON
data/dataset_dummy_buana_kosmetik.xlsx   data sumber
analysis.py           Excel -> data/data.js dan data.json
scripts/make_images.py  pembuat gambar ilustrasi
assets/images/        hero.svg, cat-K01..K06.svg
assets/vendor/        Chart.js 4.4.1
```

## Mengganti dengan foto asli
Taruh foto dengan **nama yang sama tetapi berekstensi .jpg** di `assets/images/`:
`hero.jpg` (rasio 4:3), `cat-K01.jpg` … `cat-K06.jpg` (rasio 4:3).
Jika file .jpg ada, dashboard memakainya otomatis; jika tidak, memakai ilustrasi .svg.

| Kode | Kategori |
|------|----------|
| K01 | Perawatan Wajah |
| K02 | Make Up |
| K03 | Perawatan Rambut |
| K04 | Perawatan Tubuh |
| K05 | Parfum |
| K06 | Perawatan Bibir |

## Menghitung ulang data
```
pip install -r requirements.txt
python analysis.py              # memakai tanggal 2026-11-26
python analysis.py 2026-12-01   # tanggal acuan lain
```
Lalu muat ulang halaman. Tidak perlu lagi menyisipkan JSON ke template.
