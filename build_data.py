#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_data.py
Ranking of shipping companies by EU ETS carbon-cost exposure, built from the
EU MRV 2024 public dataset (EMSA/THETIS-MRV), which reports each ship's
ETS-scoped CO2 and its DoC company (ISM manager).

Also crosses each company's fleet with the vessels calling at Brazilian ports
(Brazil Vessel Call Intelligence dataset) to measure how much European carbon
cost travels with the fleet that serves Brazil.
"""
from __future__ import annotations
import json
from pathlib import Path
import pandas as pd

EUA_PRICE = 80.0   # EUR/t, reference Jul/2026 (spot ~79.6)

HERE = Path(__file__).resolve().parent
MRV_XLSX = next((HERE.parent / "Brazil_Vessel_Call_Intelligence" / "europe").glob("*MRV*"))
PORT_CALLS = HERE.parent / "Brazil_Vessel_Call_Intelligence" / "data" / "port_calls.csv"

df = pd.read_excel(MRV_XLSX, sheet_name="2024 Full ERs", skiprows=2)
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

br = set()
if PORT_CALLS.exists():
    pc = pd.read_csv(PORT_CALLS)
    br = set(pd.to_numeric(pc["imo"], errors="coerce").dropna().astype(int))
d["br"] = d["ship_imo"].isin(br)

g = d.groupby("co_imo").agg(
    name=("co_name", lambda s: s.mode().iloc[0]),
    ships=("ship_imo", "nunique"),
    ets_t=("ets", "sum"),
    br_ships=("br", "sum"),
    top_type=("ship_type", lambda s: s.mode().iloc[0]),
).sort_values("ets_t", ascending=False)

total = float(g["ets_t"].sum())
serve_br = g[g["br_ships"] > 0]

top25 = [{
    "rank": i + 1,
    "name": r["name"],
    "ships": int(r["ships"]),
    "ets_t": round(float(r["ets_t"]), 0),
    "cost_meur": round(float(r["ets_t"]) * EUA_PRICE / 1e6, 1),
    "br_ships": int(r["br_ships"]),
    "top_type": r["top_type"],
} for i, (_, r) in enumerate(g.head(25).iterrows())]

payload = {
    "meta": {
        "source": "EU MRV 2024 (EMSA/THETIS-MRV), full emission reports; "
                  "companies = DoC holders (ISM managers) as reported",
        "eua_price": EUA_PRICE,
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
    "brazil": {
        "companies": int(len(serve_br)),
        "companies_pct": round(len(serve_br) / len(g) * 100, 1),
        "ets_mt": round(float(serve_br["ets_t"].sum()) / 1e6, 2),
        "cost_beur": round(float(serve_br["ets_t"].sum()) * EUA_PRICE / 1e9, 2),
        "note": "Vessels observed at Itaguai, Itaqui and Paranagua (2019-2025), "
                "Brazil Vessel Call Intelligence dataset",
    },
    "top25": top25,
}
(HERE / "data.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2),
                                encoding="utf-8")
print(f"companies {payload['totals']['companies']} | ETS {payload['totals']['ets_mt']} Mt | "
      f"cost €{payload['totals']['cost_beur']} bn | Brazil-serving €{payload['brazil']['cost_beur']} bn")
