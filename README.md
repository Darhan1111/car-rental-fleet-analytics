# 🚗 Car Rental Fleet & Revenue Analytics

![dashboard](images/dashboard_p1.png)

**🔗 Live dashboard:** [Looker Studio](https://lookerstudio.google.com/reporting/c3c938b8-8b14-4d1b-a46a-8a5694b3e731) · **📝 Insight memo:** [EN/ID](docs/insight_memo.md) · ![pipeline](https://github.com/Darhan1111/car-rental-fleet-analytics/actions/workflows/refresh.yml/badge.svg)

> 🇬🇧 End-to-end analytics for a retail car rental business (monthly & yearly self-drive rentals, 7 branches, ~1,850 active cars): which cars sit idle, which branches perform best and why, how much we really earn after all costs, and which contracts are likely to go bad.
>
> 🇮🇩 Analitik end-to-end untuk bisnis rental mobil retail (sewa bulanan & tahunan lepas kunci, 7 cabang, ±1.850 unit aktif): mobil mana yang mengendap, cabang mana terbaik dan kenapa, berapa untung sebenarnya setelah semua biaya, dan kontrak mana yang berisiko bermasalah.

> ⚠️ **All data is synthetic**, generated from business rules based on my domain experience in the car rental industry. No company data was used. / **Seluruh data sintetis**, dibuat dari aturan bisnis berdasarkan pengalaman saya di industri rental mobil. Tidak ada data perusahaan yang digunakan.

## 1. TL;DR
| | 🇬🇧 | 🇮🇩 |
|---|---|---|
| Problem | Revenue grows, but profit per car does not: idle old cars, slow branches and bad contracts leak margin. | Revenue naik, tapi laba per mobil tidak: mobil tua mengendap, cabang lambat, dan kontrak bermasalah menggerus margin. |
| Built | Data generator → BigQuery → dbt (23 models, 85 data tests, unit test) → ML risk scoring → weekly GitHub Actions → 5-page Looker Studio dashboard | Generator data → BigQuery → dbt (23 model, 85 data test, unit test) → skor risiko ML → GitHub Actions mingguan → dashboard Looker Studio 5 halaman |
| Key insights | 1. Net margin only 22.9% (operating 59%); depreciation is the biggest cost. 2. Cars aged 6+ idle 4.3× longer; profit per car-month drops 89% by year 7. 3. Bad contracts cost Rp11.0B — 3.5× the visible losses. | 1. Net margin hanya 22,9% (operating 59%); depresiasi biaya terbesar. 2. Mobil 6+ tahun mengendap 4,3× lebih lama; laba per mobil turun 89% di tahun ke-7. 3. Kontrak bermasalah merugikan Rp11,0 M — 3,5× kerugian yang terlihat. |
| Recommendation | Sell cars at 5–6 years (not 7), require deposits for risky profiles, rotate younger cars to weak branches. | Jual mobil di umur 5–6 tahun (bukan 7), wajibkan deposit untuk profil berisiko, pindahkan mobil muda ke cabang lemah. |

## 2. Business questions / Pertanyaan bisnis
| # | 🇬🇧 | 🇮🇩 | Dashboard page |
|---|---|---|---|
| 1 | Which cars have been idle too long? | Mobil mana yang mengendap terlalu lama? | Fleet & Idle |
| 2 | Which branch has the best utilization, and why? | Cabang mana utilisasinya terbaik & kenapa? | Branch |
| 3 | What is monthly profit after all operating costs? | Berapa profit bulanan setelah biaya operasional? | P&L |
| 4 | Where is cash stuck in receivables? | Piutang tertahan di mana? | Collections & Risk |
| 5 | Can we predict risky contracts at signing? | Bisakah kontrak berisiko diprediksi saat tanda tangan? | Collections & Risk |
| 6 | When does a car stop being profitable? | Di umur berapa mobil tidak lagi menguntungkan? | P&L |
| 7 | Monthly vs yearly contracts — which pays more? | Sewa bulanan vs tahunan — mana lebih menguntungkan? | P&L |

## 3. Architecture / Arsitektur
```mermaid
flowchart LR
    A[ingestion/generate_data.py<br/>synthetic data, seed 42] --> B[(BigQuery<br/>rental_raw)]
    B --> C[dbt staging<br/>12 models]
    C --> D[dbt intermediate<br/>vehicle-day model]
    D --> E[(dbt marts<br/>rental_dev)]
    E --> F[ml/train_score.py<br/>logistic regression]
    F --> B
    E --> G[Looker Studio<br/>5-page dashboard]
    H[GitHub Actions<br/>CI + weekly refresh] -.runs.-> A
    H -.runs.-> C
    H -.runs.-> F
```

## 4. Data model
- Raw: 12 tables (ERD: [docs/data_model.md](docs/data_model.md)) · metric definitions: [docs/metrics.md](docs/metrics.md) · decisions: [docs/decisions_log.md](docs/decisions_log.md)
- 🇬🇧 Key modeling decision: vehicle status is stored as **SCD Type 2** (`valid_from`/`valid_to`) and exploded into a **vehicle-day** model, so every utilization metric is consistent across pages (`SUM(days_rented) / SUM(days_in_fleet)`, never an average of ratios).
- 🇮🇩 Keputusan penting: status kendaraan disimpan sebagai **SCD Type 2** lalu dipecah menjadi model **vehicle-day**, sehingga semua angka utilisasi konsisten di setiap halaman.

![lineage](images/dbt_lineage.png)

## 5. Dashboard
[Open the live dashboard / Buka dashboard](https://lookerstudio.google.com/reporting/c3c938b8-8b14-4d1b-a46a-8a5694b3e731) — numbers reconciled against SQL ([QA checklist](dashboard/qa_checklist.md)).

| Page | 🇬🇧 | 🇮🇩 |
|---|---|---|
| ![p1](images/dashboard_p1.png) | **Executive overview** — KPIs vs previous period, revenue & margin trend, cost mix, branch map | Ringkasan eksekutif — KPI vs periode sebelumnya, tren revenue & margin, komposisi biaya, peta cabang |
| ![p2](images/dashboard_p2.png) | **Fleet & idle** — which cars to sell, discount or prioritize | Armada & mengendap — mobil mana yang dijual, didiskon, atau diprioritaskan |
| ![p3](images/dashboard_p3.png) | **Branch performance** — utilization vs fleet age, where fleet days go | Performa cabang — utilisasi vs umur armada, ke mana hari armada habis |
| ![p4](images/dashboard_p4.png) | **Collections & risk** — AR aging, late-payment profiles, high-risk watchlist | Penagihan & risiko — umur piutang, profil telat bayar, daftar kontrak berisiko |
| ![p5](images/dashboard_p5.png) | **Monthly P&L** — P&L table, revenue → net profit waterfall, car age & contract mix | Laba-rugi bulanan — tabel P&L, waterfall revenue → laba bersih, umur mobil & jenis kontrak |

## 6. ML — contract risk / risiko kontrak
- 🇬🇧 Logistic regression ([ml/train_score.py](ml/train_score.py), [notebook](notebooks/02_contract_risk_model.ipynb)) predicts whether a contract will default or be pawned. **Only features known at signing** (employment type, deposit, booking channel, contract type & length, vehicle class & age, branch, rate, customer age, repeat customer) — no payment history, to avoid data leakage. Time-based split (train < 2025, test ≥ 2025): **ROC AUC 0.74**, top-10% riskiest contracts go bad **21% vs 7.1% average (3.0× lift)**. Scores land in `rpt_contract_risk` → 244 active High-risk contracts on the dashboard.
- 🇮🇩 Regresi logistik memprediksi kontrak yang akan gagal bayar/digadaikan, **hanya memakai fitur yang diketahui saat tanda tangan** (tanpa riwayat bayar, agar tidak bocor). Split berdasarkan waktu: **AUC 0,74**, 10% kontrak paling berisiko bermasalah **21% vs rata-rata 7,1% (lift 3,0×)**.

## 7. Automation / Otomasi
- **CI** ([ci.yml](.github/workflows/ci.yml)): every pull request builds & tests dbt in a separate dataset. / Setiap PR menjalankan build & test dbt di dataset terpisah.
- **Weekly refresh** ([refresh.yml](.github/workflows/refresh.yml)): every Monday 04:00 WIB → generate → load → `dbt build` → ML scoring → `rpt_contract_risk`. / Setiap Senin 04:00 WIB seluruh pipeline dijalankan ulang.

![pipeline run](images/pipeline_run.png)

## 8. Key insights & recommendations / Insight & rekomendasi
Full memo / memo lengkap: [docs/insight_memo.md](docs/insight_memo.md) · analysis notebook: [notebooks/01_business_analysis.ipynb](notebooks/01_business_analysis.ipynb)

| Action / Aksi | Evidence / Bukti | Est. impact / Estimasi dampak |
|---|---|---|
| Sell the 44 "Sell" cars now; sell at 5–6 years instead of 7 / Jual 44 mobil kelompok "Jual"; jual di umur 5–6 tahun | 6+ yr cars idle 72 vs 17 days; profit/car-month Rp4.3M → Rp0.5M by year 7 | Stops ~Rp2.2B forgone revenue |
| ≥1-month deposit for freelancers & self-employed; yearly terms only for Low-risk / Deposit ≥1 bulan untuk freelancer & wiraswasta | Freelancer, no deposit: 52.9% late vs 12.3%; yearly bad rate 12.1% vs 6.3% | Bad contracts ~Rp2.2B/yr; each 10% fewer ≈ Rp0.2B/yr |
| Rotate younger cars to Makassar & Medan / Pindahkan mobil muda ke Makassar & Medan | Utilization vs fleet age r = −0.88; MKS 75.1% vs BDG 88.7% | ≈ +Rp1.7B revenue/yr |
| Collections ordered by risk score / Penagihan berdasarkan skor risiko | AUC 0.74, 3.0× lift | Protects Rp2.1B/month High-risk billing |

## 9. How to reproduce / Cara menjalankan
Requires a Google Cloud project with BigQuery (sandbox is enough) and `gcloud auth application-default login`.
```bash
git clone https://github.com/Darhan1111/car-rental-fleet-analytics.git
cd car-rental-fleet-analytics
pip install -r requirements-ci.txt
python ingestion/generate_data.py
python ingestion/load_to_bq.py
cd dbt && dbt deps && dbt seed && dbt build --exclude rpt_contract_risk
cd .. && python ml/train_score.py && cd dbt && dbt build --select rpt_contract_risk
```

## 10. Limitations & next steps / Keterbatasan & langkah lanjut
- 🇬🇧 Synthetic data: results show the method, not a real company. Straight-line depreciation; book value of pawned cars not booked as a loss. The ML model learns the generator's rules, so its AUC is likely optimistic. BigQuery sandbox → no snapshots, incremental models or partitioning.
- 🇮🇩 Data sintetis: hasil menunjukkan metode, bukan perusahaan nyata. Depresiasi garis lurus; nilai buku mobil yang digadaikan belum dicatat sebagai kerugian. Model ML belajar dari aturan generator sehingga AUC kemungkinan terlalu optimis.
- Next / Selanjutnya: resale-price data for the sell-age decision, demand forecasting per branch, incremental models on a paid BigQuery project.

## 👋 About me / Tentang saya
Darhan — Data Analyst (3 yrs, tech startup in the car rental industry), moving into Analytics Engineering. Open to remote roles. [LinkedIn](#) · [Email](#)
