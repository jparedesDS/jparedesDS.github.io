---
title: "A 0.993 mAP that proves less than it seems: CS2 weapon detection with YOLO12m"
title_es: "Un mAP de 0,993 que demuestra menos de lo que parece: detección de armas de CS2 con YOLO12m"
date: 2026-11-29T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "The CS2 weapon detector reports 0.993 mAP@50 and perfect recall. Reading its own validation images explains why, and what a fair evaluation would need."
description_es: "El detector de armas de CS2 marca 0,993 de mAP@50 y un recall perfecto. Mirar sus propias imágenes de validación explica por qué y qué haría falta para evaluarlo bien."
summary: "Nineteen Counter-Strike 2 weapons, a YOLO12m detector and near-perfect scores. The interesting part is not the number but why the validation set cannot really challenge it."
summary_es: "Diecinueve armas de Counter-Strike 2, un detector YOLO12m y unas cifras casi perfectas. Lo interesante no es el número, sino por qué el conjunto de validación no puede ponerlo a prueba."
readTime: 8
tags: [computer-vision, yolo, yolo12, cs2, esports, object-detection, evaluation, evaluacion]
slug: "cs2-weapon-detection"
images: ["/images/cs2-weapons-pred.jpg"]
---

{{< lang-panel en >}}
The first two write-ups in this series were industrial: [welding defects](/en/blog/2026/11/23/welding-defects-detection/) and [penetrant indications](/en/blog/2026/11/25/fluorescent-penetrant-inspection/). Both had modest scores and one clear weak spot. This one goes the other way. The Counter-Strike 2 weapon detector reports **0.993 mAP@50 and a recall of 1.000 on every class**, and the useful exercise is working out why that number is not the good news it looks like.

## What the model is for

The detector recognises **19 CS2 weapons** and draws a box around each one. The point is match analytics and dataset indexing: once an image is tagged by weapon, you can filter clips, study buy decisions or build a weapon-specific model on top. It does not identify players or teams.

| Property | Value |
|---|---|
| Architecture | YOLO12m |
| Checkpoint | `cs2-yolo12m-weapon-detection.pt` |
| Parameters | 20.1 M |
| GFLOPs | 67.2 |
| Classes | 19 |
| Validation split | 87 images / 158 instances |
| mAP@50 | **0.993** |
| mAP@50-95 | **0.871** |

The classes cover rifles, SMGs, pistols and the two snipers:

```text
AK47, M4A1-S, M4A1, GALIL, FAMAS, TEC-9, FIVE-SEVEN, GLOCK-18, USP-S,
EAGLE, BERETTAS, P2000, MAC10, MP5, MP9, P90, P250, SSG08, AWP
```

It is also the only YOLO12 checkpoint in the [model zoo](https://github.com/jparedesDS/object-detection-models), so it doubles as the reference example for that architecture.

## The numbers

| Class | Precision | Recall | mAP@50 | mAP@50-95 |
|---|---:|---:|---:|---:|
| **all** | **0.963** | **1.000** | **0.993** | **0.871** |
| Best mAP@50-95: BERETTAS | 0.929 | 1.000 | 0.995 | 0.948 |
| Worst mAP@50-95: SSG08 | 0.900 | 1.000 | 0.950 | 0.785 |
| Second worst: AWP | 0.990 | 1.000 | 0.995 | 0.805 |

Seventeen of the eighteen evaluated classes sit at exactly **0.995 mAP@50**. Only the SSG08 drops, to 0.950. The spread only appears at mAP@50-95, where box tightness matters: from 0.785 for the SSG08 to 0.948 for the dual Berettas.

Two details are worth stopping on before reading anything into those figures.

**Only 18 classes were evaluated.** The per-class report has no P2000 row, and in the confusion matrix its row and column are empty. The validation split contains no P2000 at all, so the "19 classes" in the headline were tested as 18.

**Recall is 1.000 everywhere.** With 158 instances, that means the model found every single weapon in the validation set. A detector that never misses on its own validation data is usually telling you something about the data rather than the detector.

## Looking at the validation images

The training run saves its first validation batch with predictions drawn on top. That batch is the quickest way to see what the 0.993 was measured on:

![First validation batch with the model's predictions: weapon icons and silhouettes, several of them repeated with noise, blur, zoom, rotation or colour changes](/images/cs2-weapons-pred.jpg)

Three things stand out:

1. **These are not gameplay frames.** The images are weapon icons and flat silhouettes on plain backgrounds, plus a sheet comparing the new CS2 weapon renders with the original icons carried over from CS:GO. The project notes describe the dataset as first-person and spectator gameplay, but this batch, at least, is a different kind of image.
2. **The same source appears many times.** The file names spell it out: `ak47.jpg`, `ak47_zoom.jpg`, `ak47_rotada.jpg`, `ak47_rotada_blur.jpg`, `ak47_pixelesMuertos_blur.jpg`; `all2_ruido_blur.jpg`, `all2_zoom.jpg`, `all2_hsv_blur.jpg`, `all2_blancoNegro.jpg`. They are augmented copies of a handful of originals: noise (*ruido*), blur, zoom, rotation (*rotada*), dead pixels (*pixeles muertos*), HSV shifts, black and white (*blanco y negro*).
3. **Confidence follows the image, not the weapon.** A single large AK-47 scores 1.0 in every variant. The same weapons on the busy comparison sheet drop to 0.7–0.9, and the labels overlap.

If augmented copies of an image are in validation, it is very likely that other copies of the same image, or the original, were in training. In that case validation is not measuring generalisation. It is measuring whether the model recognises pictures it has, in effect, already seen. That is the most likely explanation for a recall of 1.000.

## What the confusion matrix adds

![Normalised confusion matrix: a clean diagonal, an empty P2000 row and column, and background false positives landing on SSG08](/images/cs2-weapons-confusion.png)

The diagonal is perfect: no weapon is ever mistaken for another, not even the AK-47 and the Galil, or the M4A1 and the M4A1-S, which share a silhouette in game. The only error type is in the **background** column: every false positive on empty background was labelled **SSG08**. That fits the per-class table, where the SSG08 has the lowest precision (0.900) and the only mAP@50 below 0.995. A long, thin rifle outline seems to be the shape the model falls back on when it sees an edge it does not understand.

That is the one real behavioural finding in this evaluation, and it is small.

## Running it

The weights are public on Hugging Face, with no gating:

```bash
hf download jparedesDS/cs2-yolo12m-weapon-detection \
  cs2-yolo12m-weapon-detection.pt --local-dir weights
```

```python
from ultralytics import YOLO

model = YOLO("weights/cs2-yolo12m-weapon-detection.pt")
results = model.predict("frame.jpg", conf=0.4, save=True, device=0)

for box in results[0].boxes:
    print(model.names[int(box.cls)], float(box.conf))
```

Given what the validation set contains, expect it to do best on clean icon-like images, such as HUD, buy-menu or kill-feed crops, and treat performance on full gameplay frames as unmeasured.

[Open the model on Hugging Face](https://huggingface.co/jparedesDS/cs2-yolo12m-weapon-detection) · [Read the full project in the model zoo](https://github.com/jparedesDS/object-detection-models/tree/main/projects/cs2-weapon-detection)

## What a fair evaluation needs

None of this means the model is useless. It means the number cannot be quoted as accuracy. To get a number that can:

1. **Split by source image, not by file.** Every augmented variant of an original must land on the same side of the split. Otherwise the leak comes back.
2. **Build an independent test set from the target domain.** For analytics that means real HUD and kill-feed crops from demos or broadcasts, captured after training and never augmented.
3. **Cover every class.** At least a few dozen P2000 instances, and more SSG08 and AWP examples, the two classes with the loosest boxes.
4. **Report background false positives separately.** The SSG08 fallback is exactly the kind of error that matters in production and disappears inside an averaged mAP.
5. **Compare against a cheap baseline.** HUD icons are fixed sprites. If template matching gets close on clean crops, the detector has to justify itself on harder images.

The industrial posts ended with the gap between perception and a decision. This one ends one step earlier: before asking what a detection means, the evaluation has to be able to fail.

The dataset is not distributed. The original repository is archived; code and documentation live in the [object-detection-models](https://github.com/jparedesDS/object-detection-models/tree/main/projects/cs2-weapon-detection) zoo and the weights on [Hugging Face](https://huggingface.co/jparedesDS/cs2-yolo12m-weapon-detection). MIT licensed.

{{< /lang-panel >}}

{{< lang-panel es >}}
Los dos primeros artículos de esta serie eran industriales: [defectos de soldadura](/en/blog/2026/11/23/welding-defects-detection/) e [indicaciones de penetrantes](/en/blog/2026/11/25/fluorescent-penetrant-inspection/). Los dos tenían cifras modestas y un punto débil claro. Este va en sentido contrario. El detector de armas de Counter-Strike 2 marca **0,993 de mAP@50 y un recall de 1,000 en todas las clases**, y lo útil es entender por qué esa cifra no es la buena noticia que parece.

## Para qué sirve el modelo

El detector reconoce **19 armas de CS2** y dibuja una caja alrededor de cada una. La idea es el análisis de partidas y la indexación de datos: con cada imagen etiquetada por arma se pueden filtrar clips, estudiar decisiones de compra o entrenar encima un modelo específico de un arma. No identifica jugadores ni equipos.

| Propiedad | Valor |
|---|---|
| Arquitectura | YOLO12m |
| Checkpoint | `cs2-yolo12m-weapon-detection.pt` |
| Parámetros | 20,1 M |
| GFLOPs | 67,2 |
| Clases | 19 |
| Validación | 87 imágenes / 158 instancias |
| mAP@50 | **0,993** |
| mAP@50-95 | **0,871** |

Las clases cubren rifles, subfusiles, pistolas y los dos francotiradores:

```text
AK47, M4A1-S, M4A1, GALIL, FAMAS, TEC-9, FIVE-SEVEN, GLOCK-18, USP-S,
EAGLE, BERETTAS, P2000, MAC10, MP5, MP9, P90, P250, SSG08, AWP
```

Además es el único checkpoint YOLO12 del [zoo de modelos](https://github.com/jparedesDS/object-detection-models), así que sirve también de ejemplo de referencia de esa arquitectura.

## Las cifras

| Clase | Precisión | Recall | mAP@50 | mAP@50-95 |
|---|---:|---:|---:|---:|
| **all** | **0,963** | **1,000** | **0,993** | **0,871** |
| Mejor mAP@50-95: BERETTAS | 0,929 | 1,000 | 0,995 | 0,948 |
| Peor mAP@50-95: SSG08 | 0,900 | 1,000 | 0,950 | 0,785 |
| Segunda peor: AWP | 0,990 | 1,000 | 0,995 | 0,805 |

Diecisiete de las dieciocho clases evaluadas están exactamente en **0,995 de mAP@50**. Solo baja la SSG08, a 0,950. Las diferencias solo aparecen en mAP@50-95, donde cuenta lo ajustada que está la caja: de 0,785 en la SSG08 a 0,948 en las Berettas dobles.

Antes de sacar conclusiones de esas cifras conviene fijarse en dos detalles.

**Solo se evaluaron 18 clases.** El informe por clase no tiene fila para la P2000 y en la matriz de confusión su fila y su columna están vacías. La validación no contiene ninguna P2000, así que las «19 clases» del titular se probaron como 18.

**El recall es 1,000 en todas.** Con 158 instancias, eso significa que el modelo encontró todas y cada una de las armas de la validación. Un detector que nunca falla en su propia validación suele estar diciendo algo de los datos, no del detector.

## Mirando las imágenes de validación

El entrenamiento guarda su primer lote de validación con las predicciones dibujadas encima. Es la forma más rápida de ver sobre qué se midió el 0,993:

![Primer lote de validación con las predicciones del modelo: iconos y siluetas de armas, varios repetidos con ruido, desenfoque, zoom, rotación o cambios de color](/images/cs2-weapons-pred.jpg)

Hay tres cosas que saltan a la vista:

1. **No son fotogramas de partida.** Son iconos de armas y siluetas planas sobre fondos lisos, más una lámina que compara los nuevos renders de armas de CS2 con los iconos originales heredados de CS:GO. Las notas del proyecto describen el dataset como partidas en primera persona y en modo espectador, pero al menos este lote es otro tipo de imagen.
2. **La misma fuente aparece muchas veces.** Los nombres de archivo lo dicen todo: `ak47.jpg`, `ak47_zoom.jpg`, `ak47_rotada.jpg`, `ak47_rotada_blur.jpg`, `ak47_pixelesMuertos_blur.jpg`; `all2_ruido_blur.jpg`, `all2_zoom.jpg`, `all2_hsv_blur.jpg`, `all2_blancoNegro.jpg`. Son copias aumentadas de un puñado de originales: ruido, desenfoque, zoom, rotación, píxeles muertos, cambios HSV y blanco y negro.
3. **La confianza depende de la imagen, no del arma.** Un AK-47 grande y solo puntúa 1,0 en todas sus variantes. Las mismas armas en la lámina comparativa, más cargada, bajan a 0,7–0,9 y las etiquetas se solapan.

Si en validación hay copias aumentadas de una imagen, lo más probable es que otras copias de esa misma imagen, o el original, estuvieran en entrenamiento. En ese caso la validación no mide la generalización. Mide si el modelo reconoce imágenes que, en la práctica, ya ha visto. Es la explicación más probable de un recall de 1,000.

## Qué añade la matriz de confusión

![Matriz de confusión normalizada: una diagonal limpia, la fila y la columna de la P2000 vacías y los falsos positivos sobre fondo asignados a la SSG08](/images/cs2-weapons-confusion.png)

La diagonal es perfecta: ningún arma se confunde con otra, ni siquiera el AK-47 con la Galil o la M4A1 con la M4A1-S, que en el juego comparten silueta. El único tipo de error está en la columna **background**: todos los falsos positivos sobre fondo vacío se etiquetaron como **SSG08**. Encaja con la tabla por clase, donde la SSG08 tiene la precisión más baja (0,900) y el único mAP@50 por debajo de 0,995. Un perfil de rifle largo y fino parece ser la forma a la que recurre el modelo cuando ve un borde que no entiende.

Es el único hallazgo real de comportamiento en esta evaluación, y es pequeño.

## Cómo ejecutarlo

Los pesos son públicos en Hugging Face, sin restricciones de acceso:

```bash
hf download jparedesDS/cs2-yolo12m-weapon-detection \
  cs2-yolo12m-weapon-detection.pt --local-dir weights
```

```python
from ultralytics import YOLO

model = YOLO("weights/cs2-yolo12m-weapon-detection.pt")
results = model.predict("frame.jpg", conf=0.4, save=True, device=0)

for box in results[0].boxes:
    print(model.names[int(box.cls)], float(box.conf))
```

Viendo lo que contiene la validación, lo esperable es que funcione mejor con imágenes limpias tipo icono, como recortes del HUD, del menú de compra o del kill feed, y que su rendimiento sobre fotogramas completos de partida esté sin medir.

[Abrir el modelo en Hugging Face](https://huggingface.co/jparedesDS/cs2-yolo12m-weapon-detection) · [Ver el proyecto completo en el zoo de modelos](https://github.com/jparedesDS/object-detection-models/tree/main/projects/cs2-weapon-detection)

## Qué haría falta para evaluarlo bien

Nada de esto significa que el modelo no sirva. Significa que la cifra no se puede citar como precisión. Para tener una que sí:

1. **Dividir por imagen de origen, no por archivo.** Todas las variantes aumentadas de un original tienen que caer en el mismo lado de la división. Si no, la fuga vuelve.
2. **Montar un conjunto de test independiente del dominio real.** Para análisis de partidas, recortes reales del HUD y del kill feed sacados de demos o retransmisiones, capturados después del entrenamiento y sin aumentar.
3. **Cubrir todas las clases.** Al menos unas decenas de instancias de P2000, y más ejemplos de SSG08 y AWP, las dos clases con las cajas menos ajustadas.
4. **Informar aparte de los falsos positivos sobre fondo.** El recurso a la SSG08 es justo el tipo de error que importa en producción y que desaparece dentro de un mAP promediado.
5. **Comparar con una referencia barata.** Los iconos del HUD son sprites fijos. Si el template matching se acerca en recortes limpios, el detector tiene que justificarse en imágenes más difíciles.

Los artículos industriales terminaban con la distancia entre percepción y decisión. Este termina un paso antes: antes de preguntar qué significa una detección, la evaluación tiene que poder fallar.

El dataset no se distribuye. El repositorio original está archivado; el código y la documentación están en el [zoo object-detection-models](https://github.com/jparedesDS/object-detection-models/tree/main/projects/cs2-weapon-detection) y los pesos, en [Hugging Face](https://huggingface.co/jparedesDS/cs2-yolo12m-weapon-detection). Licencia MIT.

{{< /lang-panel >}}
