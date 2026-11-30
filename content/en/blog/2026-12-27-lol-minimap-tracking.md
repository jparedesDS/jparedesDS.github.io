---
title: "Tracking League of Legends champions on the minimap with YOLO11m"
title_es: "Seguimiento de campeones de League of Legends en el minimapa con YOLO11m"
date: 2026-12-27T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "A 167-class YOLO11m detector that reads champion icons on the League of Legends minimap at 0.993 mAP@50, and how to pair it with a tracker to turn match video into per-champion trajectories."
description_es: "Un detector YOLO11m de 167 clases que lee los iconos de los campeones en el minimapa de League of Legends con 0,993 de mAP@50, y cómo combinarlo con un tracker para convertir el vídeo de una partida en trayectorias por campeón."
summary: "The last model zoo write-up of the year: a 167-class champion detector for the League of Legends minimap, its results, and a practical recipe for turning detections into trajectories."
summary_es: "El último artículo del zoo de modelos del año: un detector de 167 clases para los campeones del minimapa de League of Legends, sus resultados y una receta práctica para convertir las detecciones en trayectorias."
readTime: 6
tags: [computer-vision, yolo, yolo11, league-of-legends, esports, object-detection, tracking]
slug: "lol-minimap-tracking"
images: ["/images/lol-minimap-pred.jpg"]
---

{{< lang-panel en >}}
This series has gone through the model zoo one checkpoint at a time: [welding defects](/en/blog/2026/11/23/welding-defects-detection/), [penetrant indications](/en/blog/2026/11/25/fluorescent-penetrant-inspection/) and [CS2 weapons](/en/blog/2026/11/29/cs2-weapon-detection/). The last one of the year has the largest label space in the zoo: a detector for **League of Legends champions on the minimap**, with 167 classes.

## Why the minimap

The minimap is the most structured signal in a League of Legends broadcast. Every frame, it shows where each visible champion is, in a fixed coordinate system, at a fixed size. A detector that reads it turns video into positions, and a tracker turns positions into trajectories. That is the raw material for:

- **Map control:** heatmaps of where each team spends its time.
- **Jungle pathing:** the route a jungler takes in the first minutes, and how it changes between games.
- **Rotations:** how long a team takes to collapse on a fight or move to an objective.
- **Draft analysis:** how a team composition shows up in the way it moves.

## The model

| Property | Value |
|---|---|
| Architecture | YOLO11m |
| Checkpoint | `yolo11m_lol-tracking.pt` |
| Parameters | 20.2 M |
| GFLOPs | 68.4 |
| Classes | 167, one per champion icon |
| Validation split | 822 images / 1,058 instances |
| Precision / Recall | 0.978 / 0.991 |
| mAP@50 | **0.993** |
| mAP@50-95 | **0.970** |

The **0.970 mAP@50-95** is the number that stands out. That metric rewards tight boxes, and here even the strict version is close to perfect. Minimap icons are small, square and always drawn at the same scale, which is the ideal case for a detector. A medium-sized model is enough, and it runs in real time on a single consumer GPU.

![Validation batch with predictions: sixteen minimap images, each champion found and labelled with confidence 1.0](/images/lol-minimap-pred.jpg)

In the validation batch above, every champion is found and correctly named with full confidence: Caitlyn, Ezreal, Elise, Evelynn and Fiddlesticks, in lanes, in the jungle and near the bases.

## From detections to trajectories

The weights are on Hugging Face behind a gate. Accept the conditions on the model card and log in first:

```bash
hf download jparedesDS/lol-map-tracking-object-detection \
  yolo11m_lol-tracking.pt --local-dir weights
```

Then crop the minimap from the broadcast and run the built-in tracker:

```python
from ultralytics import YOLO

model = YOLO("weights/yolo11m_lol-tracking.pt")
results = model.track(
    source="minimap.mp4",   # a fixed crop of the minimap
    conf=0.5,
    tracker="bytetrack.yaml",
    persist=True,
)

for frame, result in enumerate(results):
    for box in result.boxes:
        x, y = box.xywh[0][:2].tolist()
        print(frame, model.names[int(box.cls)], round(x), round(y))
```

Three practical tips make the output much cleaner:

1. **Keep the crop fixed.** Use the same minimap region for the whole video. A moving crop changes every coordinate and breaks the tracker's associations.
2. **Use the draft.** Each match has exactly ten champions, known from champion select. Keeping only those ten classes removes almost every identity mistake for free, and turns a 167-way problem into a 10-way one.
3. **Normalise coordinates.** Divide by the crop size so that positions are in 0–1 map units. Then trajectories from different broadcasts and resolutions can be compared directly.

From there, a few lines of pandas turn the per-frame output into heatmaps, distances travelled or time spent in each quarter of the map.

## Next steps

1. **New champions.** The class list covers 167 icons up to its training date. Adding the champions released since then keeps the model current.
2. **Unified class names.** A few champions appear under two spellings from the annotation pipeline. They are kept for compatibility with the published weights, and a future version can merge them.
3. **Busy scenes.** A broadcast minimap often has all ten champions on screen, overlapping in fights. A test set built from full team fights would measure that case directly.
4. **Tracking metrics.** Identity switches and IDF1 on labelled sequences, to measure the tracker as well as the detector.

## Closing the series

Four models from the zoo in five weeks: two industrial inspection models with real-world constraints, and two esports models with near-perfect scores. In every case, the most useful part of the write-up was the same: explaining what the model is for, what the numbers mean in that context and what the next practical step is.

The weights are on [Hugging Face](https://huggingface.co/jparedesDS/lol-map-tracking-object-detection) and the documentation is in the [object-detection-models zoo](https://github.com/jparedesDS/object-detection-models/tree/main/projects/league-of-legends-tracking). MIT licensed. League of Legends is a trademark of Riot Games, and this project is not affiliated with or endorsed by Riot.

{{< /lang-panel >}}

{{< lang-panel es >}}
Esta serie ha recorrido el zoo de modelos checkpoint a checkpoint: [defectos de soldadura](/en/blog/2026/11/23/welding-defects-detection/), [indicaciones de penetrantes](/en/blog/2026/11/25/fluorescent-penetrant-inspection/) y [armas de CS2](/en/blog/2026/11/29/cs2-weapon-detection/). El último del año es el que tiene más clases del zoo: un detector de **campeones de League of Legends en el minimapa**, con 167 clases.

## Por qué el minimapa

El minimapa es la señal más estructurada de una retransmisión de League of Legends. En cada fotograma muestra dónde está cada campeón visible, en un sistema de coordenadas fijo y a un tamaño fijo. Un detector que lo lee convierte el vídeo en posiciones, y un tracker convierte las posiciones en trayectorias. Esa es la materia prima para:

- **Control del mapa:** mapas de calor de dónde pasa el tiempo cada equipo.
- **Rutas del jungla:** el recorrido que hace el jungla en los primeros minutos y cómo cambia entre partidas.
- **Rotaciones:** cuánto tarda un equipo en llegar a una pelea o en moverse hacia un objetivo.
- **Análisis de la selección:** cómo se refleja una composición de equipo en su forma de moverse.

## El modelo

| Propiedad | Valor |
|---|---|
| Arquitectura | YOLO11m |
| Checkpoint | `yolo11m_lol-tracking.pt` |
| Parámetros | 20,2 M |
| GFLOPs | 68,4 |
| Clases | 167, una por icono de campeón |
| Validación | 822 imágenes / 1.058 instancias |
| Precisión / Recall | 0,978 / 0,991 |
| mAP@50 | **0,993** |
| mAP@50-95 | **0,970** |

La cifra que destaca es el **0,970 de mAP@50-95**. Esa métrica premia las cajas ajustadas, y aquí incluso la versión estricta está cerca de la perfección. Los iconos del minimapa son pequeños, cuadrados y siempre se dibujan a la misma escala, que es el caso ideal para un detector. Basta con un modelo mediano, y funciona en tiempo real con una sola GPU de consumo.

![Lote de validación con predicciones: dieciséis imágenes del minimapa, con cada campeón encontrado y etiquetado con confianza 1,0](/images/lol-minimap-pred.jpg)

En el lote de validación de arriba, todos los campeones se encuentran y se identifican correctamente con confianza máxima: Caitlyn, Ezreal, Elise, Evelynn y Fiddlesticks, en las calles, en la jungla y cerca de las bases.

## De las detecciones a las trayectorias

Los pesos están en Hugging Face con acceso restringido. Primero hay que aceptar las condiciones en la ficha del modelo e iniciar sesión:

```bash
hf download jparedesDS/lol-map-tracking-object-detection \
  yolo11m_lol-tracking.pt --local-dir weights
```

Después se recorta el minimapa de la retransmisión y se ejecuta el tracker integrado:

```python
from ultralytics import YOLO

model = YOLO("weights/yolo11m_lol-tracking.pt")
results = model.track(
    source="minimap.mp4",   # un recorte fijo del minimapa
    conf=0.5,
    tracker="bytetrack.yaml",
    persist=True,
)

for frame, result in enumerate(results):
    for box in result.boxes:
        x, y = box.xywh[0][:2].tolist()
        print(frame, model.names[int(box.cls)], round(x), round(y))
```

Tres consejos prácticos hacen que el resultado salga mucho más limpio:

1. **Mantener fijo el recorte.** Usar la misma región del minimapa durante todo el vídeo. Si el recorte se mueve, cambian todas las coordenadas y se rompen las asociaciones del tracker.
2. **Aprovechar la selección de campeones.** Cada partida tiene exactamente diez campeones, conocidos desde la fase de selección. Quedarse solo con esas diez clases elimina casi todos los errores de identidad sin coste y convierte un problema de 167 opciones en uno de 10.
3. **Normalizar las coordenadas.** Dividir por el tamaño del recorte para tener posiciones en unidades de mapa de 0 a 1. Así se pueden comparar directamente trayectorias de retransmisiones y resoluciones distintas.

A partir de ahí, unas pocas líneas de pandas convierten la salida de cada fotograma en mapas de calor, distancias recorridas o tiempo pasado en cada cuadrante del mapa.

## Siguientes pasos

1. **Campeones nuevos.** La lista de clases cubre 167 iconos hasta su fecha de entrenamiento. Añadir los campeones publicados desde entonces mantiene el modelo al día.
2. **Nombres de clase unificados.** Algunos campeones aparecen con dos grafías heredadas del proceso de anotación. Se mantienen por compatibilidad con los pesos publicados, y una versión futura puede fusionarlas.
3. **Escenas con mucha gente.** El minimapa de una retransmisión suele tener a los diez campeones en pantalla, solapados en las peleas. Un conjunto de test hecho con peleas de equipo completas mediría ese caso directamente.
4. **Métricas de seguimiento.** Cambios de identidad e IDF1 sobre secuencias etiquetadas, para medir el tracker además del detector.

## Cierre de la serie

Cuatro modelos del zoo en cinco semanas: dos de inspección industrial con limitaciones del mundo real y dos de esports con cifras casi perfectas. En todos los casos, la parte más útil del artículo fue la misma: explicar para qué sirve el modelo, qué significan las cifras en ese contexto y cuál es el siguiente paso práctico.

Los pesos están en [Hugging Face](https://huggingface.co/jparedesDS/lol-map-tracking-object-detection) y la documentación en el [zoo object-detection-models](https://github.com/jparedesDS/object-detection-models/tree/main/projects/league-of-legends-tracking). Licencia MIT. League of Legends es una marca de Riot Games, y este proyecto no está afiliado a Riot ni cuenta con su respaldo.

{{< /lang-panel >}}
