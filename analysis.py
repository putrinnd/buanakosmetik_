"""Buana Kosmetik - analisis stok & kedaluwarsa. Output: data.json untuk dashboard."""
import pandas as pd, numpy as np, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
TODAY = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else '2026-11-26')  # opsional: python analysis.py 2026-12-01
x = pd.ExcelFile(DATA / 'dataset_dummy_buana_kosmetik.xlsx')
kat, sup, p, b, m, o = [x.parse(s) for s in ['Kategori','Supplier','Produk','Stok_Batch','Stok_Masuk','Stok_Keluar']]
b['Sisa_Hari'] = (b.Tgl_Kedaluwarsa - TODAY).dt.days          # hitung ulang, tidak bergantung TODAY() Excel
p = p.merge(kat, on='Kode_Kategori')
pi = p.set_index('Kode_Produk')
# --- agregat transaksi per produk
piv = o.pivot_table(index='Kode_Produk', columns='Keterangan', values='Jumlah', aggfunc='sum', fill_value=0)
last60 = o[(o.Keterangan=='Penjualan') & (o.Tanggal > TODAY - pd.Timedelta(days=60))].groupby('Kode_Produk').Jumlah.sum()
stok = b.groupby('Kode_Produk').Sisa_Stok.sum()
prod = []
for kode, r in pi.iterrows():
    jual = int(piv.Penjualan.get(kode,0)); rsk=int(piv.Rusak.get(kode,0)); rtr=int(piv.Retur.get(kode,0))
    v = last60.get(kode,0)/60
    s = int(stok.get(kode,0))
    prod.append(dict(k=kode, n=r.Nama_Produk, c=r.Kode_Kategori, s=r.Kode_Supplier, hb=int(r.Harga_Beli), hj=int(r.Harga_Jual),
        min=int(r.Stok_Minimum), st=s, jual=jual, rsk=rsk, rtr=rtr, v=round(float(v),3)))
# --- batch + FEFO risk
rows=[]
bb = b[b.Sisa_Stok>0].sort_values(['Kode_Produk','Tgl_Kedaluwarsa'])
vel = {d['k']:d['v'] for d in prod}
for kode, g in bb.groupby('Kode_Produk'):
    cum = 0
    for _, r in g.iterrows():
        d = int(r.Sisa_Hari); v = vel[kode]
        if d <= 0: risk = int(r.Sisa_Stok)
        else:
            cap = max(0, v*d - cum); risk = int(max(0, r.Sisa_Stok - cap))
        cum += r.Sisa_Stok
        rows.append(dict(b=r.ID_Batch, p=kode, d=d, st=int(r.Sisa_Stok), exp=r.Tgl_Kedaluwarsa.strftime('%d %b %Y'), risk=risk))
mon = o.assign(M=o.Tanggal.dt.strftime('%Y-%m')).pivot_table(index=['M','Kode_Produk'], columns='Keterangan', values='Jumlah', aggfunc='sum', fill_value=0).reset_index()
mon['c'] = mon.Kode_Produk.map(pi.Kode_Kategori)
mon['rev'] = mon.Penjualan * mon.Kode_Produk.map(pi.Harga_Jual)
mg = mon.groupby(['M','c']).agg(j=('Penjualan','sum'), rsk=('Rusak','sum'), rtr=('Retur','sum'), rev=('rev','sum')).reset_index()
out = dict(today=TODAY.strftime('%d %B %Y'), kat=kat.set_index('Kode_Kategori').Nama_Kategori.to_dict(),
           sup=sup.set_index('Kode_Supplier')[['Nama_Supplier','Kota']].apply(lambda r: dict(n=r.Nama_Supplier,k=r.Kota),axis=1).to_dict(),
           prod=prod, batch=rows, mon=mg.to_dict('records'))
js = json.dumps(out, ensure_ascii=False, separators=(',',':'))
(DATA / 'data.json').write_text(js, encoding='utf-8')
(DATA / 'data.js').write_text('const D=' + js + ';\n', encoding='utf-8')   # dibaca langsung oleh index.html
# --- ringkasan ke konsol
B = pd.DataFrame(rows); B['hb']=B.p.map(pi.Harga_Beli)
print('batch aktif',len(B),'| nilai stok',(B.st*B.hb).sum(),'| nilai at-risk',(B.risk*B.hb).sum())
print('expired w/ stock',(B.d<=0).sum(),(B[B.d<=0].st*B[B.d<=0].hb).sum())
print(mg.groupby('M')[['j','rev']].sum().tail(8)); print('total rev',mg.rev.sum())
print('loss%', (o.Keterangan!='Penjualan').mean())
