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

import sys
HERE = Path(__file__).resolve().parent
# EU MRV publication file: pass the path as the first argument, or keep the default below
# (the copy in this author's folder; version 95, downloaded on 21 November 2026).
MRV_VERSION = "version 95, downloaded 21 Nov 2026"
MRV_XLSX = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[2] / "01_portos-emissoes" / "IMO" / "mrv_publicacoes" / "EU_MRV_publication_2025_v95.xlsx"
try:
    from python_calamine import CalamineWorkbook  # much faster than openpyxl for this file
    def read(sheet):
        r = CalamineWorkbook.from_path(str(MRV_XLSX)).get_sheet_by_name(sheet).to_python()
        cols, seen = [], {}
        for c in r[2]:
            c = str(c); k = seen.get(c, 0); seen[c] = k + 1; cols.append(c if k == 0 else f"{c}.{k}")
        return pd.DataFrame(r[3:], columns=cols)
except ImportError:
    def read(sheet): return pd.read_excel(MRV_XLSX, sheet_name=sheet, skiprows=2)

df = read("2025 Full ERs")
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
# Partial emission reports (ships that changed company during the year) are left out of the ranking,
# because they may overlap with full reports; their ETS-scoped CO2 is reported as a caveat.
pdf = read("2025 Partial ERs"); pdf.columns = [str(c) for c in pdf.columns]
partial = float(pd.to_numeric(pdf[[c for c in pdf.columns if "2003/87/EC" in c and c.startswith("CO2")][0]], errors="coerce").fillna(0).sum())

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
        "source": "EU MRV 2025 (EMSA/THETIS-MRV, " + MRV_VERSION + "), full emission reports; "
                  "companies = DoC holders (ISM managers) as reported",
        "year": 2025,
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
        "cost_2025_phase_in_beur": round(total * EUA_PRICE * 0.70 / 1e9, 2),
        "partial_reports_ets_mt": round(partial / 1e6, 2),
        "top10_share_pct": round(float(g.head(10)["ets_t"].sum()) / total * 100, 1),
    },
    "top25": top25,
}
(HERE / "data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                                encoding="utf-8")
print(f"companies {payload['totals']['companies']} | ETS {payload['totals']['ets_mt']} Mt | "
      f"cost €{payload['totals']['cost_beur']} bn")
