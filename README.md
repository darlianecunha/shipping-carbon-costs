# Who Pays for Shipping's Carbon?

**3,633 shipping companies ranked by EU ETS carbon-cost exposure, from the verified emissions of 14,355 vessels (EU MRV 2025)**

[![Live site](https://img.shields.io/badge/Live-shipping--carbon--costs.vercel.app-2ea44f)](https://shipping-carbon-costs.vercel.app/)
[![Licence: CC BY 4.0](https://img.shields.io/badge/Licence-CC%20BY%204.0-lightgrey.svg)](LICENSE)
[![Data: EMSA THETIS-MRV](https://img.shields.io/badge/Data-EMSA%20THETIS--MRV-blue)](https://mrv.emsa.europa.eu/)

<p align="center">
  <img src="docs/gallery/shot_hero.png" width="820" alt="Who pays for shipping's carbon: headline indicators and top-20 ranking">
</p>

## What this is

Since 2024, ships calling at EU ports pay for their CO₂ under the EU Emissions Trading System. This project takes the public EMSA file for reporting year 2025, keeps only full emission reports, sums the ETS-scoped CO₂ of each Document-of-Compliance holder, and prices it at €83.92 per allowance (EEX auction clearing price, 3 December 2026). One HTML file, one JSON file, no backend.

| Indicator (2025 verified data, full obligation, €83.92/EUA) | Value |
|---|---|
| Total maritime ETS-scoped CO₂ (full reports) | 88.7 Mt |
| Total carbon bill at full obligation | **€7.45 bn per year** (€5.21 bn at the 70% due for 2025) |
| Largest single exposure | MSC Shipmanagement Ltd: €450 m per year (435 ships) |
| Concentration | Top 10 companies = 21.0% of the bill |

## Gallery

| The bill by company | How concentrated it is |
|---|---|
| <img src="docs/gallery/fig01_top15_companies.png" width="420"> | <img src="docs/gallery/fig02_concentration.png" width="420"> |
| **Top 25 by dominant ship type** | |
| <img src="docs/gallery/fig03_ets_by_type.png" width="420"> | |

## Reproducing

1. Download the *Publication of information* file for the 2025 reporting period from [EMSA / THETIS-MRV](https://mrv.emsa.europa.eu/) (free).
2. Adjust the paths and the allowance price at the top of `build_data.py`, then:

```bash
python3 build_data.py          # writes data.json
python3 -m http.server         # preview at http://localhost:8000
```

3. Deploy to Vercel (framework: Other) or GitHub Pages. The page fetches `data.json`, so it must be served over HTTP.

## Repository map

| Path | Content |
|---|---|
| `index.html` | The site: chart and full ranking table |
| `data.json` | Aggregated ranking consumed by the page |
| `build_data.py` | Rebuilds `data.json` from the EMSA source file |
| `docs/gallery/` | Figures used in this README |

## Method and caveats

- ETS-scoped CO₂ = the MRV field "CO₂ emissions to be reported under Directive 2003/87/EC" (100% of intra-EU voyages and time at berth, 50% of extra-EU voyages), full emission reports only.
- Partial reports (ships that changed company during the year) are left out, because they may overlap with full reports; they hold a further 3.6 Mt of ETS-scoped CO₂.
- Source file: EU MRV 2025 publication, version 95, downloaded on 21 November 2026.
- Companies are **DoC holders (ISM managers)** as legally reported; large groups may appear split across subsidiaries (the three MSC entities in the top 25 add up to about 8.5 Mt). The ranking reflects reported responsibility, not corporate consolidation.
- Cost = verified ETS CO₂ × €83.92/EUA (reference price: EEX auction clearing price of 3 December 2026; a parameter in the script). Surrender obligation phase-in: 40% for 2024, 70% for 2025, 100% from 2026. Figures are shown at full obligation unless stated.

## Related projects

- [shipping-methane-monitor](https://github.com/darlianecunha/shipping-methane-monitor): verified CH₄ and N₂O from the same MRV files, including the 2026 ETS methane bill
- [vessel-efficiency-ml](https://github.com/darlianecunha/vessel-efficiency-ml): predicting CO₂ efficiency grades from EU MRV data

## How to cite

Metadata in [`CITATION.cff`](CITATION.cff).

> Cunha, D. R. (2026). *Who pays for shipping's carbon? 3,633 shipping companies ranked by EU ETS carbon-cost exposure (EU MRV 2025)* [Software and dataset]. GitHub. https://github.com/darlianecunha/shipping-carbon-costs

```bibtex
@software{cunha2026carboncosts,
  author = {Cunha, Darliane Ribeiro},
  title  = {Who pays for shipping's carbon? 3,633 shipping companies ranked by EU ETS carbon-cost exposure (EU MRV 2025)},
  year   = {2026},
  url    = {https://github.com/darlianecunha/shipping-carbon-costs}
}
```

## Author and licence

**Darliane Ribeiro Cunha, PhD**. Research: maritime decarbonisation, port sustainability analytics, SDG implementation. [ribeirocunha.com](https://ribeirocunha.com) · [ORCID 0000-0003-2548-1237](https://orcid.org/0000-0003-2548-1237)

Data: © EMSA, public information. Analysis, figures and site: [CC BY 4.0](LICENSE).
