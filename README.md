# Who Pays for Shipping's Carbon?

Ranking of **3,303 shipping companies by EU ETS carbon-cost exposure**, built from the verified
emissions of 12,610 vessels in the EU MRV 2024 public dataset. One HTML file, one JSON file,
no backend.

## Headline findings (2024 verified data, cost at full obligation, €80/EUA)

| Indicator | Value |
|---|---|
| Total maritime ETS-scoped CO₂ | 87.3 Mt |
| Total carbon bill at full obligation | **€6.99 bn/yr** |
| Largest single exposure | MSC Shipmanagement Ltd: €427 m/yr (374 ships) |
| Concentration | Top 10 companies = 21.5% of the entire bill |
| **Brazil connection** | 40% of all ETS shipping companies also serve Brazilian ports; together they carry **€3.76 bn/yr**, 54% of the total |

The Brazil cross uses the vessels observed at Itaguaí, Itaqui and Paranaguá (2019-2025) in the
[Brazil Vessel Call Intelligence](https://brazil-vessel-call-intelligence.vercel.app/) dataset
(DOI: [10.5281/zenodo.21144510](https://doi.org/10.5281/zenodo.21144510)).

## Files

| File | Purpose |
|---|---|
| `index.html` | The site (chart + full ranking table) |
| `data.json` | Aggregated ranking consumed by the page |
| `build_data.py` | Rebuilds `data.json` from the EMSA source file |

## Reproducing

1. Download the *Publication of information* file (2024 reporting period) from
   [EMSA / THETIS-MRV](https://mrv.emsa.europa.eu/) (free).
2. Adjust the paths at the top of `build_data.py` and run `python3 build_data.py`.
3. Serve locally (`python3 -m http.server`) or deploy to Vercel (framework: Other).

## Method & caveats

- ETS-scoped CO₂ = the MRV field "CO2 emissions to be reported under Directive 2003/87/EC"
  (100% intra-EU voyages and at berth, 50% extra-EU voyages), full emission reports only.
- Companies are **DoC holders (ISM managers)** as legally reported; large groups may appear
  split across subsidiaries. The ranking reflects reported responsibility, not corporate
  consolidation.
- Cost = verified ETS CO₂ × €80/EUA (reference price, July 2026; parameter in the script).
  Surrender obligation phase-in: 40% for 2024, 70% for 2025, 100% from 2026; figures shown
  at full obligation unless stated.

## Author

**Darliane Ribeiro Cunha, PhD**.
Research: maritime decarbonisation, port sustainability analytics, SDG implementation.

## Licence

Data: © EMSA (public information). Analysis and site: CC-BY 4.0.
