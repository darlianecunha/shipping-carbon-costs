#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_data.py
Ranking of shipping companies by EU ETS carbon-cost exposure, built from the
EU MRV 2025 public dataset (EMSA/THETIS-MRV), which reports each ship's
ETS-scoped CO2 and its DoC company (ISM manager).

"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

# Reference EU ETS allowance price, EUR/t: EEX primary-market auction clearing
# price of 3 Dec 2026 (EEX auction report). Update together with the date below.
EUA_PRICE = 83.92
EUA_PRICE_DATE = "2026-12-03"

HERE = Path(__file__).resolve().parent
MRV_XLSX = next((HERE.parent / "Brazil_Vessel_Call_Intelligence" / "europe").glob("*MRV*"))

df = pd.read_excel(MRV_XLSX, sheet_name="2025 Full ERs", skiprows=2)
df.columns = [str(c) for c in df.columns]
ets_col = [c for c in df.columns if "2003/87/EC" in c and c.startswith("CO2")][0]

d = pd.DataFrame({
    "ship_imo": pd.to_numeric(df["IMO Number"], errors="coerce"),
    "ship_type": df["Ship type"].astype(str),
    "co_imo": pd.to_numeric(df["IMO Number.1"], errors="coerce"),
    "co_name": df["Name.1"].astype(str).str.strip(),
    "ets": pd.to_numeric(df[ets_col], errors="coerce"),
}).dropna(subset=["co_imo", "ets"])
d = d[d["ets"] > 0]

g = d.groupby("co_imo").agg(
    name=("co_name", lambda s: s.mode().iloc[0]),
    ships=("ship_imo", "nunique"),
    ets_t=("ets", "sum"),
    top_type=("ship_type", lambda s: s.mode().iloc[0]),
).sort_values("ets_t", ascending=False)

total = float(g["ets_t"].sum())

top25 = [{
    "rank": i + 1,
    "name": r["name"],
    "ships": int(r["ships"]),
    "ets_t": round(float(r["ets_t"]), 0),
    "cost_meur": round(float(r["ets_t"]) * EUA_PRICE / 1e6, 1),
    "top_type": r["top_type"],
} for i, (_, r) in enumerate(g.head(25).iterrows())]

payload = {
    "meta": {
        "source": "EU MRV 2025 (EMSA/THETIS-MRV), full emission reports; "
                  "companies = DoC holders (ISM managers) as reported",
        "eua_price": EUA_PRICE,
        "eua_price_date": EUA_PRICE_DATE,
        "eua_price_source": "EEX EU ETS primary-market auction clearing price, 3 Dec 2026 (EUR/t)",
        "phase_in": "Surrender obligation: 40% for 2024, 70% for 2025, 100% from 2026. "
                    "Costs shown at full (100%) obligation unless stated.",
        "generated": pd.Timestamp.today().strftime("%Y-%m-%d"),
    },
    "totals": {
        "companies": int(len(g)),
        "ships": int(d["ship_imo"].nunique()),
        "ets_mt": round(total / 1e6, 2),
        "cost_beur": round(total * EUA_PRICE / 1e9, 2),
        "top10_share_pct": round(float(g.head(10)["ets_t"].sum()) / total * 100, 1),
    },
    "top25": top25,
}
(HERE / "data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                                encoding="utf-8")
print(f"companies {payload['totals']['companies']} | ETS {payload['totals']['ets_mt']} Mt | "
      f"cost €{payload['totals']['cost_beur']} bn")
