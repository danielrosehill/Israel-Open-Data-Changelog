# Israel Open Data Changelog

What appeared on [data.gov.il](https://data.gov.il), month by month, newest first.

**1197 datasets** across **124 months** — 2015-12 to 2026-07. Generated 2026-07-27 from the CKAN API.

The portal publishes a catalogue but no changelog: there is no way to ask it *what is new since I last looked*. Every dataset does carry a reliable `metadata_created`, so that history can be reconstructed and then kept current. This repo is that reconstruction.

- One folder per month: `months/YYYY-MM/` with a `README.md` table and a `datasets.csv`.
- Rebuild with [`./build.sh`](./build.sh) — idempotent, so only real changes show as a diff.
- Method, API quirks and caveats: [`docs/method.md`](./docs/method.md).

## Timeline

| Year | Added | |
| --- | ---: | --- |
| [2026](#2026) | 30 | ███████ |
| [2025](#2025) | 50 | ███████████ |
| [2024](#2024) | 73 | ████████████████ |
| [2023](#2023) | 64 | ██████████████ |
| [2022](#2022) | 116 | ██████████████████████████ |
| [2021](#2021) | 117 | ██████████████████████████ |
| [2020](#2020) | 103 | ███████████████████████ |
| [2019](#2019) | 131 | █████████████████████████████ |
| [2018](#2018) | 134 | ██████████████████████████████ |
| [2017](#2017) | 181 | ████████████████████████████████████████ |
| [2016](#2016) | 85 | ███████████████████ |
| [2015](#2015) | 113 | █████████████████████████ |

Peak month is **2015-12** with 113 datasets — the portal's initial seed load rather than a burst of publishing. 4 months in the span saw no additions (2016-02, 2017-02, 2017-04, 2023-01).

Whole-timeline aggregate: [`additions-by-month.csv`](./additions-by-month.csv).

## Months

### 2026

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| July | 4 | 2 | [`2026-07/`](./months/2026-07/) · [csv](./months/2026-07/datasets.csv) |
| June | 4 | 2 | [`2026-06/`](./months/2026-06/) · [csv](./months/2026-06/datasets.csv) |
| May | 6 | 3 | [`2026-05/`](./months/2026-05/) · [csv](./months/2026-05/datasets.csv) |
| April | 1 | 1 | [`2026-04/`](./months/2026-04/) · [csv](./months/2026-04/datasets.csv) |
| March | 6 | 4 | [`2026-03/`](./months/2026-03/) · [csv](./months/2026-03/datasets.csv) |
| February | 4 | 4 | [`2026-02/`](./months/2026-02/) · [csv](./months/2026-02/datasets.csv) |
| January | 5 | 5 | [`2026-01/`](./months/2026-01/) · [csv](./months/2026-01/datasets.csv) |

### 2025

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 3 | 3 | [`2025-12/`](./months/2025-12/) · [csv](./months/2025-12/datasets.csv) |
| November | 1 | 1 | [`2025-11/`](./months/2025-11/) · [csv](./months/2025-11/datasets.csv) |
| October | 5 | 3 | [`2025-10/`](./months/2025-10/) · [csv](./months/2025-10/datasets.csv) |
| September | 6 | 4 | [`2025-09/`](./months/2025-09/) · [csv](./months/2025-09/datasets.csv) |
| August | 4 | 4 | [`2025-08/`](./months/2025-08/) · [csv](./months/2025-08/datasets.csv) |
| July | 1 | 1 | [`2025-07/`](./months/2025-07/) · [csv](./months/2025-07/datasets.csv) |
| June | 5 | 3 | [`2025-06/`](./months/2025-06/) · [csv](./months/2025-06/datasets.csv) |
| May | 8 | 5 | [`2025-05/`](./months/2025-05/) · [csv](./months/2025-05/datasets.csv) |
| April | 4 | 4 | [`2025-04/`](./months/2025-04/) · [csv](./months/2025-04/datasets.csv) |
| March | 2 | 2 | [`2025-03/`](./months/2025-03/) · [csv](./months/2025-03/datasets.csv) |
| February | 9 | 7 | [`2025-02/`](./months/2025-02/) · [csv](./months/2025-02/datasets.csv) |
| January | 2 | 2 | [`2025-01/`](./months/2025-01/) · [csv](./months/2025-01/datasets.csv) |

### 2024

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 5 | 4 | [`2024-12/`](./months/2024-12/) · [csv](./months/2024-12/datasets.csv) |
| November | 3 | 2 | [`2024-11/`](./months/2024-11/) · [csv](./months/2024-11/datasets.csv) |
| October | 6 | 5 | [`2024-10/`](./months/2024-10/) · [csv](./months/2024-10/datasets.csv) |
| September | 14 | 6 | [`2024-09/`](./months/2024-09/) · [csv](./months/2024-09/datasets.csv) |
| August | 4 | 4 | [`2024-08/`](./months/2024-08/) · [csv](./months/2024-08/datasets.csv) |
| July | 12 | 8 | [`2024-07/`](./months/2024-07/) · [csv](./months/2024-07/datasets.csv) |
| June | 4 | 2 | [`2024-06/`](./months/2024-06/) · [csv](./months/2024-06/datasets.csv) |
| May | 6 | 5 | [`2024-05/`](./months/2024-05/) · [csv](./months/2024-05/datasets.csv) |
| April | 2 | 2 | [`2024-04/`](./months/2024-04/) · [csv](./months/2024-04/datasets.csv) |
| March | 9 | 8 | [`2024-03/`](./months/2024-03/) · [csv](./months/2024-03/datasets.csv) |
| February | 3 | 3 | [`2024-02/`](./months/2024-02/) · [csv](./months/2024-02/datasets.csv) |
| January | 5 | 4 | [`2024-01/`](./months/2024-01/) · [csv](./months/2024-01/datasets.csv) |

### 2023

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 6 | 5 | [`2023-12/`](./months/2023-12/) · [csv](./months/2023-12/datasets.csv) |
| November | 3 | 3 | [`2023-11/`](./months/2023-11/) · [csv](./months/2023-11/datasets.csv) |
| October | 4 | 3 | [`2023-10/`](./months/2023-10/) · [csv](./months/2023-10/datasets.csv) |
| September | 5 | 5 | [`2023-09/`](./months/2023-09/) · [csv](./months/2023-09/datasets.csv) |
| August | 5 | 4 | [`2023-08/`](./months/2023-08/) · [csv](./months/2023-08/datasets.csv) |
| July | 4 | 4 | [`2023-07/`](./months/2023-07/) · [csv](./months/2023-07/datasets.csv) |
| June | 5 | 4 | [`2023-06/`](./months/2023-06/) · [csv](./months/2023-06/datasets.csv) |
| May | 8 | 6 | [`2023-05/`](./months/2023-05/) · [csv](./months/2023-05/datasets.csv) |
| April | 2 | 2 | [`2023-04/`](./months/2023-04/) · [csv](./months/2023-04/datasets.csv) |
| March | 15 | 5 | [`2023-03/`](./months/2023-03/) · [csv](./months/2023-03/datasets.csv) |
| February | 7 | 4 | [`2023-02/`](./months/2023-02/) · [csv](./months/2023-02/datasets.csv) |

### 2022

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 3 | 3 | [`2022-12/`](./months/2022-12/) · [csv](./months/2022-12/datasets.csv) |
| November | 6 | 5 | [`2022-11/`](./months/2022-11/) · [csv](./months/2022-11/datasets.csv) |
| October | 18 | 4 | [`2022-10/`](./months/2022-10/) · [csv](./months/2022-10/datasets.csv) |
| September | 11 | 6 | [`2022-09/`](./months/2022-09/) · [csv](./months/2022-09/datasets.csv) |
| August | 11 | 6 | [`2022-08/`](./months/2022-08/) · [csv](./months/2022-08/datasets.csv) |
| July | 24 | 3 | [`2022-07/`](./months/2022-07/) · [csv](./months/2022-07/datasets.csv) |
| June | 10 | 5 | [`2022-06/`](./months/2022-06/) · [csv](./months/2022-06/datasets.csv) |
| May | 16 | 7 | [`2022-05/`](./months/2022-05/) · [csv](./months/2022-05/datasets.csv) |
| April | 5 | 3 | [`2022-04/`](./months/2022-04/) · [csv](./months/2022-04/datasets.csv) |
| March | 7 | 6 | [`2022-03/`](./months/2022-03/) · [csv](./months/2022-03/datasets.csv) |
| February | 2 | 2 | [`2022-02/`](./months/2022-02/) · [csv](./months/2022-02/datasets.csv) |
| January | 3 | 2 | [`2022-01/`](./months/2022-01/) · [csv](./months/2022-01/datasets.csv) |

### 2021

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 8 | 5 | [`2021-12/`](./months/2021-12/) · [csv](./months/2021-12/datasets.csv) |
| November | 7 | 5 | [`2021-11/`](./months/2021-11/) · [csv](./months/2021-11/datasets.csv) |
| October | 5 | 4 | [`2021-10/`](./months/2021-10/) · [csv](./months/2021-10/datasets.csv) |
| September | 11 | 7 | [`2021-09/`](./months/2021-09/) · [csv](./months/2021-09/datasets.csv) |
| August | 6 | 6 | [`2021-08/`](./months/2021-08/) · [csv](./months/2021-08/datasets.csv) |
| July | 6 | 6 | [`2021-07/`](./months/2021-07/) · [csv](./months/2021-07/datasets.csv) |
| June | 10 | 7 | [`2021-06/`](./months/2021-06/) · [csv](./months/2021-06/datasets.csv) |
| May | 14 | 7 | [`2021-05/`](./months/2021-05/) · [csv](./months/2021-05/datasets.csv) |
| April | 11 | 6 | [`2021-04/`](./months/2021-04/) · [csv](./months/2021-04/datasets.csv) |
| March | 26 | 6 | [`2021-03/`](./months/2021-03/) · [csv](./months/2021-03/datasets.csv) |
| February | 5 | 3 | [`2021-02/`](./months/2021-02/) · [csv](./months/2021-02/datasets.csv) |
| January | 8 | 3 | [`2021-01/`](./months/2021-01/) · [csv](./months/2021-01/datasets.csv) |

### 2020

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 11 | 8 | [`2020-12/`](./months/2020-12/) · [csv](./months/2020-12/datasets.csv) |
| November | 14 | 7 | [`2020-11/`](./months/2020-11/) · [csv](./months/2020-11/datasets.csv) |
| October | 8 | 5 | [`2020-10/`](./months/2020-10/) · [csv](./months/2020-10/datasets.csv) |
| September | 4 | 3 | [`2020-09/`](./months/2020-09/) · [csv](./months/2020-09/datasets.csv) |
| August | 9 | 5 | [`2020-08/`](./months/2020-08/) · [csv](./months/2020-08/datasets.csv) |
| July | 5 | 1 | [`2020-07/`](./months/2020-07/) · [csv](./months/2020-07/datasets.csv) |
| June | 7 | 7 | [`2020-06/`](./months/2020-06/) · [csv](./months/2020-06/datasets.csv) |
| May | 17 | 7 | [`2020-05/`](./months/2020-05/) · [csv](./months/2020-05/datasets.csv) |
| April | 6 | 5 | [`2020-04/`](./months/2020-04/) · [csv](./months/2020-04/datasets.csv) |
| March | 3 | 3 | [`2020-03/`](./months/2020-03/) · [csv](./months/2020-03/datasets.csv) |
| February | 4 | 3 | [`2020-02/`](./months/2020-02/) · [csv](./months/2020-02/datasets.csv) |
| January | 15 | 4 | [`2020-01/`](./months/2020-01/) · [csv](./months/2020-01/datasets.csv) |

### 2019

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 21 | 10 | [`2019-12/`](./months/2019-12/) · [csv](./months/2019-12/datasets.csv) |
| November | 34 | 6 | [`2019-11/`](./months/2019-11/) · [csv](./months/2019-11/datasets.csv) |
| October | 3 | 2 | [`2019-10/`](./months/2019-10/) · [csv](./months/2019-10/datasets.csv) |
| September | 39 | 3 | [`2019-09/`](./months/2019-09/) · [csv](./months/2019-09/datasets.csv) |
| August | 3 | 3 | [`2019-08/`](./months/2019-08/) · [csv](./months/2019-08/datasets.csv) |
| July | 3 | 3 | [`2019-07/`](./months/2019-07/) · [csv](./months/2019-07/datasets.csv) |
| June | 1 | 1 | [`2019-06/`](./months/2019-06/) · [csv](./months/2019-06/datasets.csv) |
| May | 4 | 4 | [`2019-05/`](./months/2019-05/) · [csv](./months/2019-05/datasets.csv) |
| April | 4 | 3 | [`2019-04/`](./months/2019-04/) · [csv](./months/2019-04/datasets.csv) |
| March | 5 | 3 | [`2019-03/`](./months/2019-03/) · [csv](./months/2019-03/datasets.csv) |
| February | 1 | 1 | [`2019-02/`](./months/2019-02/) · [csv](./months/2019-02/datasets.csv) |
| January | 13 | 6 | [`2019-01/`](./months/2019-01/) · [csv](./months/2019-01/datasets.csv) |

### 2018

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 23 | 9 | [`2018-12/`](./months/2018-12/) · [csv](./months/2018-12/datasets.csv) |
| November | 36 | 8 | [`2018-11/`](./months/2018-11/) · [csv](./months/2018-11/datasets.csv) |
| October | 12 | 4 | [`2018-10/`](./months/2018-10/) · [csv](./months/2018-10/datasets.csv) |
| September | 4 | 4 | [`2018-09/`](./months/2018-09/) · [csv](./months/2018-09/datasets.csv) |
| August | 10 | 5 | [`2018-08/`](./months/2018-08/) · [csv](./months/2018-08/datasets.csv) |
| July | 4 | 3 | [`2018-07/`](./months/2018-07/) · [csv](./months/2018-07/datasets.csv) |
| June | 8 | 7 | [`2018-06/`](./months/2018-06/) · [csv](./months/2018-06/datasets.csv) |
| May | 19 | 10 | [`2018-05/`](./months/2018-05/) · [csv](./months/2018-05/datasets.csv) |
| April | 3 | 2 | [`2018-04/`](./months/2018-04/) · [csv](./months/2018-04/datasets.csv) |
| March | 8 | 5 | [`2018-03/`](./months/2018-03/) · [csv](./months/2018-03/datasets.csv) |
| February | 6 | 4 | [`2018-02/`](./months/2018-02/) · [csv](./months/2018-02/datasets.csv) |
| January | 1 | 1 | [`2018-01/`](./months/2018-01/) · [csv](./months/2018-01/datasets.csv) |

### 2017

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 31 | 7 | [`2017-12/`](./months/2017-12/) · [csv](./months/2017-12/datasets.csv) |
| November | 91 | 5 | [`2017-11/`](./months/2017-11/) · [csv](./months/2017-11/datasets.csv) |
| October | 7 | 5 | [`2017-10/`](./months/2017-10/) · [csv](./months/2017-10/datasets.csv) |
| September | 7 | 4 | [`2017-09/`](./months/2017-09/) · [csv](./months/2017-09/datasets.csv) |
| August | 3 | 3 | [`2017-08/`](./months/2017-08/) · [csv](./months/2017-08/datasets.csv) |
| July | 9 | 6 | [`2017-07/`](./months/2017-07/) · [csv](./months/2017-07/datasets.csv) |
| June | 13 | 4 | [`2017-06/`](./months/2017-06/) · [csv](./months/2017-06/datasets.csv) |
| May | 7 | 5 | [`2017-05/`](./months/2017-05/) · [csv](./months/2017-05/datasets.csv) |
| March | 6 | 1 | [`2017-03/`](./months/2017-03/) · [csv](./months/2017-03/datasets.csv) |
| January | 7 | 3 | [`2017-01/`](./months/2017-01/) · [csv](./months/2017-01/datasets.csv) |

### 2016

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 2 | 2 | [`2016-12/`](./months/2016-12/) · [csv](./months/2016-12/datasets.csv) |
| November | 1 | 1 | [`2016-11/`](./months/2016-11/) · [csv](./months/2016-11/datasets.csv) |
| October | 3 | 1 | [`2016-10/`](./months/2016-10/) · [csv](./months/2016-10/datasets.csv) |
| September | 10 | 2 | [`2016-09/`](./months/2016-09/) · [csv](./months/2016-09/datasets.csv) |
| August | 7 | 4 | [`2016-08/`](./months/2016-08/) · [csv](./months/2016-08/datasets.csv) |
| July | 10 | 2 | [`2016-07/`](./months/2016-07/) · [csv](./months/2016-07/datasets.csv) |
| June | 6 | 3 | [`2016-06/`](./months/2016-06/) · [csv](./months/2016-06/datasets.csv) |
| May | 7 | 3 | [`2016-05/`](./months/2016-05/) · [csv](./months/2016-05/datasets.csv) |
| April | 20 | 2 | [`2016-04/`](./months/2016-04/) · [csv](./months/2016-04/datasets.csv) |
| March | 18 | 2 | [`2016-03/`](./months/2016-03/) · [csv](./months/2016-03/datasets.csv) |
| January | 1 | 1 | [`2016-01/`](./months/2016-01/) · [csv](./months/2016-01/datasets.csv) |

### 2015

| Month | Added | Publishers | Index |
| --- | ---: | ---: | --- |
| December | 113 | 19 | [`2015-12/`](./months/2015-12/) · [csv](./months/2015-12/datasets.csv) |

## Related

| Repo | What it holds |
| --- | --- |
| [Israel-Open-Data-Resources](https://github.com/danielrosehill/Israel-Open-Data-Resources) | Catalogue snapshots, the CKAN API documentation, bilingual PDF catalogue, index of Israeli open-data projects |
| [Israel-Open-Data-Catalogue-Translations](https://github.com/danielrosehill/Israel-Open-Data-Catalogue-Translations) | Hebrew→English mapping keyed by dataset slug (source of the English hints here) |
