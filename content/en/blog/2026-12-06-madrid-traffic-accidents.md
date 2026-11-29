---
title: "Predicting injury severity in Madrid traffic accidents with open data"
title_es: "Predecir la gravedad de los accidentes de tráfico en Madrid con datos abiertos"
date: 2026-12-06T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "How I combined Madrid's open traffic accident register with AEMET weather data, built 89 features and compared 29 classifiers in one call to predict how badly each person involved was hurt."
description_es: "Cómo combiné el registro abierto de accidentes de tráfico de Madrid con datos meteorológicos de AEMET, construí 89 variables y comparé 29 clasificadores de una sola vez para predecir la gravedad de las lesiones de cada persona implicada."
summary: "108,238 people involved in Madrid traffic accidents, weather from AEMET and 29 classifiers compared in one call. A walk through the data, the pipeline and what the best model learns."
summary_es: "108.238 personas implicadas en accidentes de tráfico en Madrid, meteorología de AEMET y 29 clasificadores comparados de una sola vez. Un recorrido por los datos, el pipeline y lo que aprende el mejor modelo."
readTime: 7
tags: [machine-learning, scikit-learn, pandas, tabular-data, open-data, madrid]
slug: "madrid-traffic-accidents"
---

{{< lang-panel en >}}
After a run of computer vision posts, this one is tabular. The [lazy-classifier-traffic-accidents-madrid](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid) project uses the City of Madrid's open data to predict **how badly a person was hurt in a traffic accident**. It is a good example of a problem where most of the work is joining and shaping public data, and where the class balance decides how you should read every metric.

## The data

Two public sources, joined by date:

- **Accidents:** the Municipal Police register since 2019. It has **one record per person involved** (drivers, passengers and pedestrians), with the time, district, accident type, vehicle type, age range, sex and alcohol test result.
- **Weather:** daily precipitation, mean temperature and sky condition from the **AEMET API**, the Spanish meteorological agency.

The target is the `lesividad` code, which records the medical outcome for each person:

| Code | Meaning | Share |
|---|---|---:|
| 14 | No medical care | 74.5 % |
| 7 | Care at the scene only | 13.5 % |
| 2 | Hospitalised 24 h or less | 4.0 % |
| 1 | Emergency care, not admitted | 2.8 % |
| 6 | Immediate care at a health centre | 2.7 % |
| 5 | Outpatient care afterwards | 1.3 % |
| 3 | Hospitalised more than 24 h (*serious*) | 1.2 % |
| 4 | Death within 24 h (*fatal*) | 0.08 % |

Three out of four people involved in an accident need no medical care at all. That shapes everything that follows.

## Building the features

The notebooks go from raw files to a modelling table in three steps:

1. **Weather** (`01 - API AEMET`): download the daily series and one-hot encode the sky condition.
2. **Wrangling** (`02 - Data Wrangling`): clean the accident register, join the weather by date, and one-hot encode district, accident type, person type, age range and time of day. The time of day is grouped into *peak*, *off-peak* and *night*.
3. **Modelling** (`03 - Lazy Classifier`): the final table has **108,238 rows and 89 features**.

Before modelling, every feature goes through `log(x + 1)` and a **PCA**. The first 16 components keep about **87 % of the variance**, which cuts the 89 sparse columns down to a compact, dense input.

## Comparing 29 models at once

[LazyPredict](https://github.com/shankarpandala/lazypredict) fits every scikit-learn classifier with default settings and returns a ranked table. It is a fast way to see which *family* of models suits the data before spending time on tuning. Rerunning the pipeline with current scikit-learn (1.9) on a stratified 80/20 split, the result is clear: **tree ensembles lead**.

| Model | Weighted F1 | Macro F1 |
|---|---:|---:|
| BaggingClassifier | **0.705** | **0.177** |
| Baseline: always "no medical care" | 0.636 | 0.095 |

The best model is about 7 points above a baseline that always predicts the majority class. Macro F1, which gives every class the same weight, nearly doubles.

## What the model learns

The per-class report shows where that gain comes from:

| Class | Precision | Recall |
|---|---:|---:|
| 14 No medical care | 0.833 | 0.931 |
| 7 Care at the scene | 0.325 | 0.254 |
| 2 Hospitalised ≤ 24 h | 0.176 | 0.116 |
| 3 Hospitalised > 24 h | 0.143 | 0.055 |

The model is reliable at recognising accidents where nobody needs care, and it starts to separate minor on-site care from the rest. The rarer and more serious outcomes are much harder. That is expected: with weather and coarse accident attributes, many of the factors that decide an injury, such as speed at impact, seat belt use or the exact point of collision, are simply not in the data.

## What I would add next

1. **A binary *serious or fatal* model.** It is the question road-safety teams care about most. Class weighting and calibrated probabilities would let it be evaluated by recall at a fixed alert rate.
2. **Group-aware validation.** Several people are often involved in the same accident. Splitting by accident, and then by time, gives the most realistic estimate for future accidents.
3. **Richer context.** Road type, speed limits and traffic volume from the city's other open datasets would add exactly the information the current features lack.
4. **Tuning the winner.** Bagging and Random Forest were run with default settings. A short hyperparameter search would be the next step.

The code, notebooks and processed data are in the [repository](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid). The source data comes from the City of Madrid open data portal and AEMET.

{{< /lang-panel >}}

{{< lang-panel es >}}
Después de varios artículos de visión artificial, este es tabular. El proyecto [lazy-classifier-traffic-accidents-madrid](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid) usa los datos abiertos del Ayuntamiento de Madrid para predecir **la gravedad de las lesiones de una persona en un accidente de tráfico**. Es un buen ejemplo de problema en el que la mayor parte del trabajo consiste en unir y dar forma a datos públicos, y en el que el reparto de clases decide cómo hay que leer cada métrica.

## Los datos

Dos fuentes públicas, unidas por fecha:

- **Accidentes:** el registro de la Policía Municipal desde 2019. Tiene **un registro por persona implicada** (conductores, pasajeros y peatones), con la hora, el distrito, el tipo de accidente, el tipo de vehículo, el rango de edad, el sexo y el resultado de la prueba de alcohol.
- **Meteorología:** precipitación diaria, temperatura media y estado del cielo de la **API de AEMET**, la Agencia Estatal de Meteorología.

El objetivo es el código `lesividad`, que recoge la asistencia sanitaria que recibió cada persona:

| Código | Significado | Proporción |
|---|---|---:|
| 14 | Sin asistencia sanitaria | 74,5 % |
| 7 | Asistencia solo en el lugar | 13,5 % |
| 2 | Ingreso de 24 h o menos | 4,0 % |
| 1 | Urgencias sin ingreso | 2,8 % |
| 6 | Asistencia inmediata en centro de salud | 2,7 % |
| 5 | Asistencia ambulatoria posterior | 1,3 % |
| 3 | Ingreso de más de 24 h (*grave*) | 1,2 % |
| 4 | Fallecido en 24 h (*mortal*) | 0,08 % |

Tres de cada cuatro personas implicadas en un accidente no necesitan ninguna asistencia sanitaria. Eso condiciona todo lo demás.

## Construcción de las variables

Los notebooks pasan de los archivos originales a una tabla de modelado en tres pasos:

1. **Meteorología** (`01 - API AEMET`): descargar las series diarias y codificar el estado del cielo con one-hot.
2. **Preparación** (`02 - Data Wrangling`): limpiar el registro de accidentes, unir la meteorología por fecha y codificar con one-hot el distrito, el tipo de accidente, el tipo de persona, el rango de edad y la franja horaria. La franja horaria se agrupa en *punta*, *valle* y *noche*.
3. **Modelado** (`03 - Lazy Classifier`): la tabla final tiene **108.238 filas y 89 variables**.

Antes de modelar, todas las variables pasan por `log(x + 1)` y por un **PCA**. Los 16 primeros componentes conservan alrededor del **87 % de la varianza**, lo que reduce las 89 columnas dispersas a una entrada compacta y densa.

## Comparar 29 modelos a la vez

[LazyPredict](https://github.com/shankarpandala/lazypredict) entrena todos los clasificadores de scikit-learn con su configuración por defecto y devuelve una tabla ordenada. Es una forma rápida de ver qué *familia* de modelos encaja con los datos antes de dedicar tiempo a ajustarlos. Al volver a ejecutar el pipeline con scikit-learn actual (1.9) sobre una división estratificada 80/20, el resultado es claro: **los ensembles de árboles van en cabeza**.

| Modelo | F1 ponderado | Macro F1 |
|---|---:|---:|
| BaggingClassifier | **0,705** | **0,177** |
| Referencia: siempre «sin asistencia» | 0,636 | 0,095 |

El mejor modelo queda unos 7 puntos por encima de una referencia que siempre predice la clase mayoritaria. El macro F1, que da el mismo peso a todas las clases, casi se duplica.

## Qué aprende el modelo

El informe por clase muestra de dónde sale esa mejora:

| Clase | Precisión | Recall |
|---|---:|---:|
| 14 Sin asistencia | 0,833 | 0,931 |
| 7 Asistencia en el lugar | 0,325 | 0,254 |
| 2 Ingreso ≤ 24 h | 0,176 | 0,116 |
| 3 Ingreso > 24 h | 0,143 | 0,055 |

El modelo reconoce con fiabilidad los accidentes en los que nadie necesita asistencia y empieza a separar la asistencia leve en el lugar del resto. Los desenlaces más raros y más graves son mucho más difíciles. Es lo esperable: con la meteorología y atributos generales del accidente, muchos de los factores que deciden una lesión, como la velocidad en el impacto, el uso del cinturón o el punto exacto de la colisión, simplemente no están en los datos.

## Qué añadiría después

1. **Un modelo binario de *grave o mortal*.** Es la pregunta que más interesa a los equipos de seguridad vial. Con pesos por clase y probabilidades calibradas, se podría evaluar por el recall a una tasa de alertas fija.
2. **Validación por grupos.** En un mismo accidente suelen verse implicadas varias personas. Dividir por accidente, y después por tiempo, da la estimación más realista para accidentes futuros.
3. **Más contexto.** El tipo de vía, los límites de velocidad y la intensidad de tráfico de otros conjuntos de datos abiertos de la ciudad aportarían justo la información que les falta a las variables actuales.
4. **Ajustar al ganador.** Bagging y Random Forest se ejecutaron con su configuración por defecto. Una búsqueda breve de hiperparámetros sería el siguiente paso.

El código, los notebooks y los datos procesados están en el [repositorio](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid). Los datos de origen son del portal de datos abiertos del Ayuntamiento de Madrid y de AEMET.

{{< /lang-panel >}}
