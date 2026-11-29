---
title: "One number for a CS2 player: building a performance score from HLTV stats"
title_es: "Un solo número para un jugador de CS2: un score de rendimiento con estadísticas de HLTV"
date: 2026-12-20T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "How my HLTV scraper collects team and player statistics for the top 2024 Counter-Strike lineups and combines win rate, K/D, Rating 2.1 and Impact into a single 0–1 performance score."
description_es: "Cómo mi scraper de HLTV recoge estadísticas de equipos y jugadores de las mejores alineaciones de Counter-Strike de 2024 y combina winrate, K/D, Rating 2.1 e Impact en un único score de rendimiento de 0 a 1."
summary: "108 professional Counter-Strike players, 38 statistics each and a weighted score that ranks them from 0 to 1. How the data is collected, how the score is built and what it says about 2024."
summary_es: "108 jugadores profesionales de Counter-Strike, 38 estadísticas por jugador y un score ponderado que los ordena de 0 a 1. Cómo se recogen los datos, cómo se construye el score y qué dice de 2024."
readTime: 6
tags: [cs2, esports, data-analysis, pandas, web-scraping, metrics]
slug: "hltv-performance-score"
---

{{< lang-panel en >}}
Every esports fan eventually wants to reduce a player to one number. My [hltv-scraper](https://github.com/jparedesDS/hltv-scraper) does exactly that for Counter-Strike. It collects team and player statistics from HLTV, the reference statistics site for the professional scene, and adds a `SCORE_PERFORMANCE` column that ranks every player from 0 to 1. The repository includes a ready-made dataset: the top 2024 lineups before the Shanghai Major.

## Collecting the data

The script drives a browser with **Selenium** and parses each page with **BeautifulSoup**. It starts from HLTV's team statistics for a date range, opens each lineup, and then each player in that lineup. Every player row combines two views:

- **Team level:** maps played and map win rate for that lineup.
- **Player level:** Rating 2.1, HLTV Impact, KAST, K/D, opening kills, damage per round, grenade damage, kills by weapon type (rifle, sniper, SMG, pistol), headshot percentage and more.

On top of the raw columns, the script derives ratios that are easier to compare between players: kills per map, opening efficiency, the share of kills by weapon type and contribution per round. The published file has **108 players from 19 lineups and 38 columns**, saved to Excel.

## Building the score

The score combines four of those columns. Each one is scaled to 0–1 across the dataset with a min-max scaler, and then they are weighted and summed:

| Statistic | What it captures | Weight |
|---|---|---:|
| Win rate | How often the lineup wins | 30 % |
| K/D | Kills per death | 30 % |
| Rating 2.1 | HLTV's overall rating | 20 % |
| HLTV Impact | Multi-kills and opening kills | 20 % |

```python
key_columns = ["winrate", "K/D Ratio", "Rating 2.1", "hltvImpact"]
normalized = MinMaxScaler().fit_transform(df[key_columns])
score = normalized @ [0.3, 0.3, 0.2, 0.2]
```

The design choice is deliberate. The score blends **team success** with **individual output**, so a player ranks highest by playing very well on a team that also wins.

## What it says about 2024

| # | Player | Lineup | Win rate | Rating 2.1 | Score |
|---:|---|---|---:|---:|---:|
| 1 | donk | Spirit | 0.69 | 1.36 | **0.981** |
| 2 | m0NESY | G2 | 0.66 | 1.27 | 0.875 |
| 3 | sh1ro | Spirit | 0.69 | 1.19 | 0.820 |
| 4 | malbsMd | G2 | 0.66 | 1.18 | 0.717 |
| 5 | NiKo | G2 | 0.66 | 1.16 | 0.698 |
| 6 | w0nderful | Natus Vincere | 0.65 | 1.12 | 0.677 |
| 7 | jL | Natus Vincere | 0.65 | 1.14 | 0.660 |
| 8 | XANTARES | Eternal Fire | 0.57 | 1.19 | 0.657 |

A few things stand out:

- **donk's 2024 was exceptional.** A 1.36 rating over 141 maps puts donk almost at the maximum of every individual column, on the lineup with the best win rate.
- **Spirit and G2 dominate the top five.** Both had a star and strong results, which is exactly what the formula rewards.
- **XANTARES is the clearest individual case.** Eternal Fire's win rate is lower than that of the teams around it, and XANTARES still reaches eighth on a 1.19 rating.

The extra columns are useful on their own. Sorting by sniper kill share separates the AWPers immediately, and opening efficiency picks out the entry players. That is the kind of exploration the spreadsheet is built for.

## How the components relate

On this dataset, the individual statistics move together. The correlation between K/D and Rating 2.1 is **0.86**, and between Rating 2.1 and Impact **0.90**. That makes sense, because Rating 2.1 is itself built from kills, deaths, damage and impact. Win rate behaves differently, with a correlation of about 0.1–0.2 with the others. That is why it adds a separate dimension to the score: team success.

## Next steps

1. **A fixed reference scale.** Scaling against a fixed reference season, instead of the current table, would let scores be compared across years and events.
2. **Weighting by sample size.** Maps played range from 17 to 162. A Bayesian average would give players with long seasons more weight than short runs.
3. **Role-aware versions.** Separate weights for AWPers, entry players and support roles, using the weapon and opening-kill columns the scraper already collects.
4. **More teams.** The 19 lineups come from a top-team filter. Widening the date range or the ranking filter would cover more of the scene.

## A note on scraping

HLTV is a small independent site that many people rely on. If you rerun the script, keep the date range narrow, cache the pages you have already fetched, and respect the site's terms.

The script and the 2024 spreadsheet are in the [hltv-scraper repository](https://github.com/jparedesDS/hltv-scraper). Statistics © HLTV.org.

{{< /lang-panel >}}

{{< lang-panel es >}}
Todo aficionado a los esports acaba queriendo reducir a un jugador a un solo número. Mi [hltv-scraper](https://github.com/jparedesDS/hltv-scraper) hace justo eso con Counter-Strike. Recoge estadísticas de equipos y jugadores de HLTV, la web de referencia de la escena profesional, y añade una columna `SCORE_PERFORMANCE` que ordena a cada jugador de 0 a 1. El repositorio incluye un dataset ya preparado: las mejores alineaciones de 2024 antes del Major de Shanghái.

## Recoger los datos

El script maneja un navegador con **Selenium** y analiza cada página con **BeautifulSoup**. Parte de las estadísticas de equipos de HLTV para un rango de fechas, abre cada alineación y después cada jugador de esa alineación. Cada fila de jugador combina dos niveles:

- **Equipo:** mapas jugados y porcentaje de mapas ganados por esa alineación.
- **Jugador:** Rating 2.1, HLTV Impact, KAST, K/D, primeras bajas, daño por ronda, daño con granadas, bajas por tipo de arma (rifle, francotirador, subfusil, pistola), porcentaje de headshots y más.

Además de las columnas originales, el script calcula ratios que facilitan comparar jugadores: bajas por mapa, eficiencia en las primeras bajas, el porcentaje de bajas por tipo de arma y la contribución por ronda. El archivo publicado tiene **108 jugadores de 19 alineaciones y 38 columnas**, guardado en Excel.

## Construir el score

El score combina cuatro de esas columnas. Cada una se escala a 0–1 sobre todo el dataset con un escalado min-max, y después se ponderan y se suman:

| Estadística | Qué recoge | Peso |
|---|---|---:|
| Winrate | Con qué frecuencia gana la alineación | 30 % |
| K/D | Bajas por muerte | 30 % |
| Rating 2.1 | La valoración global de HLTV | 20 % |
| HLTV Impact | Bajas múltiples y primeras bajas | 20 % |

```python
key_columns = ["winrate", "K/D Ratio", "Rating 2.1", "hltvImpact"]
normalized = MinMaxScaler().fit_transform(df[key_columns])
score = normalized @ [0.3, 0.3, 0.2, 0.2]
```

La elección es deliberada. El score mezcla el **éxito del equipo** con el **rendimiento individual**, así que el jugador que más puntúa es el que juega muy bien en un equipo que además gana.

## Qué dice de 2024

| # | Jugador | Alineación | Winrate | Rating 2.1 | Score |
|---:|---|---|---:|---:|---:|
| 1 | donk | Spirit | 0,69 | 1,36 | **0,981** |
| 2 | m0NESY | G2 | 0,66 | 1,27 | 0,875 |
| 3 | sh1ro | Spirit | 0,69 | 1,19 | 0,820 |
| 4 | malbsMd | G2 | 0,66 | 1,18 | 0,717 |
| 5 | NiKo | G2 | 0,66 | 1,16 | 0,698 |
| 6 | w0nderful | Natus Vincere | 0,65 | 1,12 | 0,677 |
| 7 | jL | Natus Vincere | 0,65 | 1,14 | 0,660 |
| 8 | XANTARES | Eternal Fire | 0,57 | 1,19 | 0,657 |

Hay varias cosas que destacan:

- **El 2024 de donk fue excepcional.** Un rating de 1,36 en 141 mapas sitúa a donk casi en el máximo de todas las columnas individuales, en la alineación con mejor winrate.
- **Spirit y G2 dominan el top 5.** Los dos tenían una estrella y buenos resultados, que es justo lo que premia la fórmula.
- **XANTARES es el caso individual más claro.** El winrate de Eternal Fire es más bajo que el de los equipos que le rodean, y aun así llega al octavo puesto con un rating de 1,19.

Las columnas adicionales son útiles por sí solas. Ordenar por el porcentaje de bajas con francotirador separa a los AWPers al instante, y la eficiencia en primeras bajas señala a los que abren las jugadas. Es el tipo de exploración para el que está pensada la hoja de cálculo.

## Cómo se relacionan los componentes

En este dataset, las estadísticas individuales se mueven juntas. La correlación entre K/D y Rating 2.1 es de **0,86**, y entre Rating 2.1 e Impact de **0,90**. Tiene sentido, porque el Rating 2.1 ya se construye a partir de bajas, muertes, daño e impacto. El winrate se comporta de otra forma, con una correlación de 0,1–0,2 con las demás. Por eso aporta al score una dimensión distinta: el éxito del equipo.

## Siguientes pasos

1. **Una escala de referencia fija.** Escalar contra una temporada de referencia fija, en lugar de la tabla actual, permitiría comparar scores entre años y torneos.
2. **Ponderar por tamaño de muestra.** Los mapas jugados van de 17 a 162. Una media bayesiana daría más peso a las temporadas largas que a las rachas cortas.
3. **Versiones por rol.** Pesos distintos para AWPers, jugadores de entrada y roles de apoyo, usando las columnas de armas y primeras bajas que el scraper ya recoge.
4. **Más equipos.** Las 19 alineaciones salen de un filtro de equipos top. Ampliar el rango de fechas o el filtro del ranking cubriría más parte de la escena.

## Una nota sobre el scraping

HLTV es una web pequeña e independiente de la que depende mucha gente. Si vuelves a ejecutar el script, limita el rango de fechas, guarda en caché las páginas que ya hayas descargado y respeta las condiciones del sitio.

El script y la hoja de cálculo de 2024 están en el [repositorio hltv-scraper](https://github.com/jparedesDS/hltv-scraper). Estadísticas © HLTV.org.

{{< /lang-panel >}}
