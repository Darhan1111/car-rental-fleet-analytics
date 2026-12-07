# Dashboard Design System — Car Rental Fleet & Revenue

> Looker Studio · 5 pages · English (optional small Indonesian subtitle under each page title).
> One page = one business question. Chart titles state the **answer**, not the metric name.

## 1. Canvas & layout
| Item | Value |
|---|---|
| Canvas | 1440 × 1100 px (Theme and layout → Layout → Canvas size: Custom) |
| Page background | `#F7F8FA` |
| Card | `#FFFFFF`, border `#E5E7EB` 1 px, corner radius 8, padding 16 |
| Grid | 20 px outer margin, 12 px gutter |
| Order | Header + filters → KPI row → main trend │ breakdown → detail table |
| Density | Max 6–7 visuals per page |
| Footer | "Synthetic data · Updated weekly via GitHub Actions · Built by Darhan" |

## 2. Colour
| Role | Hex | Use |
|---|---|---|
| Primary | `#1F4E79` (navy) | Main series, header bar, highlighted bars |
| Positive | `#2E7D32` | Good direction, best branch, net profit |
| Negative | `#C62828` | Bad direction, worst branch, losses, "Sell" action |
| Neutral | `#9CA3AF` | Other series, reference lines |
| Text | `#111827` / secondary `#6B7280` | |
| Heatmap | white → `#2E7D32` (good) or white → `#C62828` (bad) | Conditional formatting |

Rule: **one highlight colour per chart**; everything else neutral grey.

## 3. Typography (Roboto or Inter)
| Element | Size / weight |
|---|---|
| Page title (question) | 24 bold, navy |
| Page subtitle (ID, optional) | 12 regular, grey |
| Chart title (answer) | 14 bold |
| KPI value | 28 bold |
| KPI label / comparison | 11 regular |
| Table text | 11 regular |

## 4. Number formats
| Type | Format | Example |
|---|---|---|
| Rupiah | Compact numbers, prefix `Rp ` | Rp 13.6B · Rp 450M |
| Rupiah in tables | Compact, 1 decimal | Rp 2.2B |
| Percent | 1 decimal | 84.4% |
| Days | 0 decimals + " d" | 72 d |
| Comparison | ▲ green / ▼ red (invert for cost & AR metrics) | |

## 5. Components
- **Scorecard:** label on top, value, "vs previous period" delta. Cost, AR and loss KPIs use *reverse colour* (down = green).
- **Filters (report-level):** Date range (default: last 12 months, Dec 2025 – Nov 2026), Branch, Region.
- **Action colours (page 2):** Sell = `#C62828`, Discount = `#F59E0B`, Prioritize = `#1F4E79`, Normal = `#9CA3AF`.
- **Risk band colours (page 4):** High = `#C62828`, Medium = `#F59E0B`, Low = `#9CA3AF`.
- **Navigation:** page tabs at top (Page navigation control, horizontal).

## 6. Pages (see `wireframe.png`)
| Page | Question | Main sources |
|---|---|---|
| 1 Executive overview | How is the business doing? | `fct_branch_monthly_pnl`, `fct_invoices` |
| 2 Fleet & idle | Which cars need action now? (Q1) | `rpt_idle_vehicles`, `fct_vehicle_monthly` |
| 3 Branch performance | Which branch performs best, and why? (Q2) | `fct_branch_monthly_pnl`, `fct_vehicle_monthly` |
| 4 Collections & risk | Where is money stuck, and who is risky? (Q4, Q5) | `fct_invoices`, `fct_branch_monthly_pnl`, `rpt_contract_risk` |
| 5 Monthly P&L | How much do we really earn? (Q3, Q6, Q7) | `fct_branch_monthly_pnl`, `fct_vehicle_monthly`, `fct_contracts` |
