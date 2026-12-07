"""
Synthetic data generator — Indonesian car rental (retail, monthly & yearly, self-drive).

Business rules are based on real domain knowledge of the author (Darhan), NOT on any
company's internal data. Every number below is an assumption and can be tuned in CONFIG.

Output: CSV files in data/generated/ (git-ignored). Deterministic via SEED.

Usage:
    python ingestion/generate_data.py                 # default ~2,500 vehicles
    python ingestion/generate_data.py --vehicles 500  # quick test
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from dateutil.relativedelta import relativedelta

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
SEED = 42
START = date(2022, 1, 1)          # first day of the reporting window
SIM_START = date(2021, 1, 1)      # simulation warm-up (removes "everything idle on day 1" artifact)
END = date(2026, 11, 30)          # "as of" date of the warehouse
OUT_DIR = Path("data/generated")

# model: (brand, class, rate_min, rate_max, service, tire, insurance, tax, purchase_price, fleet_share, demand)
# monthly costs are (min, max) in IDR. purchase_price = ASSUMPTION (approx. OTR, IDR).
VEHICLE_MODELS = {
    "Daihatsu Ayla":   ("Daihatsu", "LCGC",    4_500_000,  5_000_000, (100_000, 150_000), (80_000, 100_000),  (250_000, 350_000),   (150_000, 250_000),   150_000_000, 0.08, 0.95),
    "Toyota Agya":     ("Toyota",   "LCGC",    5_000_000,  7_000_000, (100_000, 150_000), (80_000, 100_000),  (250_000, 350_000),   (150_000, 250_000),   170_000_000, 0.10, 1.00),
    "Toyota Calya":    ("Toyota",   "LCGC",    5_500_000,  6_000_000, (120_000, 180_000), (90_000, 120_000),  (250_000, 350_000),   (150_000, 200_000),   170_000_000, 0.10, 1.00),
    "Honda Brio":      ("Honda",    "City Car", 5_800_000, 6_500_000, (120_000, 180_000), (90_000, 120_000),  (300_000, 400_000),   (200_000, 250_000),   185_000_000, 0.10, 1.05),
    "Toyota Avanza":   ("Toyota",   "MPV",     5_200_000,  8_500_000, (150_000, 250_000), (100_000, 150_000), (350_000, 500_000),   (200_000, 300_000),   260_000_000, 0.18, 1.15),
    "Daihatsu Xenia":  ("Daihatsu", "MPV",     5_200_000,  8_500_000, (150_000, 250_000), (100_000, 150_000), (350_000, 500_000),   (200_000, 300_000),   240_000_000, 0.10, 1.05),
    "Toyota Yaris":    ("Toyota",   "Hatchback", 6_500_000, 8_500_000, (180_000, 250_000), (120_000, 180_000), (450_000, 600_000),  (300_000, 400_000),   300_000_000, 0.05, 0.85),
    "Toyota Innova":   ("Toyota",   "Premium MPV", 10_000_000, 18_000_000, (250_000, 400_000), (150_000, 250_000), (600_000, 900_000), (450_000, 700_000), 450_000_000, 0.14, 1.10),
    "Toyota Fortuner": ("Toyota",   "SUV",    15_000_000, 23_000_000, (350_000, 550_000), (250_000, 350_000), (900_000, 1_300_000), (700_000, 1_000_000), 600_000_000, 0.07, 0.90),
    "Toyota Hiace":    ("Toyota",   "Van",    23_000_000, 23_000_000, (400_000, 600_000), (250_000, 350_000), (900_000, 1_200_000), (600_000, 850_000),   650_000_000, 0.04, 0.70),
    "Toyota Alphard":  ("Toyota",   "Luxury MPV", 35_000_000, 35_000_000, (500_000, 800_000), (350_000, 500_000), (2_000_000, 3_000_000), (1_800_000, 2_500_000), 1_400_000_000, 0.04, 0.60),
}

# branch: (city, fleet_share, demand_idx, price_idx, prep_days_mean, parking_per_unit, building_rent, staff, avg_salary, fleet_age_shift_years)
# fleet_age_shift > 0  -> branch receives older cars (planted pattern)
BRANCHES = {
    "JKT": ("Jabodetabek", 0.38, 1.10, 1.05, 4, 350_000, 150_000_000, 60, 7_000_000, 0.0),
    "BDG": ("Bandung",     0.10, 1.20, 0.95, 3, 200_000,  45_000_000, 18, 5_000_000, 0.0),
    "SBY": ("Surabaya",    0.14, 1.00, 1.00, 5, 250_000,  70_000_000, 25, 5_500_000, 0.5),
    "DPS": ("Bali",        0.12, 0.95, 1.10, 6, 300_000,  80_000_000, 22, 5_500_000, 0.0),
    "SRG": ("Semarang",    0.08, 0.85, 0.95, 5, 180_000,  35_000_000, 14, 4_800_000, 1.0),
    "MKS": ("Makassar",    0.08, 0.70, 0.97, 7, 200_000,  35_000_000, 14, 4_800_000, 2.0),
    "MDN": ("Medan",       0.10, 0.85, 1.00, 6, 220_000,  40_000_000, 16, 5_000_000, 1.5),
}

MISSING_PARTS = {  # part: replacement cost (IDR)
    "Dongkrak": 350_000, "Kunci roda": 150_000, "Ban serep": 1_200_000, "Karpet dasar": 600_000,
    "Aki": 1_100_000, "Spion": 1_500_000, "Head unit": 2_500_000, "Dop velg": 400_000,
}

BASE_IDLE_DAYS = 22          # mean idle days between contracts for a new car in an average branch
YEARLY_DISCOUNT = 0.88       # yearly contract = 12% cheaper per month
MAX_AGE_YEARS = 7            # sold after 7 years


@dataclass
class Rng:
    g: np.random.Generator

    def rng_range(self, lo_hi):
        lo, hi = lo_hi
        return float(self.g.uniform(lo, hi))


def add_months(d: date, m: int) -> date:
    return d + relativedelta(months=m)


def age_factor(age_years: float) -> float:
    """Older cars stay idle much longer (planted pattern)."""
    if age_years < 3:
        return 0.8
    if age_years < 5:
        return 1.0
    if age_years < 6:
        return 1.9
    return 3.2


# ---------------------------------------------------------------------------
# GENERATION
# ---------------------------------------------------------------------------
def generate(n_vehicles: int, seed: int = SEED) -> dict[str, pd.DataFrame]:
    g = np.random.default_rng(seed)
    R = Rng(g)

    # ---------- reference tables
    branches = pd.DataFrame([
        {"branch_id": k, "city": v[0], "fleet_share": v[1], "parking_cost_per_unit": v[5],
         "building_rent_monthly": v[6], "staff_count": v[7], "avg_salary": v[8]}
        for k, v in BRANCHES.items()
    ])
    models = pd.DataFrame([
        {"model_name": k, "brand": v[0], "vehicle_class": v[1], "rate_min": v[2], "rate_max": v[3],
         "purchase_price_assumed": v[8]}
        for k, v in VEHICLE_MODELS.items()
    ])
    models.insert(0, "model_id", [f"M{i:02d}" for i in range(1, len(models) + 1)])
    model_id_of = dict(zip(models.model_name, models.model_id))

    # ---------- vehicles
    branch_ids = list(BRANCHES)
    branch_p = np.array([BRANCHES[b][1] for b in branch_ids]); branch_p /= branch_p.sum()
    model_names = list(VEHICLE_MODELS)
    model_p = np.array([VEHICLE_MODELS[m][9] for m in model_names]); model_p /= model_p.sum()

    vehicles, status_rows, contracts, invoices, payments = [], [], [], [], []
    inspections, pawns, costs, customers = [], [], [], []
    customer_pool: list[dict] = []
    cust_seq = contract_seq = invoice_seq = payment_seq = 0

    def new_customer(signup: date) -> dict:
        nonlocal cust_seq
        cust_seq += 1
        emp = g.choice(["karyawan", "wiraswasta", "freelancer"], p=[0.55, 0.30, 0.15])
        dep = int(g.choice([0, 1, 2], p=[0.25, 0.55, 0.20]))
        risk = 0.04 + {"karyawan": 0.0, "wiraswasta": 0.05, "freelancer": 0.11}[emp] \
            + {0: 0.10, 1: 0.0, 2: -0.03}[dep] + g.normal(0, 0.02)
        c = {
            "customer_id": f"C{cust_seq:06d}",
            "signup_date": signup,
            "employment_type": emp,
            "deposit_months": dep,
            "signup_channel": g.choice(["website", "whatsapp", "mobile_app"], p=[0.30, 0.45, 0.25]),
            "age": int(np.clip(g.normal(36, 8), 21, 65)),
            "_risk": float(np.clip(risk, 0.01, 0.4)),
        }
        customers.append({k: v for k, v in c.items() if not k.startswith("_")})
        customer_pool.append(c)
        return c

    for i in range(1, n_vehicles + 1):
        vid = f"V{i:05d}"
        b = str(g.choice(branch_ids, p=branch_p))
        city, _, demand_b, price_b, prep_mean, *_rest, age_shift = BRANCHES[b]
        mname = str(g.choice(model_names, p=model_p))
        mv = VEHICLE_MODELS[mname]

        # purchase date: fleet built 2016-2026, branches with age_shift get older units
        # older-fleet branches (age_shift > 0) get a distribution skewed to older units
        years_back = 11.5 * g.beta(1 + 0.8 * age_shift, 1.6)
        purchase = END - timedelta(days=int(years_back * 365))
        planned_sale = add_months(purchase, MAX_AGE_YEARS * 12 + int(g.integers(-3, 4)))
        plate_area = {"JKT": "B", "BDG": "D", "SBY": "L", "DPS": "DK", "SRG": "H", "MKS": "DD", "MDN": "BK"}[b]
        vehicle = {
            "vehicle_id": vid, "plate_number": f"{plate_area} {g.integers(1000, 9999)} {''.join(g.choice(list('ABCDEFGHJKLMNPRSTUVWXYZ'), 3))}",
            "model_id": model_id_of[mname], "branch_id": b,
            "manufacture_year": purchase.year, "purchase_date": purchase,
            "purchase_price": int(mv[8] * g.uniform(0.95, 1.03) * (1 - 0.03 * max(0, 2026 - purchase.year) / 10)),
            "sold_date": None, "sale_price": None, "disposal_reason": None,
        }

        t = max(purchase, SIM_START)
        # vehicles bought before START: some already on contract on START -> start with short idle
        end_v = planned_sale
        status_rows.append({"vehicle_id": vid, "status": "available", "valid_from": t})
        written_off = False

        while True:
            age = (t - purchase).days / 365
            # cars past planned sale date are sold when idle
            if t >= end_v or t >= END:
                break
            mean_idle = BASE_IDLE_DAYS / (demand_b * mv[10]) * age_factor(age)
            idle = int(g.exponential(mean_idle)) + 1
            t = t + timedelta(days=idle)
            if t >= END or t >= end_v:
                break

            # ---------- contract
            yearly = g.random() < (0.40 if mv[1] in ("MPV", "Premium MPV") else 0.30)
            months = int(g.choice([12, 24], p=[0.8, 0.2])) if yearly else int(g.choice([1, 2, 3, 4, 6, 9], p=[0.30, 0.20, 0.20, 0.10, 0.15, 0.05]))
            rate = g.uniform(mv[2], mv[3]) * price_b * (1 - 0.025 * age) * (YEARLY_DISCOUNT if yearly else 1)
            rate = int(round(rate / 50_000) * 50_000)

            if customer_pool and g.random() < 0.30:
                cust = customer_pool[int(g.integers(len(customer_pool)))]
                risk = cust["_risk"] * 0.7     # repeat customers behave better
            else:
                cust = new_customer(t - timedelta(days=int(g.integers(0, 10))))
                risk = cust["_risk"]

            contract_seq += 1
            cid = f"K{contract_seq:07d}"
            start = t
            planned_end = add_months(start, months)

            # outcome
            u = g.random()
            outcome = "completed"
            stop_month = None
            if u < 0.12 * risk * months / 6:
                outcome = "pawned"                       # car pawned to 3rd party (gadai)
                stop_month = int(g.integers(1, months + 1))
            elif u < 0.12 * risk * months / 6 + 0.45 * risk:
                outcome = "defaulted"                    # stops paying -> car pulled back
                stop_month = int(g.integers(1, months + 1))
            elif g.random() < 0.07:
                outcome = "early_terminated"
                stop_month = int(g.integers(1, months + 1))

            if outcome == "completed":
                actual_end = planned_end
            elif outcome == "early_terminated":
                actual_end = add_months(start, stop_month)
            elif outcome == "defaulted":
                actual_end = add_months(start, stop_month) + timedelta(days=int(g.integers(20, 75)))
            else:  # pawned: detection date
                actual_end = add_months(start, stop_month) + timedelta(days=int(g.integers(10, 60)))

            status = outcome
            if actual_end > END:
                status, actual_end_out = "active", None
            else:
                actual_end_out = actual_end

            contracts.append({
                "contract_id": cid, "customer_id": cust["customer_id"], "vehicle_id": vid, "branch_id": b,
                "booking_channel": g.choice(["website", "whatsapp", "mobile_app"], p=[0.30, 0.45, 0.25]),
                "contract_type": "yearly" if yearly else "monthly", "contract_months": months,
                "monthly_rate": rate, "deposit_amount": rate * cust["deposit_months"],
                "start_date": start, "planned_end_date": planned_end, "actual_end_date": actual_end_out,
                "contract_status": status,
            })
            status_rows.append({"vehicle_id": vid, "status": "rented", "valid_from": start})

            # ---------- invoices & payments
            n_inv = months if outcome in ("completed",) else stop_month + (1 if outcome == "defaulted" else 0)
            for m in range(n_inv):
                inv_date = add_months(start, m)
                if inv_date > END or (actual_end and inv_date >= actual_end and outcome != "completed"):
                    break
                invoice_seq += 1
                iid = f"INV{invoice_seq:08d}"
                due = inv_date + timedelta(days=7)
                invoices.append({"invoice_id": iid, "contract_id": cid, "invoice_date": inv_date,
                                 "due_date": due, "amount": rate, "period_month": m + 1})
                unpaid = outcome in ("defaulted", "pawned") and m + 1 >= stop_month
                if unpaid:
                    if g.random() < 0.25:       # partial payment before stopping
                        payment_seq += 1
                        pdate = due + timedelta(days=int(g.integers(10, 60)))
                        if pdate <= END:
                            payments.append({"payment_id": f"P{payment_seq:08d}", "invoice_id": iid,
                                             "payment_date": pdate, "amount": int(rate * g.uniform(0.2, 0.6)),
                                             "payment_method": g.choice(["transfer", "virtual_account", "ewallet"])})
                    continue
                late = g.random() < min(0.9, 0.10 + 1.8 * risk)
                delay = int(g.geometric(1 / (8 + 80 * risk))) if late else int(g.integers(-5, 1))
                pdate = due + timedelta(days=delay)
                if pdate > END:
                    continue                    # still outstanding as of END
                payment_seq += 1
                payments.append({"payment_id": f"P{payment_seq:08d}", "invoice_id": iid, "payment_date": pdate,
                                 "amount": rate, "payment_method": g.choice(["transfer", "virtual_account", "ewallet"], p=[0.5, 0.35, 0.15])})

            if status == "active":
                t = END
                break

            # ---------- after contract
            if outcome == "pawned":
                status_rows.append({"vehicle_id": vid, "status": "missing", "valid_from": actual_end})
                recovered = g.random() < 0.88
                rec_days = int(g.integers(20, 150))
                rec_date = actual_end + timedelta(days=rec_days)
                pawns.append({"incident_id": f"G{len(pawns) + 1:05d}", "contract_id": cid, "vehicle_id": vid,
                              "detected_date": actual_end,
                              "recovered_date": rec_date if recovered and rec_date <= END else None,
                              "recovery_cost": int(g.uniform(5_000_000, 25_000_000)) if recovered else None,
                              "is_written_off": (not recovered)})
                if not recovered:
                    wo_date = actual_end + timedelta(days=180)   # written off after 6 months unrecovered
                    if wo_date <= END:
                        vehicle.update(sold_date=wo_date, sale_price=0, disposal_reason="written_off")
                        status_rows.append({"vehicle_id": vid, "status": "written_off", "valid_from": wo_date})
                    written_off = True
                    break
                if rec_date > END:
                    t = END
                    break
                t = rec_date

            else:
                t = actual_end

            # return inspection
            p_missing = 0.05 + 0.9 * risk + (0.2 if outcome == "pawned" else 0)
            missing = [p for p in MISSING_PARTS if g.random() < p_missing / 5]
            part_cost = sum(MISSING_PARTS[p] for p in missing)
            inspections.append({
                "inspection_id": f"I{len(inspections) + 1:07d}", "contract_id": cid, "vehicle_id": vid,
                "inspection_date": t, "odometer_km": int((t - purchase).days * g.uniform(35, 70)),
                "missing_parts": ";".join(missing) if missing else None,
                "missing_parts_cost": part_cost,
                "charged_to_customer": part_cost if (missing and g.random() < 0.8) else 0,
                "collected_from_customer": part_cost if (missing and g.random() < 0.45) else 0,
            })
            prep = int(g.exponential(prep_mean)) + 1 + (5 if missing else 0)
            status_rows.append({"vehicle_id": vid, "status": "maintenance", "valid_from": t})
            t = t + timedelta(days=prep)
            if t < END:
                status_rows.append({"vehicle_id": vid, "status": "available", "valid_from": t})

        # ---------- disposal
        if not written_off and vehicle["sold_date"] is None and t < END and t >= end_v:
            sold = max(t, end_v) + timedelta(days=int(g.integers(5, 45)))
            if sold <= END:
                age_at_sale = (sold - purchase).days / 365
                vehicle.update(sold_date=sold, disposal_reason="end_of_life",
                               sale_price=int(vehicle["purchase_price"] * max(0.25, 0.85 * (0.88 ** age_at_sale))))
                status_rows.append({"vehicle_id": vid, "status": "sold", "valid_from": sold})
        vehicles.append(vehicle)

        # ---------- monthly vehicle costs
        last = min(vehicle["sold_date"] or END, END)
        m_start = date(max(purchase, START).year, max(purchase, START).month, 1)  # costs only in reporting window
        m = m_start
        while m <= last:
            age_y = (m - purchase).days / 365
            wear = 1 + 0.08 * max(age_y, 0)
            costs += [
                {"vehicle_id": vid, "cost_month": m, "cost_type": "service", "amount": int(R.rng_range(mv[4]) * wear)},
                {"vehicle_id": vid, "cost_month": m, "cost_type": "tire", "amount": int(R.rng_range(mv[5]))},
                {"vehicle_id": vid, "cost_month": m, "cost_type": "insurance", "amount": int(R.rng_range(mv[6]))},
                {"vehicle_id": vid, "cost_month": m, "cost_type": "tax_stnk", "amount": int(R.rng_range(mv[7]))},
            ]
            if g.random() < 0.03 * wear:   # unplanned repair, more frequent for older cars
                costs.append({"vehicle_id": vid, "cost_month": m, "cost_type": "repair",
                              "amount": int(g.uniform(500_000, 6_000_000) * (mv[8] / 260_000_000) ** 0.5)})
            m = add_months(m, 1)

    # ---------- status history -> SCD2 (valid_to)
    sh = pd.DataFrame(status_rows).sort_values(["vehicle_id", "valid_from"], kind="stable")
    sh = sh.drop_duplicates(["vehicle_id", "valid_from"], keep="last")
    sh["valid_to"] = sh.groupby("vehicle_id")["valid_from"].shift(-1)
    sh = sh[sh["valid_from"] <= END]

    # ---------- corporate opex (branch x month)
    vdf = pd.DataFrame(vehicles)
    opex = []
    m = START
    while m <= END:
        infl = 1 + 0.04 * (m.year - START.year)
        for b, v in BRANCHES.items():
            in_fleet = ((vdf.branch_id == b) & (vdf.purchase_date <= m) &
                        (vdf.sold_date.isna() | (vdf.sold_date >= m))).sum()
            opex += [
                {"branch_id": b, "opex_month": m, "opex_type": "salaries", "amount": int(v[7] * v[8] * infl)},
                {"branch_id": b, "opex_month": m, "opex_type": "building_rent", "amount": int(v[6] * infl)},
                {"branch_id": b, "opex_month": m, "opex_type": "parking_rent", "amount": int(in_fleet * v[5] * infl)},
                {"branch_id": b, "opex_month": m, "opex_type": "utilities_marketing", "amount": int(g.uniform(8, 20) * 1_000_000 * v[1] / 0.1)},
            ]
        m = add_months(m, 1)

    # ---------- clip everything to the reporting window [START, END]
    cdf = pd.DataFrame(contracts)
    cdf = cdf[cdf.actual_end_date.isna() | (cdf.actual_end_date >= START)]
    inv = pd.DataFrame(invoices)
    inv = inv[(inv.invoice_date >= START) & inv.contract_id.isin(cdf.contract_id)]
    pay = pd.DataFrame(payments)
    pay = pay[pay.invoice_id.isin(inv.invoice_id)]
    sh = sh[sh.valid_to.isna() | (sh.valid_to > START)].copy()
    sh.loc[sh.valid_from < START, "valid_from"] = START
    ins = pd.DataFrame(inspections)
    ins = ins[ins.inspection_date >= START]
    pdf = pd.DataFrame(pawns)
    pdf = pdf[pdf.detected_date >= START]
    vdf = vdf[vdf.sold_date.isna() | (vdf.sold_date >= START)]
    cust = pd.DataFrame(customers)
    cust = cust[cust.customer_id.isin(cdf.customer_id)]

    return {
        "branches": branches,
        "vehicle_models": models,
        "vehicles": vdf,
        "vehicle_status_history": sh[sh.vehicle_id.isin(vdf.vehicle_id)],
        "customers": cust,
        "contracts": cdf,
        "invoices": inv,
        "payments": pay,
        "return_inspections": ins,
        "pawn_incidents": pdf,
        "vehicle_costs": pd.DataFrame(costs),
        "corporate_opex": pd.DataFrame(opex),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vehicles", type=int, default=2500)
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = generate(args.vehicles, args.seed)
    for name, df in tables.items():
        df.to_csv(OUT_DIR / f"{name}.csv", index=False)
        print(f"{name:<25} {len(df):>10,} rows")


if __name__ == "__main__":
    main()
