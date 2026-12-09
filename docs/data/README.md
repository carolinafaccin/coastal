# National mode: data

Results of the national mode (`python pipeline.py --only national`), so that the numbers can be used without running Earth Engine. Source: MapBiomas Collection 9 (land use and land cover, 30 m) and the IBGE 2024 municipal mesh; own calculations. All areas in km², from the true area of each pixel; 1985 and 2023 are the two years compared.

- `coastal_municipalities_1985_2023.csv`: one row per municipality. 288 rows: the 279 municipalities that IBGE lists as facing the sea (`coastal` = True) and the 9 municipalities of the paper's study area (AULINOR) that do not face it (`coastal` = False, kept for the comparison with the paper).
- `coastal_states_1985_2023.csv`: the same columns summed over the 279 coastal municipalities of each state (17 rows), with `municipalities` counting them and the shares recomputed from the sums.

## Columns

| Column | Meaning |
|---|---|
| `cd_mun`, `nm_mun`, `sigla_uf`, `nm_regia` | IBGE municipality code and name, state and region |
| `coastal` | Listed by IBGE as facing the sea (*município defrontante com o mar*) |
| `aulinor` | One of the 20 municipalities of the Litoral Norte urban agglomeration (RS), the paper's study area |
| `municipality_km2` | Municipal area from the IBGE mesh |
| `classified_km2` | Part of it inside the MapBiomas map in 2023. Lower than the municipal area where the boundary takes in sea or bays (Florianópolis, Vitória, Palhoça, Governador Celso Ramos, Capão da Canoa); 0 in Fernando de Noronha, which is outside the map |
| `urban_1985_km2`, `urban_2023_km2` | Urban area (MapBiomas class 24) |
| `new_urban_km2` | Urban in 2023 and not in 1985 |
| `urban_lost_km2` | Urban in 1985 and not in 2023 (reclassification or loss) |
| `beach_dune_km2` | New urban area that was beach, dune and sand spot in 1985 (class 23) |
| `restinga_km2` | ... wooded or herbaceous restinga (classes 49, 50) |
| `mangrove_km2` | ... mangrove (class 5) |
| `salt_flat_km2` | ... salt flat, *apicum* (class 32) |
| `wetland_km2` | ... wetland (class 11) |
| `other_km2` | ... any other class: farmland, pasture, mosaic of uses, forest, grassland, water, other non-vegetated |
| `unobserved_km2` | ... not observed in 1985 (class 27 or no data) |
| `of_which_grassland_km2` | Part of `other_km2` that was grassland (class 12), which the paper counted with wetland; see the README on whether it is a coastal ecosystem |
| `growth_km2`, `growth_pct` | `urban_2023_km2 - urban_1985_km2`, absolute and relative to 1985. `growth_pct` is empty when there was no urban area in 1985 and very large when there was almost none |
| `coastal_ecosystems_km2` | Sum of the five coastal ecosystems (beach and dune, restinga, mangrove, salt flat, wetland) |
| `coastal_ecosystems_pct` | `coastal_ecosystems_km2` as a share of the new urban area traced to a 1985 class (`new_urban_km2 - unobserved_km2`) |

`new_urban_km2` equals the sum of the six cover columns (`beach_dune_km2` to `other_km2`) plus `unobserved_km2`. Values have four decimals; at 30 m, one pixel is about 0.0008 km².
