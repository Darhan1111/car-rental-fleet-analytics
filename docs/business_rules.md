# Business Rules / Aturan Bisnis — "RentaKu" (fictional)

> **EN:** All data is synthetic, generated from business rules based on my domain experience in the car rental industry. No company data was used. Every number below is an *assumption* coded in `ingestion/generate_data.py` (`CONFIG`), seed 42.
>
> **ID:** Semua data bersifat sintetis, dibuat dari aturan bisnis berdasarkan pengalaman saya di industri rental mobil. Tidak ada data perusahaan yang dipakai. Semua angka di bawah adalah *asumsi* yang ada di `ingestion/generate_data.py` (`CONFIG`), seed 42.

## 1. Business overview / Gambaran bisnis
| | EN | ID |
|---|---|---|
| Customers | 100% retail (employees, business owners, freelancers) | 100% perorangan (karyawan, wiraswasta, freelancer) |
| Service | Self-drive (no driver) | Lepas kunci |
| Contract | Monthly (1–9 months) or yearly (12/24 months) | Bulanan (1–9 bulan) atau tahunan (12/24 bulan) |
| Channels | Website 30%, WhatsApp 45%, mobile app 25% | Website 30%, WhatsApp 45%, aplikasi 25% |
| Period | Jan 2022 – Nov 2026, as-of date 2026-11-30 | Jan 2022 – Nov 2026, tanggal acuan 30-11-2026 |
| Fleet | ±2,500 units over the period, 11 models, 7 branches | ±2.500 unit sepanjang periode, 11 model, 7 cabang |

## 2. Pricing & discounts / Tarif & diskon
**EN:** Each contract's monthly rate is drawn between the model's min–max rate, then adjusted by:
- **Branch price index** (e.g. Bali 1.10, Bandung 0.95)
- **Car age**: −2.5% per year of age (older cars are cheaper to rent)
- **Yearly discount**: yearly contracts are **12% cheaper per month** (in exchange for a longer commitment)
- Rounded to the nearest Rp 50,000. Yearly contracts are more common for MPVs (40%) than other classes (30%).

**ID:** Tarif bulanan tiap kontrak diambil di antara tarif min–max model, lalu disesuaikan dengan: indeks harga cabang, umur mobil (−2,5% per tahun), dan **diskon tahunan 12%** per bulan. Dibulatkan ke Rp 50.000. Kontrak tahunan lebih sering dipilih untuk MPV (40%) dibanding kelas lain (30%).

| Model | Class | Rate / month (Rp) | Assumed OTR price (Rp) | Fleet share |
|---|---|---|---|---|
| Daihatsu Ayla | LCGC | 4.5 – 5.0 jt | 150 jt | 8% |
| Toyota Agya | LCGC | 5.0 – 7.0 jt | 170 jt | 10% |
| Toyota Calya | LCGC | 5.5 – 6.0 jt | 170 jt | 10% |
| Honda Brio | City Car | 5.8 – 6.5 jt | 185 jt | 10% |
| Toyota Avanza | MPV | 5.2 – 8.5 jt | 260 jt | 18% |
| Daihatsu Xenia | MPV | 5.2 – 8.5 jt | 240 jt | 10% |
| Toyota Yaris | Hatchback | 6.5 – 8.5 jt | 300 jt | 5% |
| Toyota Innova | Premium MPV | 10 – 18 jt | 450 jt | 14% |
| Toyota Fortuner | SUV | 15 – 23 jt | 600 jt | 7% |
| Toyota Hiace | Van | 23 jt | 650 jt | 4% |
| Toyota Alphard | Luxury MPV | 35 jt | 1.4 M | 4% |

## 3. Vehicle costs & lifecycle / Biaya unit & siklus hidup
**EN:**
- Monthly cost per unit = **service + tire + insurance + tax/STNK** (range per model, e.g. Avanza ±Rp 0.8–1.2 jt/month, Alphard ±Rp 4.7–6.8 jt/month).
- **Service cost rises 8% per year of age**; **unplanned repairs** (Rp 0.5–6 jt, scaled by car price) happen ~3% of months and become more frequent as the car ages.
- Cars are **sold after ±7 years** (±3 months). Resale value = 85% × 0.88^age of purchase price, min. 25%.

**ID:**
- Biaya bulanan per unit = **servis + ban + asuransi + pajak/STNK** (rentang per model).
- **Biaya servis naik 8% per tahun umur**; **perbaikan tak terduga** (Rp 0,5–6 jt) terjadi di ±3% bulan dan makin sering pada mobil tua.
- Mobil **dijual setelah ±7 tahun**. Harga jual = 85% × 0,88^umur dari harga beli, minimal 25%.

## 4. Branches / Cabang
| Branch | City | Fleet share | Demand idx | Price idx | Prep days (avg) | Older fleet? |
|---|---|---|---|---|---|---|
| JKT | Jabodetabek | 38% | 1.10 | 1.05 | 4 | – |
| BDG | Bandung | 10% | **1.20** | 0.95 | **3** | – |
| SBY | Surabaya | 14% | 1.00 | 1.00 | 5 | slightly |
| DPS | Bali | 12% | 0.95 | **1.10** | 6 | – |
| SRG | Semarang | 8% | 0.85 | 0.95 | 5 | yes |
| MKS | Makassar | 8% | **0.70** | 0.97 | **7** | **oldest** |
| MDN | Medan | 10% | 0.85 | 1.00 | 6 | yes |

**EN:** Branches differ in demand, price level, **turnaround speed** (days to prepare a car after return), and **fleet age** — Makassar & Medan receive older cars. Corporate opex per branch = salaries (staff × avg salary) + building rent + parking (per unit in fleet) + utilities/marketing, with **4% yearly inflation**.

**ID:** Cabang berbeda dalam permintaan, level harga, **kecepatan persiapan unit**, dan **umur armada** — Makassar & Medan menerima mobil lebih tua. Opex cabang = gaji + sewa gedung + parkir (per unit) + utilitas/marketing, dengan **inflasi 4% per tahun**.

## 5. Customer risk / Risiko pelanggan
**EN:** Each customer has a hidden risk score driven by:
| Factor | Effect on risk |
|---|---|
| Employment: employee / business owner / freelancer (55% / 30% / 15%) | +0 / +5 pts / **+11 pts** |
| Deposit: 0 / 1 / 2 months (25% / 55% / 20%) | **+10 pts** / 0 / −3 pts |
| Repeat customer (30% of contracts) | risk × 0.7 |

Higher risk → more **late payments**, **default** (stops paying, car pulled back), **pawning** (car pawned to a third party — risk grows with contract length), and **missing parts** at return. Invoices are due 7 days after issue.

**ID:** Setiap pelanggan punya skor risiko tersembunyi yang dipengaruhi **pekerjaan** (freelancer paling berisiko) dan **jumlah deposit** (deposit 0 bulan paling berisiko); pelanggan lama risikonya ×0,7. Risiko tinggi → lebih sering **telat bayar**, **gagal bayar**, **gadai** (makin panjang kontrak makin besar peluangnya), dan **part hilang**. Jatuh tempo tagihan 7 hari setelah terbit.

## 6. Losses / Kerugian
**EN:**
- **Missing parts** at return (jack, wheel wrench, spare tire, floor mat, battery, mirror, head unit, hubcap; Rp 150 rb – 2.5 jt each): 80% charged to customer, only ~45% actually collected. Adds +5 prep days.
- **Pawned cars**: 88% recovered within 20–150 days at a recovery cost of Rp 5–25 jt; the rest are **written off after 6 months**.

**ID:**
- **Part hilang** saat pengembalian (dongkrak, kunci roda, ban serep, karpet, aki, spion, head unit, dop velg): 80% ditagihkan ke pelanggan, tapi hanya ±45% yang benar-benar tertagih. Menambah 5 hari persiapan.
- **Mobil digadai**: 88% berhasil ditarik kembali dalam 20–150 hari dengan biaya Rp 5–25 jt; sisanya **dihapusbukukan setelah 6 bulan**.

## 7. Old cars & idle time / Mobil tua & waktu mengendap
**EN:** Base idle time between contracts is ±22 days for a new car in an average branch, divided by branch & model demand and multiplied by an **age factor**: <3 yrs ×0.8, 3–5 yrs ×1.0, 5–6 yrs ×1.9, **6+ yrs ×3.2** (≈4× longer than new cars).

**ID:** Waktu mengendap dasar ±22 hari untuk mobil baru di cabang rata-rata, dibagi permintaan cabang & model, lalu dikali **faktor umur**: <3 th ×0,8, 3–5 th ×1,0, 5–6 th ×1,9, **6+ th ×3,2** (±4× lebih lama dari mobil baru).

## 8. Changes from default / Perubahan dari default
| Date | Parameter | Old → New | Reason |
|---|---|---|---|
| – | – | No changes (default CONFIG) / Belum ada perubahan | – |
