# Insight Memo — RentaKu Fleet & Revenue

**Data as of 2026-11-30 · synthetic data · Dashboard:** https://lookerstudio.google.com/reporting/c3c938b8-8b14-4d1b-a46a-8a5694b3e731

[English](#english) · [Bahasa Indonesia](#bahasa-indonesia)

---

## English

### 1. Context
For the **Head of Operations & Finance of RentaKu**, a car rental company with ~1,850 cars across 7 branches. Question: *where is profit leaking, and what should we change first?* Period: last 12 months (Dec 2025 – Nov 2026) unless stated.

### 2. Findings
1. **Only Rp23 of every Rp100 billed is profit.** Revenue Rp160.4B, operating margin 59%, but net margin 22.9% (Rp36.7B). Depreciation (Rp57.4B, 36% of revenue) is the biggest cost — larger than all vehicle opex (Rp36.7B). Net margin has slipped from 26.1% (2022) to 24.5% (2025).
2. **Old cars sit idle and earn little.** Cars aged 6+ idle 72 days on average vs 17 days for cars aged 0–2 (4.3×). Profit per car-month falls from Rp4.3M at year 0 to Rp1.4M at year 6 and Rp0.5M at year 7 — yet the policy is to sell at 7. 44 cars are in the "Sell" group (avg 123 idle days, Rp2.2B revenue forgone).
3. **Branch gaps follow fleet age.** Utilization ranges from 88.7% (Bandung) to 75.1% (Makassar) and correlates with average fleet age (r = −0.88) and maintenance share (r = −0.86). Makassar's net margin is 4.8% vs 28.7% in Denpasar.
4. **Bad contracts cost more than the losses we see.** Outstanding AR is Rp13.3B, 68% of it >90 days old (defaulted/pawned contracts). Freelancers with no deposit pay late 52.9% of the time vs 12.3% for employees with a 2-month deposit. Since 2022, defaulted/pawned contracts cost Rp11.0B including unpaid invoices — 3.5× the Rp3.1B of visible parts/pawn losses.
5. **The yearly discount does not pay for its risk.** Yearly contracts are ~14% cheaper per month and go bad twice as often (12.1% vs 6.3%). A risk model (AUC 0.74) flags 244 active High-risk contracts billing Rp2.1B/month.

### 3. Recommendations
| Action | Evidence | Est. impact | Effort | Owner |
|---|---|---|---|---|
| Sell the 44 "Sell" cars now; move the sell age from 7 to 5–6 years | F2 | Stops ~Rp2.2B of forgone revenue; frees capital for newer units | Low | Asset management |
| Require ≥1-month deposit for freelancers & self-employed; yearly terms only for Low-risk customers | F4, F5 | Bad contracts cost ~Rp2.2B/yr; every 10% fewer ≈ Rp0.2B/yr saved | Low | Sales / Credit |
| Rotate younger cars to Makassar & Medan; set a car-preparation SLA | F3 | Lifting both to the 83.9% network average ≈ +Rp1.7B revenue/yr | Medium | Operations |
| Order collection calls by risk score (High band first) | F4, F5 | Protects Rp2.1B/month of High-risk billing | Low | Collections |

### 4. Limitations
- All data is **synthetic** (seed 42), generated from business rules; numbers show the method, not a real company.
- Depreciation is straight-line; the book value of written-off (pawned) cars is not counted as a loss.
- The risk model learns the generator's rules, so its AUC is likely optimistic.
- Impact figures are first-order estimates (no resale prices, no demand elasticity).

---

## Bahasa Indonesia

### 1. Konteks
Untuk **Head of Operations & Finance RentaKu**, perusahaan rental mobil dengan ±1.850 unit di 7 cabang. Pertanyaan: *di mana laba bocor, dan apa yang harus diubah lebih dulu?* Periode: 12 bulan terakhir (Des 2025 – Nov 2026) kecuali disebutkan lain.

### 2. Temuan
1. **Dari setiap Rp100 yang ditagih, hanya Rp23 yang jadi laba.** Revenue Rp160,4 miliar, operating margin 59%, tapi net margin 22,9% (Rp36,7 miliar). Depresiasi (Rp57,4 miliar, 36% revenue) adalah biaya terbesar — lebih besar dari seluruh biaya operasional kendaraan (Rp36,7 miliar). Net margin turun dari 26,1% (2022) ke 24,5% (2025).
2. **Mobil tua lama mengendap dan untungnya kecil.** Mobil umur 6+ tahun rata-rata mengendap 72 hari vs 17 hari untuk mobil umur 0–2 tahun (4,3×). Laba per mobil per bulan turun dari Rp4,3 juta di tahun ke-0 menjadi Rp1,4 juta di tahun ke-6 dan Rp0,5 juta di tahun ke-7 — padahal kebijakannya baru menjual di umur 7. Ada 44 mobil di kelompok "Jual" (rata-rata mengendap 123 hari, revenue hilang Rp2,2 miliar).
3. **Selisih antar cabang mengikuti umur armada.** Utilisasi berkisar 88,7% (Bandung) sampai 75,1% (Makassar) dan berkorelasi dengan rata-rata umur armada (r = −0,88) dan porsi hari maintenance (r = −0,86). Net margin Makassar 4,8% vs 28,7% di Denpasar.
4. **Kontrak bermasalah lebih mahal dari kerugian yang terlihat.** Piutang Rp13,3 miliar, 68% di antaranya sudah >90 hari (kontrak gagal bayar/digadaikan). Freelancer tanpa deposit telat bayar 52,9% vs 12,3% untuk karyawan dengan deposit 2 bulan. Sejak 2022, kontrak gagal bayar/gadai merugikan Rp11,0 miliar termasuk tagihan tak terbayar — 3,5× dari kerugian onderdil/gadai yang tercatat (Rp3,1 miliar).
5. **Diskon kontrak tahunan tidak sebanding dengan risikonya.** Kontrak tahunan ±14% lebih murah per bulan dan dua kali lebih sering bermasalah (12,1% vs 6,3%). Model risiko (AUC 0,74) menandai 244 kontrak aktif berisiko tinggi dengan tagihan Rp2,1 miliar/bulan.

### 3. Rekomendasi
| Aksi | Bukti | Estimasi dampak | Usaha | Pemilik |
|---|---|---|---|---|
| Jual 44 mobil kelompok "Jual" sekarang; ubah umur jual dari 7 ke 5–6 tahun | T2 | Menghentikan ±Rp2,2 miliar revenue yang hilang; modal bisa dipakai untuk unit baru | Rendah | Asset management |
| Wajibkan deposit ≥1 bulan untuk freelancer & wiraswasta; kontrak tahunan hanya untuk pelanggan risiko Low | T4, T5 | Kontrak bermasalah ±Rp2,2 miliar/tahun; tiap 10% lebih sedikit ≈ hemat Rp0,2 miliar/tahun | Rendah | Sales / Kredit |
| Pindahkan mobil yang lebih muda ke Makassar & Medan; tetapkan SLA persiapan unit | T3 | Menaikkan keduanya ke rata-rata 83,9% ≈ +Rp1,7 miliar revenue/tahun | Sedang | Operasional |
| Urutkan penagihan berdasarkan skor risiko (band High dulu) | T4, T5 | Melindungi tagihan berisiko tinggi Rp2,1 miliar/bulan | Rendah | Collection |

### 4. Keterbatasan
- Semua data **sintetis** (seed 42) dari aturan bisnis; angka menunjukkan metode, bukan perusahaan nyata.
- Depresiasi garis lurus; nilai buku mobil yang hilang/digadaikan belum dihitung sebagai kerugian.
- Model risiko belajar dari aturan generator, jadi AUC-nya kemungkinan terlalu optimis.
- Estimasi dampak bersifat kasar (tanpa harga jual kembali dan elastisitas permintaan).
