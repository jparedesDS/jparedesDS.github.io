---
title: "One number for a CS2 player: what my HLTV performance score actually measures"
title_es: "Un solo número para un jugador de CS2: qué mide de verdad mi score de rendimiento de HLTV"
date: 2026-12-20T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "My HLTV scraper ranks players with a weighted score of win rate, K/D, Rating 2.1 and Impact. On the 2024 data, 40% of that score is team strength, the three individual stats largely repeat each other, and the scale moves when one player is removed."
description_es: "Mi scraper de HLTV ordena a los jugadores con un score ponderado de winrate, K/D, Rating 2.1 e Impact. Con los datos de 2024, el 40 % de ese score es la fuerza del equipo, las tres estadísticas individuales se repiten entre sí y la escala cambia al quitar a un solo jugador."
summary: "108 professional Counter-Strike players, four statistics and one weighted formula. Taking the formula apart shows what the ranking really rewards, and why donk's lead says less than it seems."
summary_es: "108 jugadores profesionales de Counter-Strike, cuatro estadísticas y una fórmula ponderada. Desmontar la fórmula muestra qué premia de verdad la clasificación y por qué la ventaja de donk dice menos de lo que parece."
readTime: 8
tags: [cs2, esports, data-analysis, pandas, web-scraping, metrics, evaluation, evaluacion]
slug: "hltv-performance-score"
---

{{< lang-panel en >}}
Every esports fan eventually wants to reduce a player to one number. My [hltv-scraper](https://github.com/jparedesDS/hltv-scraper) does exactly that. It collects team and player statistics from HLTV and adds a `SCORE_PERFORMANCE` column that ranks everyone from 0 to 1. This post takes that column apart using the dataset in the repository: the top 2024 lineups before the Shanghai Major.

## The data and the formula

The script drives a browser with Selenium, parses each team and player page with BeautifulSoup and writes one row per player and lineup. The published file has **108 rows from 19 lineups** and 38 columns: win rate, K/D, Rating 2.1, HLTV Impact, KAST, opening kills, kills by weapon type, damage per round and more.

The score combines four of those columns. Each one is min-max scaled to 0–1 across the 108 rows, and then they are weighted and summed:

```python
key_columns = ["winrate", "K/D Ratio", "Rating 2.1", "hltvImpact"]
normalized = MinMaxScaler().fit_transform(df[key_columns])
score = normalized @ [0.3, 0.3, 0.2, 0.2]
```

The top of the ranking looks reasonable:

| # | Player | Lineup | Win rate | Rating 2.1 | Score |
|---:|---|---|---:|---:|---:|
| 1 | donk | Spirit | 0.69 | 1.36 | **0.981** |
| 2 | m0NESY | G2 | 0.66 | 1.27 | 0.875 |
| 3 | sh1ro | Spirit | 0.69 | 1.19 | 0.820 |
| 4 | malbsMd | G2 | 0.66 | 1.18 | 0.717 |
| 5 | NiKo | G2 | 0.66 | 1.16 | 0.698 |

A ranking that puts donk first in 2024 will not surprise anyone. The question is whether the formula behind it measures what its name says.

## Problem 1: 30% of the score is the team

The win rate in the table is the **lineup's** map win rate. Every player in a lineup gets the same value: the standard deviation of win rate inside each lineup is exactly 0. So the largest weight in the formula, 30%, goes to something no individual player owns.

Its effect is bigger than the weight suggests:

- On average, win rate contributes **39.5% of a player's score**. The spread of win rates is wide (0.32 to 0.69), so after scaling it takes large values.
- **40.6% of the variance in the score is between lineups.** Knowing only a player's team already explains two fifths of where they rank.

The players who move most when you compare the score with Rating 2.1 alone show it clearly:

| Player | Lineup | Win rate | Rating 2.1 | Rank by rating | Rank by score |
|---|---|---:|---:|---:|---:|
| deko | Aurora | 0.32 | 1.11 | 24 | **73** |
| KENSI | Aurora | 0.32 | 1.03 | 62 | **104** |
| chopper | Spirit | 0.69 | 0.94 | 100 | **63** |
| Snax | G2 | 0.66 | 0.92 | 103 | **77** |

deko played well on a team that lost, and drops 49 places. chopper, Spirit's in-game leader, has one of the lowest ratings in the table and climbs about 37 places on the team's results. You can argue that an in-game leader's value does not show up in kills, and that is true. But then the score is rewarding that value by accident, through a number the whole team shares.

## Problem 2: the individual stats are the same signal three times

The other 70% is split between K/D, Rating 2.1 and Impact. Their correlations on this dataset:

| | Win rate | K/D | Rating 2.1 | Impact |
|---|---:|---:|---:|---:|
| **K/D** | 0.15 | 1 | 0.86 | 0.59 |
| **Rating 2.1** | 0.20 | 0.86 | 1 | 0.90 |
| **Impact** | 0.11 | 0.59 | 0.90 | 1 |

That is expected: Rating 2.1 is itself built from kills, deaths, damage, KAST and Impact. Adding K/D and Impact on top mostly re-weights the same information. It does not add new information, and it tilts the score towards players who frag (entry fraggers and AWPers) and away from support roles. That is why the Spearman correlation between the score and **Rating 2.1 alone** is already 0.88.

## Problem 3: the scale belongs to this table only

Min-max scaling maps the best and worst player in the table to 1 and 0. Every score therefore depends on who else is in the file.

Removing donk alone and recomputing:

- m0NESY's score rises from **0.875 to 0.965**, and he becomes the new maximum.
- Every other player's score rises by **0.043** on average.

So a score of 0.70 does not mean anything outside this table. It cannot be compared across periods, events or a different selection of teams. Run the scraper again after the next major and the same performance gets a different number.

Two related details:

- **Sample size is ignored.** Maps played range from 17 to 162, and 19 players have fewer than 40 maps. A 1.10 rating over 17 maps counts exactly the same as one over 160.
- **The selection of teams decides who can rank.** The 19 lineups do not include Vitality, so a player like ZywOo cannot appear at all. A "top 20" built from this table is a top 20 of these lineups, not of the year.

## What a better score would look like

1. **Drop team win rate, or replace it with an individual contribution.** Round-level data such as rounds won after the player's opening kill, or round-swing metrics, at least attach the result to the player.
2. **Pick one composite and add what it misses.** Take Rating 2.1 (or its successor) as the base and add only signals it does not contain, such as utility damage, flash assists or trades, ideally per role.
3. **Scale against a fixed reference.** Use z-scores against a reference population, or percentiles within a fixed season. Then 0.70 means the same thing next month.
4. **Shrink small samples.** A simple Bayesian average pulls players with few maps towards the mean, so 17 maps cannot outrank a full season by luck.
5. **Validate it against something.** Rank correlation with an external ranking, or the ability to predict next-period rating, is the minimum test for any score that claims to measure "performance".

The current score does not do that last step. It is a reasonable sort order for a fan's spreadsheet. It is not yet a measurement.

## A note on scraping

HLTV is a small independent site that many people rely on. If you rerun the script, keep the date range narrow, cache the pages you have already fetched, and respect the site's terms. The analysis above uses only the spreadsheet already in the repository.

The script and the 2024 spreadsheet are in the [hltv-scraper repository](https://github.com/jparedesDS/hltv-scraper). Statistics © HLTV.org.

{{< /lang-panel >}}

{{< lang-panel es >}}
Todo aficionado a los esports acaba queriendo reducir a un jugador a un solo número. Mi [hltv-scraper](https://github.com/jparedesDS/hltv-scraper) hace justo eso. Recoge estadísticas de equipos y jugadores de HLTV y añade una columna `SCORE_PERFORMANCE` que ordena a todos de 0 a 1. Este artículo desmonta esa columna con el dataset que hay en el repositorio: las mejores alineaciones de 2024 antes del Major de Shanghái.

## Los datos y la fórmula

El script maneja un navegador con Selenium, analiza la página de cada equipo y cada jugador con BeautifulSoup y escribe una fila por jugador y alineación. El archivo publicado tiene **108 filas de 19 alineaciones** y 38 columnas: winrate, K/D, Rating 2.1, HLTV Impact, KAST, primeras bajas, bajas por tipo de arma, daño por ronda y más.

El score combina cuatro de esas columnas. Cada una se escala con min-max a 0–1 sobre las 108 filas, y después se ponderan y se suman:

```python
key_columns = ["winrate", "K/D Ratio", "Rating 2.1", "hltvImpact"]
normalized = MinMaxScaler().fit_transform(df[key_columns])
score = normalized @ [0.3, 0.3, 0.2, 0.2]
```

La parte alta de la clasificación parece razonable:

| # | Jugador | Alineación | Winrate | Rating 2.1 | Score |
|---:|---|---|---:|---:|---:|
| 1 | donk | Spirit | 0,69 | 1,36 | **0,981** |
| 2 | m0NESY | G2 | 0,66 | 1,27 | 0,875 |
| 3 | sh1ro | Spirit | 0,69 | 1,19 | 0,820 |
| 4 | malbsMd | G2 | 0,66 | 1,18 | 0,717 |
| 5 | NiKo | G2 | 0,66 | 1,16 | 0,698 |

Una clasificación que pone a donk primero en 2024 no sorprenderá a nadie. La pregunta es si la fórmula que hay detrás mide lo que dice su nombre.

## Problema 1: el 30 % del score es el equipo

El winrate de la tabla es el porcentaje de mapas ganados por la **alineación**. Todos los jugadores de una alineación tienen el mismo valor: la desviación típica del winrate dentro de cada alineación es exactamente 0. Así que el mayor peso de la fórmula, el 30 %, va a algo que no pertenece a ningún jugador.

Su efecto es mayor de lo que sugiere el peso:

- De media, el winrate aporta **el 39,5 % del score de un jugador**. El rango de winrates es amplio (de 0,32 a 0,69), así que tras el escalado toma valores grandes.
- **El 40,6 % de la varianza del score está entre alineaciones.** Saber solo el equipo de un jugador ya explica dos quintas partes de su posición.

Los jugadores que más se mueven al comparar el score con el Rating 2.1 a secas lo dejan claro:

| Jugador | Alineación | Winrate | Rating 2.1 | Puesto por rating | Puesto por score |
|---|---|---:|---:|---:|---:|
| deko | Aurora | 0,32 | 1,11 | 24 | **73** |
| KENSI | Aurora | 0,32 | 1,03 | 62 | **104** |
| chopper | Spirit | 0,69 | 0,94 | 100 | **63** |
| Snax | G2 | 0,66 | 0,92 | 103 | **77** |

deko jugó bien en un equipo que perdía y cae 49 puestos. chopper, que dirige el juego de Spirit, tiene uno de los ratings más bajos de la tabla y sube unos 37 puestos gracias a los resultados del equipo. Se puede argumentar que el valor de quien dirige no se refleja en las bajas, y es cierto. Pero entonces el score premia ese valor por casualidad, a través de un número que comparte todo el equipo.

## Problema 2: las estadísticas individuales son la misma señal tres veces

El 70 % restante se reparte entre K/D, Rating 2.1 e Impact. Sus correlaciones en este dataset:

| | Winrate | K/D | Rating 2.1 | Impact |
|---|---:|---:|---:|---:|
| **K/D** | 0,15 | 1 | 0,86 | 0,59 |
| **Rating 2.1** | 0,20 | 0,86 | 1 | 0,90 |
| **Impact** | 0,11 | 0,59 | 0,90 | 1 |

Es lo esperable: el Rating 2.1 ya se construye a partir de bajas, muertes, daño, KAST e Impact. Añadir el K/D y el Impact encima sobre todo vuelve a ponderar la misma información. No aporta información nueva, e inclina el score hacia los jugadores que matan mucho (los que abren las jugadas y los AWPers) y lo aleja de los roles de apoyo. Por eso la correlación de Spearman entre el score y el **Rating 2.1 a secas** ya es de 0,88.

## Problema 3: la escala solo vale para esta tabla

El escalado min-max lleva al mejor y al peor jugador de la tabla a 1 y a 0. Así que cada score depende de quién más esté en el archivo.

Al quitar solo a donk y volver a calcular:

- El score de m0NESY pasa de **0,875 a 0,965** y se convierte en el nuevo máximo.
- El score de todos los demás sube de media **0,043**.

Así que un score de 0,70 no significa nada fuera de esta tabla. No se puede comparar entre periodos, torneos o selecciones de equipos distintas. Si se vuelve a ejecutar el scraper después del próximo major, el mismo rendimiento saldrá con otro número.

Dos detalles relacionados:

- **Se ignora el tamaño de la muestra.** Los mapas jugados van de 17 a 162, y 19 jugadores tienen menos de 40. Un rating de 1,10 en 17 mapas cuenta exactamente igual que en 160.
- **La selección de equipos decide quién puede aparecer.** Entre las 19 alineaciones no está Vitality, así que un jugador como ZywOo ni siquiera puede aparecer. Un «top 20» sacado de esta tabla es un top 20 de estas alineaciones, no del año.

## Cómo sería un score mejor

1. **Quitar el winrate del equipo o sustituirlo por una contribución individual.** Datos por ronda, como las rondas ganadas tras la primera baja del jugador o las métricas de impacto en la ronda, al menos atribuyen el resultado al jugador.
2. **Elegir un único indicador compuesto y añadir solo lo que le falta.** Tomar el Rating 2.1 (o su sucesor) como base y sumar solo señales que no contiene, como el daño de utilidad, las asistencias con flash o los intercambios, a ser posible por rol.
3. **Escalar contra una referencia fija.** Usar z-scores frente a una población de referencia o percentiles dentro de una temporada fija. Así un 0,70 significa lo mismo el mes siguiente.
4. **Corregir las muestras pequeñas.** Una media bayesiana sencilla acerca a la media a los jugadores con pocos mapas, para que 17 mapas no superen por suerte a una temporada completa.
5. **Validarlo contra algo.** La correlación de rangos con una clasificación externa, o la capacidad de predecir el rating del periodo siguiente, es la prueba mínima para cualquier score que diga medir «rendimiento».

El score actual no da ese último paso. Es un orden razonable para la hoja de cálculo de un aficionado. Todavía no es una medida.

## Una nota sobre el scraping

HLTV es una web pequeña e independiente de la que depende mucha gente. Si vuelves a ejecutar el script, limita el rango de fechas, guarda en caché las páginas que ya hayas descargado y respeta las condiciones del sitio. El análisis de este artículo usa solo la hoja de cálculo que ya está en el repositorio.

El script y la hoja de cálculo de 2024 están en el [repositorio hltv-scraper](https://github.com/jparedesDS/hltv-scraper). Estadísticas © HLTV.org.

{{< /lang-panel >}}
