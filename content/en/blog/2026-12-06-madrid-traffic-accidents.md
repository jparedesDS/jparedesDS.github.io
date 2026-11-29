---
title: "An F1 of 0.82 on misaligned labels: revisiting my Madrid traffic accident classifier"
title_es: "Un F1 de 0,82 con las etiquetas desalineadas: revisando mi clasificador de accidentes de tráfico de Madrid"
date: 2026-12-06T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "An old notebook predicted injury severity in Madrid traffic accidents with a 0.82 weighted F1. A pandas merge had shuffled the labels. With the labels back in place, the honest number is 0.705, and the serious cases are almost never caught."
description_es: "Un notebook antiguo predecía la gravedad de los heridos en accidentes de tráfico de Madrid con un F1 ponderado de 0,82. Un merge de pandas había descolocado las etiquetas. Con las etiquetas en su sitio, la cifra honesta es 0,705 y los casos graves casi nunca se detectan."
summary: "108,238 people involved in Madrid traffic accidents, 29 classifiers compared in one call and a best weighted F1 of 0.82. Rerunning it, I found the labels were not attached to the right rows."
summary_es: "108.238 personas implicadas en accidentes de tráfico en Madrid, 29 clasificadores comparados de una sola vez y un mejor F1 ponderado de 0,82. Al volver a ejecutarlo descubrí que las etiquetas no correspondían a sus filas."
readTime: 9
tags: [machine-learning, scikit-learn, pandas, tabular-data, open-data, madrid, evaluation, evaluacion]
slug: "madrid-traffic-accidents"
---

{{< lang-panel en >}}
The previous posts in this series questioned other people's favourite kind of number: a high mAP on a validation set that could not really fail. This one turns the same question on one of my own older projects, a tabular one, and the answer is less comfortable. The headline score was not inflated by an easy test set. It was produced by labels that had been moved to the wrong rows.

## The project

The [lazy-classifier-traffic-accidents-madrid](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid) repository predicts **how badly a person was hurt** in a Madrid traffic accident, using the city's open data:

- **Accidents:** the Municipal Police register since 2019, with **one record per person involved** (drivers, passengers and pedestrians).
- **Weather:** daily precipitation, mean temperature and sky condition from the AEMET API.
- **Target:** the `lesividad` code, nine values ranging from "no medical care" to "death within 24 hours".

After cleaning and one-hot encoding, the modelling table has **108,238 rows and 89 features**. The pipeline is short:

1. `log(x + 1)` on every feature.
2. PCA, keeping the first **16 components** (about 87 % of the variance).
3. A stratified 80/20 train/test split.
4. [LazyPredict](https://github.com/shankarpandala/lazypredict) to fit 29 scikit-learn classifiers in one call and rank them.

| Model | Weighted F1 (notebook) |
|---|---:|
| BaggingClassifier | **0.82** |
| ExtraTreesClassifier | 0.81 |
| RandomForestClassifier | 0.81 |
| XGBClassifier | 0.77 |
| LogisticRegression | 0.65 |
| DummyClassifier | 0.58 |

That looks like a clean result: a 24-point gap over the dummy baseline, with tree ensembles on top as you would expect for tabular data.

## The class balance

Before the bug, the context. The severity classes are extremely unbalanced:

| Code | Meaning | Rows | Share |
|---|---|---:|---:|
| 14 | No medical care | 80,590 | 74.5 % |
| 7 | Care at the scene only | 14,585 | 13.5 % |
| 2 | Hospitalised 24 h or less | 4,379 | 4.0 % |
| 1 | Emergency care, not admitted | 3,000 | 2.8 % |
| 6 | Immediate care at a health centre | 2,897 | 2.7 % |
| 5 | Outpatient care afterwards | 1,419 | 1.3 % |
| 3 | Hospitalised more than 24 h (*serious*) | 1,280 | 1.2 % |
| 4 | Death within 24 h (*fatal*) | 83 | 0.08 % |
| 77 | Unknown | 5 | 0.00 % |

A model that always answers "no medical care" is right three times out of four. That is why the dummy baseline already has a weighted F1 near 0.6, and why weighted F1 is a poor headline here: it is dominated by the class nobody needs a model for.

## The bug

To make the labels readable, the notebook maps each numeric code to a Spanish word and joins the mapping back with `pd.merge`:

```python
df8 = target.reset_index()
df9 = pd.DataFrame(list(zip(codes, words)), columns=("lesividad", "lesividadpalabra"))
df10 = pd.merge(df8, df9, on="lesividad")
y = df10["lesividadpalabra"]
```

The pandas version I used then returned an inner merge **grouped by key**: first every row with code 14, then every row with code 2, and so on. The result had a fresh 0…n index, so nothing looked wrong. But the feature matrix `X` was still in the original file order, and `train_test_split` pairs `X` and `y` **by position**.

The notebook's own output gives it away. The last five values of `y` are all `cuatro`, the word assigned to code 77, which only has five rows in the dataset. The last five rows of the table, printed a few cells earlier, have codes 14, 6, 14, 14 and 14.

Recreating that ordering on the same file, only **57.8 % of rows keep their true label**. Most of those are rows that happen to fall inside the large block of 14s.

A second, smaller slip was in the mapping itself. The list of words was written in numeric order, but the list of codes came from `unique()`, which follows appearance order. Code 2 became `siete`, code 7 became `seis`, and so on. It does not change the scores, since the mapping is still one-to-one, but any per-class report written with those names is wrong.

## Why misaligned labels still scored 0.82

You would expect shuffled labels to push every model down to the dummy baseline. They did not, and the reason is worth understanding.

The misaligned labels are not random. They come in long, contiguous blocks of rows. Neighbouring rows in the file share a lot: the people involved in the same accident sit next to each other and share the time, place, weather and accident type, and consecutive accidents share the day's weather. A tree ensemble can learn *which block a row sits in* from those features, and the block is exactly what the shifted label encodes. The model was learning the file's layout, not injury severity.

Rerunning the pipeline both ways with scikit-learn 1.9 makes the gap concrete:

| Labels | Model | Weighted F1 | Macro F1 |
|---|---|---:|---:|
| As in the notebook (misaligned) | Bagging | **0.824** | 0.441 |
| Correct | Bagging | **0.705** | 0.177 |
| Either | Dummy (most frequent) | 0.636 | 0.095 |

The 0.824 reproduces the notebook's 0.82. With the correct labels, the best model is about 7 points above always predicting "no medical care", not 24. (The notebook's dummy shows 0.58 because older scikit-learn defaulted to a stratified random dummy. Today's default predicts the majority class.)

## What the honest model gets right

The per-class report with the correct labels says more than the average:

| Class | Precision | Recall | Test rows |
|---|---:|---:|---:|
| 14 No medical care | 0.833 | 0.931 | 16,118 |
| 7 Care at the scene | 0.325 | 0.254 | 2,917 |
| 2 Hospitalised ≤ 24 h | 0.176 | 0.116 | 876 |
| 3 Hospitalised > 24 h | 0.143 | 0.055 | 256 |
| 4 Death within 24 h | 0.000 | 0.000 | 17 |

The model is good at recognising "nobody was hurt". It finds about 5 % of serious injuries and none of the 17 deaths in the test set. Reframed as a binary question, *serious or fatal versus everything else*, the same setup reaches 98.7 % accuracy and catches **4 of 273** serious or fatal cases. That is a recall of 1.5 %.

## A second leak, still there with the right labels

The dataset has one row per *person*, and the split was random over rows. Most accidents involve several people. In the version of the data that keeps the case number (46,717 accidents), **93 % of the records belong to an accident with more than one person**, and a random 80/20 split leaves **83 % of the test rows with someone from the same accident in training**. Those people share every accident-level feature and, very often, a similar outcome.

So even the 0.705 is optimistic. A fair split would keep every accident on one side, and ideally put the most recent months in the test set.

## What I would do now

1. **Never join labels back by row order.** Use `map` on the original Series, or merge and then assert that the codes still match: `assert (y_codes.values == target.values).all()`. One line would have caught this.
2. **Split by accident, and then by time.** `GroupShuffleSplit` on the case number first, then a temporal holdout.
3. **Fit the PCA on the training split only.** In the notebook it sees the whole dataset, test rows included. This is minor next to the rest, but it is still a leak.
4. **Report macro F1 and per-class recall, not weighted F1.** For road safety the useful classes are 3 and 4, and the averaged number hides them completely.
5. **Ask a question the data can answer.** Nine-way severity per person, from weather and coarse accident attributes, is very hard. A binary *serious or fatal* model with calibrated probabilities, evaluated by recall at a fixed alert rate, is a more honest target.

LazyPredict is a useful tool for a first look across many models. But it ranks models on whatever `y` you give it, and here it ranked them very confidently on the wrong one.

The code, notebooks and processed data are in the [repository](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid). The source data is the City of Madrid open data portal and AEMET.

{{< /lang-panel >}}

{{< lang-panel es >}}
Los artículos anteriores de esta serie cuestionaban un tipo de cifra muy querido: un mAP alto en un conjunto de validación que en realidad no podía fallar. Este aplica la misma pregunta a uno de mis propios proyectos antiguos, uno tabular, y la respuesta es menos cómoda. La cifra del titular no estaba inflada por un test fácil. Salía de unas etiquetas que habían acabado en las filas equivocadas.

## El proyecto

El repositorio [lazy-classifier-traffic-accidents-madrid](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid) predice **la gravedad de las lesiones** de una persona en un accidente de tráfico en Madrid a partir de los datos abiertos de la ciudad:

- **Accidentes:** el registro de la Policía Municipal desde 2019, con **un registro por persona implicada** (conductores, pasajeros y peatones).
- **Meteorología:** precipitación diaria, temperatura media y estado del cielo de la API de AEMET.
- **Objetivo:** el código `lesividad`, con nueve valores que van de «sin asistencia sanitaria» a «fallecido en 24 horas».

Después de la limpieza y el one-hot encoding, la tabla de modelado tiene **108.238 filas y 89 variables**. El pipeline es corto:

1. `log(x + 1)` sobre todas las variables.
2. PCA, quedándose con los **16 primeros componentes** (alrededor del 87 % de la varianza).
3. Una división estratificada 80/20 entre entrenamiento y test.
4. [LazyPredict](https://github.com/shankarpandala/lazypredict) para entrenar 29 clasificadores de scikit-learn de una sola vez y ordenarlos.

| Modelo | F1 ponderado (notebook) |
|---|---:|
| BaggingClassifier | **0,82** |
| ExtraTreesClassifier | 0,81 |
| RandomForestClassifier | 0,81 |
| XGBClassifier | 0,77 |
| LogisticRegression | 0,65 |
| DummyClassifier | 0,58 |

Parece un resultado limpio: 24 puntos por encima del modelo de referencia, con los ensembles de árboles arriba, como cabe esperar en datos tabulares.

## El reparto de clases

Antes del error, el contexto. Las clases de gravedad están muy desequilibradas:

| Código | Significado | Filas | Proporción |
|---|---|---:|---:|
| 14 | Sin asistencia sanitaria | 80.590 | 74,5 % |
| 7 | Asistencia solo en el lugar | 14.585 | 13,5 % |
| 2 | Ingreso de 24 h o menos | 4.379 | 4,0 % |
| 1 | Urgencias sin ingreso | 3.000 | 2,8 % |
| 6 | Asistencia inmediata en centro de salud | 2.897 | 2,7 % |
| 5 | Asistencia ambulatoria posterior | 1.419 | 1,3 % |
| 3 | Ingreso de más de 24 h (*grave*) | 1.280 | 1,2 % |
| 4 | Fallecido en 24 h (*mortal*) | 83 | 0,08 % |
| 77 | Desconocido | 5 | 0,00 % |

Un modelo que siempre responde «sin asistencia» acierta tres de cada cuatro veces. Por eso el modelo de referencia ya tiene un F1 ponderado cercano a 0,6, y por eso el F1 ponderado es un mal titular aquí: lo domina la clase para la que nadie necesita un modelo.

## El error

Para que las etiquetas fueran legibles, el notebook asigna una palabra a cada código numérico y une esa tabla con `pd.merge`:

```python
df8 = target.reset_index()
df9 = pd.DataFrame(list(zip(codes, words)), columns=("lesividad", "lesividadpalabra"))
df10 = pd.merge(df8, df9, on="lesividad")
y = df10["lesividadpalabra"]
```

La versión de pandas que usaba entonces devolvía el merge interno **agrupado por clave**: primero todas las filas con código 14, después todas las de código 2, y así sucesivamente. El resultado tenía un índice nuevo de 0 a n, así que nada parecía fuera de lugar. Pero la matriz de variables `X` seguía en el orden original del archivo, y `train_test_split` empareja `X` e `y` **por posición**.

La propia salida del notebook lo delata. Los cinco últimos valores de `y` son `cuatro`, la palabra asignada al código 77, que solo tiene cinco filas en todo el dataset. Las cinco últimas filas de la tabla, impresas unas celdas antes, tienen los códigos 14, 6, 14, 14 y 14.

Al recrear esa ordenación sobre el mismo archivo, **solo el 57,8 % de las filas conserva su etiqueta real**. La mayoría son filas que casualmente caen dentro del gran bloque de códigos 14.

Hubo un segundo despiste, más pequeño, en la propia tabla de correspondencias. La lista de palabras se escribió en orden numérico, pero la lista de códigos salía de `unique()`, que sigue el orden de aparición. El código 2 pasó a ser `siete`, el 7 pasó a ser `seis`, etcétera. No cambia las métricas, porque la correspondencia sigue siendo uno a uno, pero cualquier informe por clase escrito con esos nombres es erróneo.

## Por qué unas etiquetas desalineadas sacaban 0,82

Uno esperaría que con las etiquetas revueltas todos los modelos cayeran al nivel del modelo de referencia. No ocurrió, y merece la pena entender por qué.

Las etiquetas desalineadas no son aleatorias. Vienen en bloques largos de filas contiguas. Y las filas vecinas del archivo comparten mucho: las personas implicadas en un mismo accidente están juntas y comparten hora, lugar, tiempo y tipo de accidente, y los accidentes consecutivos comparten la meteorología del día. Un ensemble de árboles puede aprender *en qué bloque está una fila* a partir de esas variables, y el bloque es justo lo que codifica la etiqueta desplazada. El modelo aprendía la estructura del archivo, no la gravedad de las lesiones.

Ejecutar el pipeline de las dos formas con scikit-learn 1.9 pone la diferencia en cifras:

| Etiquetas | Modelo | F1 ponderado | Macro F1 |
|---|---|---:|---:|
| Como en el notebook (desalineadas) | Bagging | **0,824** | 0,441 |
| Correctas | Bagging | **0,705** | 0,177 |
| Cualquiera | Dummy (clase más frecuente) | 0,636 | 0,095 |

El 0,824 reproduce el 0,82 del notebook. Con las etiquetas correctas, el mejor modelo queda unos 7 puntos por encima de predecir siempre «sin asistencia», no 24. (El dummy del notebook marca 0,58 porque las versiones antiguas de scikit-learn usaban por defecto un dummy aleatorio estratificado. Hoy el valor por defecto predice la clase mayoritaria).

## Qué acierta el modelo honesto

El informe por clase con las etiquetas correctas dice más que la media:

| Clase | Precisión | Recall | Filas de test |
|---|---:|---:|---:|
| 14 Sin asistencia | 0,833 | 0,931 | 16.118 |
| 7 Asistencia en el lugar | 0,325 | 0,254 | 2.917 |
| 2 Ingreso ≤ 24 h | 0,176 | 0,116 | 876 |
| 3 Ingreso > 24 h | 0,143 | 0,055 | 256 |
| 4 Fallecido en 24 h | 0,000 | 0,000 | 17 |

El modelo reconoce bien que «nadie resultó herido». Encuentra alrededor del 5 % de los heridos graves y ninguno de los 17 fallecidos del test. Si se reformula como pregunta binaria, *grave o mortal frente a todo lo demás*, el mismo planteamiento llega al 98,7 % de accuracy y detecta **4 de 273** casos graves o mortales. Es un recall del 1,5 %.

## Una segunda fuga, que sigue ahí con las etiquetas bien puestas

El dataset tiene una fila por *persona* y la división se hizo al azar sobre las filas. La mayoría de los accidentes implican a varias personas. En la versión de los datos que conserva el número de expediente (46.717 accidentes), **el 93 % de los registros pertenece a un accidente con más de una persona**, y una división aleatoria 80/20 deja **al 83 % de las filas de test con alguien del mismo accidente en entrenamiento**. Esas personas comparten todas las variables del accidente y, muy a menudo, un desenlace parecido.

Así que incluso el 0,705 es optimista. Una división justa mantendría cada accidente en un solo lado y, a ser posible, dejaría los meses más recientes para el test.

## Qué haría ahora

1. **No volver a unir etiquetas por orden de filas.** Usar `map` sobre la Series original, o hacer el merge y comprobar después que los códigos siguen coincidiendo: `assert (y_codes.values == target.values).all()`. Una línea lo habría detectado.
2. **Dividir por accidente y después por tiempo.** Primero `GroupShuffleSplit` sobre el número de expediente y después una validación temporal.
3. **Ajustar el PCA solo con el conjunto de entrenamiento.** En el notebook ve todo el dataset, filas de test incluidas. Es poco al lado de lo demás, pero sigue siendo una fuga.
4. **Informar del macro F1 y del recall por clase, no del F1 ponderado.** Para la seguridad vial, las clases útiles son la 3 y la 4, y la media las esconde por completo.
5. **Hacer una pregunta que los datos puedan responder.** Predecir nueve niveles de gravedad por persona a partir de la meteorología y de atributos generales del accidente es muy difícil. Un modelo binario de *grave o mortal*, con probabilidades calibradas y evaluado por el recall a una tasa de alertas fija, es un objetivo más honesto.

LazyPredict es una herramienta útil para echar un primer vistazo a muchos modelos. Pero ordena los modelos según la `y` que le des, y aquí los ordenó con mucha seguridad sobre la equivocada.

El código, los notebooks y los datos procesados están en el [repositorio](https://github.com/jparedesDS/lazy-classifier-traffic-accidents-madrid). Los datos de origen son del portal de datos abiertos del Ayuntamiento de Madrid y de AEMET.

{{< /lang-panel >}}
