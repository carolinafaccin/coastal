# COASTAL

**Coastal Spatial Transformations: Analysis of Land-use.** A reproducible analysis of urban and land-cover change on the North Coast of Rio Grande do Sul, Brazil, from 1985 to 2023, with a focus on Osório, Tramandaí and Imbé.

It rebuilds, in Python, the calculations behind the paper
[*Padrões de transformação urbana e de uso e cobertura da terra no litoral norte: o caso de Osório, Tramandaí e Imbé*](https://seer.ufrgs.br/index.php/paraonde/article/view/150243)
(Faccin, Souza & Dalcin, 2026) and checks them against the numbers the paper reports. A **national mode** then asks the paper's question for the whole Brazilian coast: in the 279 municipalities facing the sea, how much of the land that became urban between 1985 and 2023 was beach, dune, restinga, mangrove, salt flat or wetland?

## Key results

### The paper: Litoral Norte of Rio Grande do Sul

The study area is **AULINOR**, the 20 municipalities of the Litoral Norte urban agglomeration.

- **Urban area grew 60%**, from 112 to 180 km² (+67.6 km²). Osório grew 79%, Tramandaí 26% and Imbé 17%.
- **The new urban land replaced coastal ecosystems.** Of the new urban area that can be traced to a 1985 land-cover class, 51% was beach, dune, restinga or wetland across AULINOR, rising to **85% in Tramandaí** and **76% in Imbé**.
- **Three growth patterns.** Osório has a dispersed, fragmented urban growth; Tramandaí, a major tourist center, shows continuous growth and densification; Imbé has rapid, seasonally driven growth that encroaches on dunes and coastal vegetation.
- **Population followed.** Imbé's population multiplied 3.6 times between the 1991 and 2022 censuses (7,352 to 26,824); Tramandaí's grew 2.7 times.

### National mode: the 279 municipalities facing the sea

With the most recent MapBiomas collection in Earth Engine, Collection 10. The paper used Collection 9; run on it, the national mode reproduces the paper's AULINOR numbers (see Validation), and its tables are kept in `docs/data/` for comparison.

- **Coastal urban area doubled.** From 3,397 km² in 1985 to 6,942 km² in 2023 (+104%), with 3,554 km² of new urban land.
- **424 km² of coastal ecosystems became urban land**, 12% of the new urban area: restinga 244 km², wetland 97 km², beach, dune and sand 78 km², salt flat (apicum) 3 km² and mangrove 2.5 km². The other 88% was farmland, pasture, mosaic of uses, forest and other cover.
- **Restinga in the Southeast and South, beach and dune in the Northeast.** In the coastal municipalities of Paraná, 50% of the new urban area was coastal ecosystem in 1985, in São Paulo 33% and in Santa Catarina 19%, almost all of it restinga. In Piauí (23%), Ceará (11%) and Rio Grande do Norte (8%) it was mostly beach and dune. In Amapá (46%) it was wetland: Macapá built over 17 km² of it.
- **Where it was most of the growth.** Among the 162 municipalities with at least 5 km² of new urban land, coastal ecosystems were 72% of it in São João da Barra (RJ), 70% in Luís Correia (PI), 64% in Matinhos (PR), 58% in Guaratuba (PR), 57% in Balneário Barra do Sul (SC), 56% in Bertioga (SP) and 53% in Itapoá (SC). In km², Macapá (17 km², wetland), Bertioga (13, restinga), Rio de Janeiro (12), São Francisco do Sul (11, restinga), Aquiraz (11, beach and dune) and Luís Correia (10) lead.
- **Case studies.** Pixel maps of nine of these places, from Bertioga to Macapá, and a port town against a second-home town on the same restinga, are in [docs/cases.md](docs/cases.md).

![Map of Bertioga showing urban land in 1985 and the land that became urban by 2023, most of it restinga behind the beaches](docs/img/cases/bertioga.png)

## Figures

### The paper

![Line chart of urban area from 1985 to 2023 in Osório, Tramandaí and Imbé](docs/img/urban_timeline.png)

![Map of Osório, Tramandaí and Imbé showing urban area in 1985 and new urban area by 2023 along the coast and around Osório](docs/img/map_urban_expansion.png)

![Dumbbell chart of urban area in 1985 and 2023 for the AULINOR municipalities](docs/img/urban_growth.png)

![Stacked bars showing which land cover the new urban area replaced in AULINOR, Osório, Tramandaí and Imbé, with beach, dune and wetland classes dominant in Imbé and Tramandaí](docs/img/land_replaced.png)

![Three stacked area charts of land cover by group from 1985 to 2023 for Osório, Tramandaí and Imbé, with the urban class growing at the top](docs/img/landcover_change.png)

![Land-cover maps of Osório, Tramandaí and Imbé in 1985 and 2023](docs/img/map_landcover.png)

### National mode

![Map of Brazil with the 279 municipalities facing the sea as circles sized by the coastal ecosystem area that became urban, largest in Macapá, Bertioga, Rio de Janeiro, São Francisco do Sul, Aquiraz and Luís Correia](docs/img/national_map.png)

![Stacked bars of the 20 municipalities that built the most over coastal ecosystems, led by Macapá (wetland), Bertioga and São Francisco do Sul (restinga), Rio de Janeiro and Aquiraz (beach and dune)](docs/img/national_top.png)

![Stacked bars of the share of the new urban area that was a coastal ecosystem in 1985 by state, from 12% on the whole coast to 33% in São Paulo, 46% in Amapá and 50% in Paraná](docs/img/national_states.png)

![Five regional maps of the coast with municipalities colored by the share of their new urban area that was a coastal ecosystem, highest on the coasts of Paraná, São Paulo and northern Santa Catarina, in Piauí and in the north of Rio de Janeiro state](docs/img/national_regions.png)

![Seventeen small maps, one per coastal state, with municipalities colored by the coastal ecosystem they built over most: wetland in Amapá, beach and dune in the Northeast, restinga in the Southeast and South](docs/img/national_states_maps.png)

The municipal and state tables behind these figures are in [`docs/data/`](docs/data/), with a data dictionary.

## How it works

```mermaid
flowchart LR
    A["MapBiomas polygons<br/>9 years, 20 municipalities"] --> C
    B["IBGE census population<br/>SIDRA API"] --> C
    H["MapBiomas Collection 10 (and 9)<br/>Earth Engine, 1985 → 2023"] --> N
    I["IBGE municipal mesh 2024<br/>municipalities facing the sea"] --> N
    C["pipeline.py<br/>faccin2026"] --> D["tables (CSV)"]
    C --> E["spatial (GPKG)"]
    C --> F["figures (PNG)"]
    C --> G["validation vs. the paper"]
    N["pipeline.py<br/>national"] --> D
    N --> F
    N --> K["AULINOR check<br/>rasters vs. the paper"]
```

**The paper (step `faccin2026`):**

1. **Land cover.** One polygon file per year (1985, 1990, ..., 2023), dissolved by class and municipality. Areas are recomputed from the geometry (SIRGAS 2000 / UTM 22S) and the 15 MapBiomas classes are grouped into 9 groups.
2. **Urban growth.** Urban area per municipality and year, absolute and relative change.
3. **What was replaced.** The 2023 urban polygons are overlaid on the 1985 land cover, leaving out land that was already urban.
4. **Population.** Resident population from the 1991, 2000, 2010 and 2022 censuses, downloaded from IBGE's SIDRA API.
5. **Validation.** The results are compared with the values published in the paper and with the original GIS workbook (see below).

**National mode (step `national`):**

1. **Municipalities.** The 279 that IBGE lists as facing the sea (2024 municipal mesh), plus the 9 AULINOR municipalities that do not, for the comparison with the paper.
2. **Transitions.** For each municipality, Google Earth Engine sums the area of every pair of classes (1985 class, 2023 class) in the MapBiomas Collection 10 maps (and, for the comparison with the paper, Collection 9), at the native 30 m grid. Pixel areas are true areas on the ellipsoid, and pixels cut by a boundary count in proportion to the part inside. The result, a table of about 30,000 rows, is cached; nothing national is downloaded.
3. **What the new urban land was.** New urban land is urban in 2023 and not in 1985. Its 1985 class is grouped into five coastal ecosystems (beach, dune and sand; restinga, wooded and herbaceous; mangrove; salt flat, the *apicum*; wetland) and other cover.
4. **AULINOR check.** The same numbers for AULINOR, side by side with the paper and with the polygon reproduction; the pipeline stops if they drift from the paper (see Validation).

## Run it

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp config/config.local.json.example config/config.local.json # set sources_dir, outputs_dir, gee_project
earthengine authenticate                         # once, for the national mode
python pipeline.py                               # both analyses + README images
python pipeline.py --only faccin2026             # the paper: tables, validation, figures
python pipeline.py --only national               # the national mode: tables and figures
python pipeline.py --only national docs --figures-only   # redraw figures only
python pipeline.py --only national --refresh-gee # query Earth Engine again
python pipeline.py --only national --collection 9    # the national mode with one collection only
python pipeline.py --only cases docs             # case-study maps and docs/cases.md
pytest                                           # unit tests + validation against the paper
```

The first national run queries Earth Engine for 288 municipalities in batches of 10 (about half an hour) and caches the result; later runs take seconds. The `docs` step copies the README figures to `docs/img/` and the national tables to `docs/data/`.

`config/config.local.json` (gitignored) sets:

| Key | Purpose |
|---|---|
| `sources_dir` | Shared raw-data catalog. Reads the AULINOR polygons from `_projetos/aulinor/`, the IBGE municipal mesh from `ibge/malha_municipal/2024/t1/`, and saves the IBGE population download under `ibge/censo/populacao_municipal_sidra/t0/` |
| `outputs_dir` | This project's outputs: `tables/`, `spatial/`, `figures/`, `cache/` |
| `gee_project` | Google Earth Engine cloud project, for the national mode (not needed once the cache exists) |

## Outputs (`outputs_dir`)

| File | Content |
|---|---|
| `tables/urban_growth_1985_2023.csv` | Urban area in 1985 and 2023 by municipality, km² and % |
| `tables/urban_area_by_year.csv` | Urban area by municipality and year |
| `tables/landcover_area_by_class.csv` | Area by year, municipality and MapBiomas class |
| `tables/land_replaced_by_urban.csv`, `land_replaced_shares.csv` | 1985 land cover of the new urban area |
| `tables/population_census.csv`, `population_growth.csv` | Census population and growth |
| `tables/qa_coverage.csv` | Classified vs. unclassified area per year |
| `tables/validation.csv` | Computed vs. published values |
| `spatial/aulinor_urban_expansion.gpkg` | Layers `urban_1985`, `urban_2023`, `urban_new` |
| `tables/national/coastal_municipalities_1985_2023.csv` | National mode, one row per municipality: urban area in 1985 and 2023, new urban area by 1985 cover (km²), share of coastal ecosystems |
| `tables/national/coastal_states_1985_2023.csv` | The same, summed by state |
| `tables/national/aulinor_check.csv`, `aulinor_validation.csv` | AULINOR: paper, polygons and rasters side by side, and the check against the paper |
| `tables/national/collection9/`, `figures/collection9/` | The national mode with Collection 9, the paper's (the AULINOR validation runs on it) |
| `figures/cases/`, `cache/cases/` | Case-study maps and the Earth Engine rasters behind them (`.npz`) |
| `cache/gee_transitions_c9_1985_2023.csv` | Earth Engine result: km² by municipality, 1985 class and 2023 class (with a `.txt` noting the asset and date); `c9` and `c10` for each collection |
| `figures/*.png` | All figures (copied to `docs/img/` for this README) |

## Validation

`pipeline.py` stops with an error if a computed value drifts from the published one.

| Check | Published | Computed |
|---|---|---|
| AULINOR urban area 1985 (km²) | 112 | 112.0 |
| AULINOR urban area 2023 (km²) | 180 | 179.7 |
| AULINOR urban growth | 60% | 60.4% |
| Imbé urban growth | +2.6 km² (17.1%) | +2.65 km² (17.1%) |
| Tramandaí urban growth | +4.7 km² (26.2%) | +4.71 km² (26.2%) |
| Osório urban growth | 79% | 78.8% |
| Imbé population, 2022 / 1991 | 3.6x | 3.65x |
| Urban area vs. the original GIS workbook, 172 municipality-years | n/a | max difference 0.014 km² |

### National mode vs. the paper

The paper was written in 2025 with MapBiomas data up to 2023, which points to Collection 9 (1985–2023), and the rasters confirm it: run on Collection 9, the national mode reproduces the paper's AULINOR numbers to within 0.1 km², and `pipeline.py` stops with an error if they drift (`tables/national/aulinor_validation.csv`). The table also shows Collection 10, the one the national mode uses:

| Check | Paper | Polygons (paper reproduction) | Rasters, Collection 9 | Rasters, Collection 10 |
|---|---|---|---|---|
| AULINOR urban area 1985 (km²) | 112 | 112.0 | 112.1 | 143.4 |
| AULINOR urban area 2023 (km²) | 180 | 179.7 | 179.8 | 198.6 |
| AULINOR urban growth | 60% | 60.4% | 60.4% | 38.4% |
| Osório urban growth | 79% | 78.8% | 78.8% | 79.6% |
| Tramandaí urban growth | 26.2% | 26.2% | 26.2% | 14.2% |
| Imbé urban growth | 17.1% | 17.1% | 17.1% | 6.1% |
| New urban area on beach, dune, restinga, wetland or grassland: AULINOR | 51% | 50.7% | 50.7% | 24.2% |
| the same, Tramandaí | 85% | 85.0% | 85.0% | 85.2% |
| the same, Imbé | 76% | 76.3% | 76.3% | 75.6% |

**Why Collection 10 differs: the beach towns in 1985.** Collection 10 maps 31 km² more urban land in AULINOR in 1985, and Earth Engine shows what Collection 9 called those pixels: 30.6 km² were beach, dune and sand. They are the beach towns laid out on the sand before 1985 (Palmares do Sul 10.6 km² of urban land in 1985 in Collection 10 against 3.5 in Collection 9, Cidreira 11.8 against 6.0, Balneário Pinhal 11.4 against 6.2): streets and lots with few houses, which Collection 9 saw as sand and Collection 10 sees as town. Of the 21 km² of beach and dune that became urban in the paper, 20.8 km² were already urban in 1985 in Collection 10. With more urban land at the start, growth is lower (38% instead of 60%). Osório, inland, grows 79–80% in both. Each MapBiomas collection reprocesses the whole series, so its 1985 map changes too; the MapBiomas Collection 11 municipal statistics give almost the same 1985 urban area as Collection 10.

**The national mode uses Collection 10**, the most recent in Earth Engine, and keeps Collection 9 as the record that reproduces the paper (its municipal table is in `docs/data/`, with the suffix `_collection9`). Over the whole coast the two give similar totals (Collection 9: 2,999 km² of urban land in 1985 and 6,195 km² in 2023, 3,209 km² of new urban land and 449 km² of coastal ecosystems built over, 14%, against 12% in Collection 10), but single municipalities can differ a lot: in Fortaleza, Collection 9 traces 25 km² of the new urban area to restinga and Collection 10 almost none, and in Macapá the share falls from 96% to 42% because Collection 10 sees twice as much new urban land. Check a municipality in both collections before reading much into it.

## Notes on the data

- **Source:** MapBiomas annual land use and land cover, 1985–2023, clipped to the AULINOR municipalities and vectorized in a GIS beforehand. The pipeline starts from those polygons, not from the original rasters.
- **Unclassified land.** The yearly polygon files leave 0.4% to 2% of the municipal area without a class (for example, pixels not observed by the satellite). It is reported in `qa_coverage.csv`, not filled. Because of it, about 6% of the new urban area (3.8 km²) cannot be traced to a 1985 class and is left out of the "what was replaced" shares.
- **Leftover polygons.** Six of the nine yearly files carry polygons without a class or without a municipality, a by-product of the GIS dissolve. They are dropped on load; none can be urban.
- **Regional population.** The 20 AULINOR municipalities grew 27.0% between 2010 and 2022. The paper reports 25.8% for its region, probably a different municipality set, so that value is not part of the validation.
- **National mode, source.** MapBiomas Collection 10, Earth Engine asset `projects/mapbiomas-public/assets/brazil/lulc/collection10/mapbiomas_brazil_collection10_coverage_v2` (Collection 9: `projects/mapbiomas-public/assets/brazil/lulc/collection9/mapbiomas_collection90_integration_v1`), bands `classification_1985` and `classification_2023`. The public GeoTIFF downloads were not reachable when this mode was written (December 2026), so the sums run in Earth Engine. Municipal boundaries are simplified to about 5 m before the query.
- **National mode, what counts as a coastal ecosystem.** Beach, dune and sand (class 23), wooded and herbaceous restinga (49, 50), mangrove (5), salt flat or *apicum* (32) and wetland (11). Grassland (12) is left out, unlike the paper's "wetland and grassland" group, because in the national map it is mostly inland grassland. Grassland on the sandy coastal plain is herbaceous restinga in the Brazilian legal definition (CONAMA Resolution 417/2009), but class 12 does not tell it apart from inland grassland. The municipal table still reports it (`of_which_grassland_km2`). Counting it would raise the national share from 12% to 13%, but Rio Grande do Sul's from 17% to 51% (Collection 10); for AULINOR it is the difference between 37% (national definition) and the paper's 51%.
- **National mode, municipalities.** IBGE's 2024 list of municipalities facing the sea has 279 municipalities; its file has 280 rows because it also carries the Lagoa dos Patos (RS), an "operational area" of the municipal mesh (a water body, not a municipality), which is left out here. Fernando de Noronha (PE) is one of the 279 but is outside the MapBiomas map of Brazil and has no data. In Florianópolis, Vitória, Governador Celso Ramos and Palhoça, 8–18% of the municipal area (bays inside the boundary) is outside the classified area. Land that was urban in 1985 and not in 2023 (13 km² on the whole coast) is reported apart, as `urban_lost_km2`.

## Repository layout

```
pipeline.py            orchestrator (steps faccin2026, national, docs)
src/coastal/
  config.py            paths from config/config.local.json
  classes.py           MapBiomas classes, groups and brand colors
  landcover.py         load the polygons
  metrics.py           urban growth, replaced land, QA, validation
  national.py          national mode: Earth Engine transitions, municipal table, AULINOR check
  population.py        IBGE SIDRA download
  figures.py           figures
  style.py             figure style: source line and repository name
  brand.py             visual identity (colors, palettes, Source Code Pro, layout); copied
                       from the author's brand repository, do not edit here
tests/                 synthetic unit tests (paper and national mode) + validation against the paper
docs/img/, docs/data/  README figures; national tables and their data dictionary
```

## Credits

Paper: Faccin, C. R.; Souza, J. L.; Dalcin, G. K. (2026). *Padrões de transformação urbana e de uso e cobertura da terra no litoral norte: o caso de Osório, Tramandaí e Imbé.* Para Onde!?, UFRGS.

Data: [MapBiomas](https://mapbiomas.org/) (land use and land cover; Collection 10 for the national mode, Collection 9 for the comparison with the paper) and [IBGE](https://www.ibge.gov.br/) (census population, 2024 municipal mesh and the list of municipalities facing the sea). Figures use the Source Code Pro typeface (SIL Open Font License).

## License

GNU General Public License v3.0, see [LICENSE](LICENSE).
