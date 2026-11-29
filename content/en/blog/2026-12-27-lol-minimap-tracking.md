---
title: "167 classes, one icon per image: what the LoL minimap detector's 0.993 mAP can and cannot tell"
title_es: "167 clases, un icono por imagen: lo que el 0,993 de mAP del detector del minimapa de LoL dice y lo que no"
date: 2026-12-27T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "A YOLO11m model detects League of Legends champions on the minimap with 0.993 mAP@50. Its class list, label statistics and validation images show what that number was measured on, and what tracking a real match would still need."
description_es: "Un modelo YOLO11m detecta campeones de League of Legends en el minimapa con 0,993 de mAP@50. Su lista de clases, las estadísticas de etiquetas y las imágenes de validación muestran sobre qué se midió esa cifra y qué faltaría para seguir una partida real."
summary: "The last model zoo write-up of the year: a 167-class champion detector for the League of Legends minimap. The interesting part is not the score but the class list and what each validation image contains."
summary_es: "El último análisis del zoo de modelos del año: un detector de 167 clases para los campeones del minimapa de League of Legends. Lo interesante no es la cifra, sino la lista de clases y lo que contiene cada imagen de validación."
readTime: 8
tags: [computer-vision, yolo, yolo11, league-of-legends, esports, object-detection, tracking, evaluation, evaluacion]
slug: "lol-minimap-tracking"
---

{{< lang-panel en >}}
This series has gone through the model zoo one checkpoint at a time: [welding defects](/en/blog/2026/11/23/welding-defects-detection/), [penetrant indications](/en/blog/2026/11/25/fluorescent-penetrant-inspection/) and [CS2 weapons](/en/blog/2026/11/29/cs2-weapon-detection/). The last one of the year is the largest label space in the zoo: a detector for **League of Legends champions on the minimap**, with 167 classes.

## What the model is for

The minimap is the most structured signal in a League of Legends broadcast. It shows where every visible champion is, every frame, in a fixed coordinate system. A detector that reads it turns video into positions, and a tracker turns positions into trajectories. That is the input for map-control heatmaps, jungle-path analysis and rotation timing.

| Property | Value |
|---|---|
| Architecture | YOLO11m |
| Checkpoint | `yolo11m_lol-tracking.pt` |
| Parameters | 20.2 M |
| GFLOPs | 68.4 |
| Classes | 167 |
| Validation split | 822 images / 1,058 instances |
| Precision / Recall | 0.978 / 0.991 |
| mAP@50 | **0.993** |
| mAP@50-95 | **0.970** |

The mAP@50-95 of 0.970 stands out. In the CS2 weapon model, box tightness was where the scores finally spread out. Here even the strict metric is close to perfect. Minimap icons are small, square and always drawn at the same size, so a correct box is easy to make tight.

## The class list: 167 is not 167 champions

The full label list is in the [zoo catalog](https://github.com/jparedesDS/object-detection-models/blob/main/docs/model-zoo.md). Reading it carefully finds **seven pairs of classes that are the same champion**:

| Class | Duplicate class |
|---|---|
| `ChoGath` | `Chogath` |
| `Jayce` | `Jaycew` |
| `VelKoz` | `Velkoz` |
| `RekSai` | `Reksai` |
| `Lillia` | `Lilia` |
| `Kayn` | `Kane` |
| `Kindred` | `Mindred` |

The documentation mentions the first four. The last three are typos that became classes. So the model covers at most **160 distinct champions**, and for seven of them the training signal is split across two IDs. The model can only tell `Kayn` from `Kane` by learning whatever differed between the two annotation batches.

The list is also **behind the game**. At least ten champions released between 2022 and 2025 have no class, among them Bel'Veth, K'Sante, Milio, Naafiri, Briar, Hwei, Smolder, Aurora, Ambessa and Mel. On a current match, any of them would be either missed or, worse, detected as the closest-looking champion that does exist.

For a tracker, both problems matter more than a few points of mAP. A duplicate class splits one champion's trajectory into two identities. A missing class produces a confident wrong identity.

## What the labels show

![Label statistics from training: instances per class, box positions and box sizes. A cluster of boxes is almost as large as the whole image](/images/lol-minimap-labels.jpg)

Two things in the label statistics are worth stopping on:

1. **Uneven classes.** Instances per class range from almost none to about 175. A handful of champions have several times more examples than the typical one, and several bars are close to zero.
2. **Boxes the size of the image.** In the width–height plot, most boxes sit in a tight cluster at about 5 % of the image, which is what a minimap icon should be. But a second cluster sits at **90–100 % of the image in both dimensions**. Those are labels that cover the whole minimap. They are almost certainly annotation errors, and they teach the model that "the whole map" is sometimes a champion.

The zoo README says the labels were audited with a checker before training. That checker validates format and coordinates. A box covering the whole image is perfectly valid YOLO syntax, so it passes.

## What the validation images contain

![First validation batch with predictions: sixteen minimap images, each with a single champion detected at confidence 1.0](/images/lol-minimap-pred.jpg)

Every image in this batch has **exactly one champion**, detected at confidence 1.0. The validation split averages 1,058 instances over 822 images, about 1.3 per image, so the rest of the set looks similar.

A real minimap usually shows up to ten champions, often overlapping in fights and around objectives, plus wards, pings and fog-of-war transitions. The README lists those as the hard cases. As far as this batch shows, the validation set contains very few of them.

The file names add one more hint. They follow a `<Champion><n>map<k>` pattern (`Caitlyn13map2`, `Ezreal1map1`) with a Roboflow export suffix. That points to several images per champion built from a small number of base maps, possibly with augmented variants. If variants of the same source image ended up on both sides of the split, part of the 0.993 measures recognition of an image already seen, the same pattern as in the CS2 post. From the published assets I cannot confirm whether that happened, so treat it as a risk to check rather than a finding.

## Running it

The weights are on Hugging Face behind a gate. Accept the conditions on the model card and log in first:

```bash
hf download jparedesDS/lol-map-tracking-object-detection \
  yolo11m_lol-tracking.pt --local-dir weights
```

```python
from ultralytics import YOLO

model = YOLO("weights/yolo11m_lol-tracking.pt")
results = model.track(
    source="minimap.mp4",   # a fixed crop of the minimap
    conf=0.5,
    tracker="bytetrack.yaml",
    persist=True,
)
```

Keep the crop fixed across the whole video. A moving crop changes every coordinate and breaks the tracker's associations.

## What tracking a real match would need

1. **Clean the label space.** Merge the seven duplicate pairs and remap their IDs. Add the missing champions, or add an explicit `unknown_champion` class so that new champions are flagged instead of mislabelled.
2. **Remove the full-image boxes.** Add a size check (any box larger than, say, 20 % of the minimap is suspect) to the label audit, and re-review those images.
3. **Evaluate on full minimaps.** Build a test set of real minimap crops from recent matches, with all visible champions labelled, split by match rather than by image.
4. **Report crowded scenes separately.** Score frames with overlapping icons, team fights and objective fights apart from the easy ones. That is where a tracker loses identities.
5. **Measure tracking, not only detection.** Use identity switches and IDF1 on labelled sequences. A detector with 0.99 mAP can still swap two champions every time their icons cross.
6. **Use the game's constraints.** Each team has five known champions, fixed at draft. Restricting predictions to the ten champions in the match removes most identity errors at no cost.

The last point is the most useful one. The hardest part of the problem, telling 160 champions apart, mostly disappears once you know which ten are in the game.

## Closing the series

Four models, four versions of the same lesson. Welding and penetrant inspection had modest scores and clear failure modes. CS2 weapons and the LoL minimap have near-perfect scores, and what limits them is what the validation set contains, not the architecture. In every case the useful work started after the headline metric: reading the class list, opening the validation images and asking what the evaluation could and could not show.

The weights are on [Hugging Face](https://huggingface.co/jparedesDS/lol-map-tracking-object-detection) and the documentation is in the [object-detection-models zoo](https://github.com/jparedesDS/object-detection-models/tree/main/projects/league-of-legends-tracking). The dataset is not distributed. MIT licensed. League of Legends is a trademark of Riot Games, and this project is not affiliated with or endorsed by Riot.

{{< /lang-panel >}}

{{< lang-panel es >}}
Esta serie ha recorrido el zoo de modelos checkpoint a checkpoint: [defectos de soldadura](/en/blog/2026/11/23/welding-defects-detection/), [indicaciones de penetrantes](/en/blog/2026/11/25/fluorescent-penetrant-inspection/) y [armas de CS2](/en/blog/2026/11/29/cs2-weapon-detection/). El último del año es el que tiene más clases del zoo: un detector de **campeones de League of Legends en el minimapa**, con 167 clases.

## Para qué sirve el modelo

El minimapa es la señal más estructurada de una retransmisión de League of Legends. Muestra dónde está cada campeón visible, en cada fotograma, en un sistema de coordenadas fijo. Un detector que lo lee convierte el vídeo en posiciones, y un tracker convierte las posiciones en trayectorias. Esa es la base para mapas de calor de control del mapa, análisis de rutas del jungla y tiempos de rotación.

| Propiedad | Valor |
|---|---|
| Arquitectura | YOLO11m |
| Checkpoint | `yolo11m_lol-tracking.pt` |
| Parámetros | 20,2 M |
| GFLOPs | 68,4 |
| Clases | 167 |
| Validación | 822 imágenes / 1.058 instancias |
| Precisión / Recall | 0,978 / 0,991 |
| mAP@50 | **0,993** |
| mAP@50-95 | **0,970** |

Destaca el 0,970 de mAP@50-95. En el modelo de armas de CS2, lo ajustado de las cajas era donde por fin se separaban las cifras. Aquí incluso la métrica estricta está cerca de la perfección. Los iconos del minimapa son pequeños, cuadrados y siempre se dibujan al mismo tamaño, así que es fácil que una caja correcta quede ajustada.

## La lista de clases: 167 no son 167 campeones

La lista completa de etiquetas está en el [catálogo del zoo](https://github.com/jparedesDS/object-detection-models/blob/main/docs/model-zoo.md). Al leerla con atención aparecen **siete parejas de clases que son el mismo campeón**:

| Clase | Clase duplicada |
|---|---|
| `ChoGath` | `Chogath` |
| `Jayce` | `Jaycew` |
| `VelKoz` | `Velkoz` |
| `RekSai` | `Reksai` |
| `Lillia` | `Lilia` |
| `Kayn` | `Kane` |
| `Kindred` | `Mindred` |

La documentación menciona las cuatro primeras. Las tres últimas son erratas que acabaron convertidas en clases. Así que el modelo cubre como mucho **160 campeones distintos**, y en siete de ellos la señal de entrenamiento está repartida entre dos identificadores. El modelo solo puede distinguir `Kayn` de `Kane` aprendiendo lo que fuera distinto entre los dos lotes de anotación.

La lista también **va por detrás del juego**. Al menos diez campeones publicados entre 2022 y 2025 no tienen clase, entre ellos Bel'Veth, K'Sante, Milio, Naafiri, Briar, Hwei, Smolder, Aurora, Ambessa y Mel. En una partida actual, cualquiera de ellos se perdería o, peor, se detectaría como el campeón existente que más se le parezca.

Para un tracker, los dos problemas importan más que unos puntos de mAP. Una clase duplicada parte la trayectoria de un campeón en dos identidades. Una clase que falta produce una identidad equivocada con mucha confianza.

## Qué muestran las etiquetas

![Estadísticas de etiquetas del entrenamiento: instancias por clase, posición y tamaño de las cajas. Un grupo de cajas es casi tan grande como la imagen entera](/images/lol-minimap-labels.jpg)

Hay dos cosas en las estadísticas de etiquetas en las que merece la pena detenerse:

1. **Clases desiguales.** Las instancias por clase van de casi ninguna a unas 175. Un puñado de campeones tiene varias veces más ejemplos que el típico, y varias barras están cerca de cero.
2. **Cajas del tamaño de la imagen.** En el gráfico de anchura y altura, la mayoría de las cajas está en un grupo compacto en torno al 5 % de la imagen, que es lo que debe medir un icono del minimapa. Pero hay un segundo grupo en el **90–100 % de la imagen en las dos dimensiones**. Son etiquetas que cubren todo el minimapa. Casi seguro son errores de anotación, y enseñan al modelo que «el mapa entero» a veces es un campeón.

El README del zoo dice que las etiquetas se revisaron con un verificador antes de entrenar. Ese verificador comprueba el formato y las coordenadas. Una caja que cubre toda la imagen es sintaxis YOLO perfectamente válida, así que lo supera.

## Qué contienen las imágenes de validación

![Primer lote de validación con predicciones: dieciséis imágenes del minimapa, cada una con un solo campeón detectado con confianza 1,0](/images/lol-minimap-pred.jpg)

Todas las imágenes de este lote tienen **exactamente un campeón**, detectado con confianza 1,0. La validación tiene de media 1.058 instancias en 822 imágenes, alrededor de 1,3 por imagen, así que el resto del conjunto es parecido.

Un minimapa real suele mostrar hasta diez campeones, a menudo solapados en las peleas y alrededor de los objetivos, además de guardianes, avisos y transiciones de niebla de guerra. El README los menciona como los casos difíciles. Por lo que muestra este lote, en la validación hay muy pocos.

Los nombres de archivo dan una pista más. Siguen el patrón `<Campeón><n>map<k>` (`Caitlyn13map2`, `Ezreal1map1`) con el sufijo de exportación de Roboflow. Eso apunta a varias imágenes por campeón construidas a partir de pocos mapas base, quizá con variantes aumentadas. Si variantes de la misma imagen de origen acabaron a los dos lados de la división, parte del 0,993 mide el reconocimiento de una imagen ya vista, el mismo patrón que en el artículo de CS2. Con los recursos publicados no puedo confirmar si ocurrió, así que hay que tratarlo como un riesgo que comprobar, no como un hallazgo.

## Cómo ejecutarlo

Los pesos están en Hugging Face con acceso restringido. Primero hay que aceptar las condiciones en la ficha del modelo e iniciar sesión:

```bash
hf download jparedesDS/lol-map-tracking-object-detection \
  yolo11m_lol-tracking.pt --local-dir weights
```

```python
from ultralytics import YOLO

model = YOLO("weights/yolo11m_lol-tracking.pt")
results = model.track(
    source="minimap.mp4",   # un recorte fijo del minimapa
    conf=0.5,
    tracker="bytetrack.yaml",
    persist=True,
)
```

El recorte tiene que ser fijo durante todo el vídeo. Si se mueve, cambian todas las coordenadas y se rompen las asociaciones del tracker.

## Qué haría falta para seguir una partida real

1. **Limpiar las clases.** Fusionar las siete parejas duplicadas y reasignar sus identificadores. Añadir los campeones que faltan, o una clase explícita `unknown_champion` para que los campeones nuevos se marquen en lugar de etiquetarse mal.
2. **Eliminar las cajas del tamaño de la imagen.** Añadir a la revisión de etiquetas una comprobación de tamaño (cualquier caja mayor que, por ejemplo, el 20 % del minimapa es sospechosa) y revisar esas imágenes.
3. **Evaluar sobre minimapas completos.** Crear un conjunto de test con recortes reales del minimapa de partidas recientes, con todos los campeones visibles etiquetados y dividido por partida, no por imagen.
4. **Informar aparte de las escenas con muchos campeones.** Puntuar por separado los fotogramas con iconos solapados, peleas de equipo y peleas por objetivos. Es ahí donde un tracker pierde identidades.
5. **Medir el seguimiento, no solo la detección.** Usar los cambios de identidad y el IDF1 sobre secuencias etiquetadas. Un detector con 0,99 de mAP puede intercambiar dos campeones cada vez que sus iconos se cruzan.
6. **Aprovechar las restricciones del juego.** Cada equipo tiene cinco campeones conocidos, fijados en la selección. Limitar las predicciones a los diez campeones de la partida elimina la mayoría de los errores de identidad sin coste.

El último punto es el más útil. La parte más difícil del problema, distinguir 160 campeones, desaparece casi por completo cuando se sabe cuáles son los diez que están en la partida.

## Cierre de la serie

Cuatro modelos, cuatro versiones de la misma lección. La inspección de soldaduras y la de penetrantes tenían cifras modestas y modos de fallo claros. Las armas de CS2 y el minimapa de LoL tienen cifras casi perfectas, y lo que los limita es lo que contiene la validación, no la arquitectura. En todos los casos, el trabajo útil empezó después de la métrica del titular: leer la lista de clases, abrir las imágenes de validación y preguntarse qué podía demostrar la evaluación y qué no.

Los pesos están en [Hugging Face](https://huggingface.co/jparedesDS/lol-map-tracking-object-detection) y la documentación en el [zoo object-detection-models](https://github.com/jparedesDS/object-detection-models/tree/main/projects/league-of-legends-tracking). El dataset no se distribuye. Licencia MIT. League of Legends es una marca de Riot Games, y este proyecto no está afiliado a Riot ni cuenta con su respaldo.

{{< /lang-panel >}}
