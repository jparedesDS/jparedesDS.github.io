---
title: "What a DXF round trip loses: testing my CAD extraction script"
title_es: "Lo que se pierde en una ida y vuelta DXF: poniendo a prueba mi script de extracción CAD"
date: 2026-12-13T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "My DXF extraction script claims to rebuild a drawing from the entities it reads. A round-trip test on a small flange drawing shows what survives: the geometry, but not the dimensions, layers, text sizes or blocks."
description_es: "Mi script de extracción DXF dice reconstruir un plano a partir de las entidades que lee. Una prueba de ida y vuelta con un plano sencillo de una brida muestra qué sobrevive: la geometría, pero no las cotas, las capas, el tamaño de los textos ni los bloques."
summary: "A Python script that reads every entity in a DXF file and writes a new one. I built a small test drawing, ran it through, and compared the two files entity by entity."
summary_es: "Un script de Python que lee todas las entidades de un archivo DXF y escribe uno nuevo. Construí un plano de prueba pequeño, lo pasé por el script y comparé los dos archivos entidad por entidad."
readTime: 7
tags: [python, cad, dxf, ezdxf, engineering, automation, testing]
slug: "dxf-round-trip"
---

{{< lang-panel en >}}
Most of my day-to-day work in industrial engineering is documents: data sheets, drawings and the tables that connect them. A lot of that information lives in CAD files, and getting it out reliably is half of any automation project. [extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf) was an early attempt at that. This post puts it through the test it should have had from the start: read a drawing, write it back, and check what changed.

## What the script does

The repository has two small scripts:

- **`dwg-to-dxf.py`** calls the free ODA File Converter to batch-convert DWG files, AutoCAD's binary format, into DXF, the text format that Python libraries can read.
- **`extract-data-dxf.py`** uses [ezdxf](https://ezdxf.readthedocs.io/) to walk the model space, turns each entity into a Python dictionary, and then rebuilds a new DXF from those dictionaries.

The reader is ambitious. It has branches for **31 entity types**: lines, circles, arcs, polylines, text, dimensions, block references, hatches, splines, images, meshes, viewports and more. Each branch keeps the fields that define the shape. A circle becomes this:

```python
{"type": "CIRCLE", "center_point": Vec3(0, 0, 0), "radius": 82.5}
```

That dictionary format is the useful part. Once a drawing is a list of plain records, you can search it, count bolt holes or pull out every text string. The write-back step is what claims the extraction is complete.

## The test

To test it, I drew a simplified 2-inch weld-neck flange with ezdxf. It has 18 entities spread over four layers, chosen to touch the things a real drawing depends on:

| Content | Entities | Detail |
|---|---:|---|
| Outer edge, bore and 8 bolt holes | 10 circles | Layer `CONTOUR` |
| Centre line | 1 line | Linetype `CENTER` |
| Section outline | 1 closed polyline | |
| Title | 1 text | Height 5 |
| Standard note | 1 multiline text | |
| Outside diameter and bore | 2 dimensions | Layer `DIMS` |
| Bolt symbol | 2 block references | One rotated 30° and scaled ×2 |

Then I imported the script's two functions unchanged, ran `extract_dwg_data` on the file and `create_dwg_file` on the result, and compared input and output.

## What came back

| Property | Input | Output |
|---|---|---|
| Entities | 18 | 16 |
| Circles, line and polyline vertices | ✓ | ✓ identical |
| Text strings and positions | ✓ | ✓ identical |
| Dimensions | 2 | **0** |
| Layers in use | 4 | **1** (everything on `0`) |
| Line type of the centre line | `CENTER` | `BYLAYER` |
| Polyline closed | yes | **no** |
| Text height | 5 | **2.5** (default) |
| Block references | 2, at (200, 0) and (220, 0) | 2, both at **(0, 0)**, no rotation or scale |
| Block definition `BOLT` | present | **missing** |

The geometry survives. Everything that turns geometry into a drawing does not.

## Why each one fails

**Dimensions vanish without an error.** The reader handles a dimension with a helper that builds a new dictionary, and that dictionary has no `"type"` key. When the writer later looks up `entity.get("type")`, it gets `None`, matches no branch and skips the entity. The dimension text, insert point and definition points are all extracted correctly and then dropped. Fixing the key alone would not be enough: ezdxf's `add_linear_dim` returns an object that has to be `.render()`ed to produce any visible geometry, and the writer never calls it.

**Layers, line types and sizes are never copied.** The reader stores shape parameters only, not `dxf.layer`, `dxf.linetype`, `dxf.color` or the text height. The writer creates every entity with ezdxf's defaults, so everything lands on layer `0` with a 2.5-unit text height. For a drawing that is a real loss: on most engineering drawings the layer *is* the meaning (hidden lines, dimensions, welding symbols, revision clouds).

**Closed polylines open.** `get_points()` returns the vertices, but closure is a separate flag (`closed`) that is not stored. The flange section comes back as an open outline.

**Blocks break completely.** For a block reference, the reader stores the block's *contents* but not the reference's own insert point, rotation or scale. The writer then places the reference at the first nested entity's `insert_point`, which a circle does not have, so it falls back to the origin. And the block definition itself is never written to the new file. ezdxf saves the file anyway, but running its `audit()` on the output deletes both references as *"INSERT without required BLOCK definition"*. Bolt symbols, title blocks and standard parts are usually blocks, so on a real drawing this would be most of the content.

**Some branches cannot run at all.** Six writer branches call methods that ezdxf's model space does not have, such as `add_light`, `add_mleader` and `add_viewport`. A drawing containing one of those entities would stop the writer with an `AttributeError`.

## What I would change

1. **Keep the whole entity, not a hand-picked subset.** For a copy, ezdxf already does this properly. `Importer` or `entity.copy()` carry every attribute, and blocks come along with their definitions. Hand-written dictionaries only make sense for the *analysis* view.
2. **Make the analysis record explicit and complete.** Every record should keep `type`, `layer`, `linetype`, `color` and `handle`, plus the shape fields. Then the dictionary list is something you can trust when you count, filter or export it.
3. **Expand blocks for analysis.** `virtual_entities()` returns a block reference's contents already transformed by its insert point, rotation and scale. That is what you want when counting bolt holes or reading attribute text.
4. **Ship the round-trip test with the code.** The comparison in this post is about 40 lines. A test that builds a known drawing, runs the pipeline and asserts entity counts, layers and the audit result would have caught every issue above.
5. **Fix the README.** It names a script and a clone URL that do not match the repository, and it promises a "vector representation" that the code does not produce.

## The honest scope

As an **extractor**, the script is useful today. It walks a real model space without crashing on the common entity types, and the dictionaries hold the right geometry and text. As a **converter**, it should not be used. It loses information silently, which is worse than failing loudly.

That distinction matters more in engineering than in most fields. A drawing that looks right but has lost its dimensions or its layer structure is exactly the kind of document that reaches a workshop and causes a problem three steps later.

The scripts are in the [extract-data-dxf repository](https://github.com/jparedesDS/extract-data-dxf), MIT licensed. The test drawing was generated with ezdxf 1.4.5 and contains no client data.

{{< /lang-panel >}}

{{< lang-panel es >}}
La mayor parte de mi trabajo diario en ingeniería industrial son documentos: hojas de datos, planos y las tablas que los relacionan. Mucha de esa información vive en archivos CAD, y sacarla de forma fiable es la mitad de cualquier proyecto de automatización. [extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf) fue uno de mis primeros intentos. Este artículo lo somete a la prueba que debería haber tenido desde el principio: leer un plano, volver a escribirlo y comprobar qué ha cambiado.

## Qué hace el script

El repositorio tiene dos scripts pequeños:

- **`dwg-to-dxf.py`** llama al conversor gratuito ODA File Converter para convertir por lotes archivos DWG, el formato binario de AutoCAD, a DXF, el formato de texto que pueden leer las librerías de Python.
- **`extract-data-dxf.py`** usa [ezdxf](https://ezdxf.readthedocs.io/) para recorrer el espacio modelo, convierte cada entidad en un diccionario de Python y después reconstruye un DXF nuevo a partir de esos diccionarios.

El lector es ambicioso. Tiene ramas para **31 tipos de entidad**: líneas, círculos, arcos, polilíneas, textos, cotas, referencias a bloques, sombreados, splines, imágenes, mallas, ventanas gráficas y más. Cada rama guarda los campos que definen la forma. Un círculo queda así:

```python
{"type": "CIRCLE", "center_point": Vec3(0, 0, 0), "radius": 82.5}
```

Ese formato de diccionario es la parte útil. Cuando un plano es una lista de registros simples, se puede buscar en él, contar los taladros de los tornillos o sacar todos los textos. El paso de reescritura es el que pretende demostrar que la extracción está completa.

## La prueba

Para probarlo dibujé con ezdxf una brida de cuello para soldar de 2 pulgadas, simplificada. Tiene 18 entidades repartidas en cuatro capas, elegidas para tocar aquello de lo que depende un plano real:

| Contenido | Entidades | Detalle |
|---|---:|---|
| Borde exterior, interior y 8 taladros | 10 círculos | Capa `CONTOUR` |
| Eje | 1 línea | Tipo de línea `CENTER` |
| Contorno de la sección | 1 polilínea cerrada | |
| Título | 1 texto | Altura 5 |
| Nota de norma | 1 texto multilínea | |
| Diámetro exterior e interior | 2 cotas | Capa `DIMS` |
| Símbolo de tornillo | 2 referencias a bloque | Una girada 30° y escalada ×2 |

Después importé las dos funciones del script sin cambios, ejecuté `extract_dwg_data` sobre el archivo y `create_dwg_file` sobre el resultado, y comparé la entrada con la salida.

## Qué volvió

| Propiedad | Entrada | Salida |
|---|---|---|
| Entidades | 18 | 16 |
| Círculos, línea y vértices de la polilínea | ✓ | ✓ idénticos |
| Textos y posiciones | ✓ | ✓ idénticos |
| Cotas | 2 | **0** |
| Capas usadas | 4 | **1** (todo en `0`) |
| Tipo de línea del eje | `CENTER` | `BYLAYER` |
| Polilínea cerrada | sí | **no** |
| Altura del texto | 5 | **2,5** (por defecto) |
| Referencias a bloque | 2, en (200, 0) y (220, 0) | 2, ambas en **(0, 0)**, sin giro ni escala |
| Definición del bloque `BOLT` | presente | **ausente** |

La geometría sobrevive. Todo lo que convierte esa geometría en un plano, no.

## Por qué falla cada una

**Las cotas desaparecen sin dar error.** El lector trata las cotas con una función auxiliar que construye un diccionario nuevo, y ese diccionario no tiene la clave `"type"`. Cuando el escritor consulta después `entity.get("type")`, obtiene `None`, no entra en ninguna rama y se salta la entidad. El texto de la cota, su punto de inserción y sus puntos de definición se extraen bien y luego se descartan. Arreglar solo la clave no bastaría: `add_linear_dim` de ezdxf devuelve un objeto al que hay que llamar con `.render()` para que genere geometría visible, y el escritor nunca lo hace.

**Las capas, los tipos de línea y los tamaños nunca se copian.** El lector solo guarda los parámetros de forma, no `dxf.layer`, `dxf.linetype`, `dxf.color` ni la altura del texto. El escritor crea cada entidad con los valores por defecto de ezdxf, así que todo acaba en la capa `0` con textos de 2,5 unidades. En un plano eso es una pérdida real: en la mayoría de los planos de ingeniería la capa *es* el significado (líneas ocultas, cotas, símbolos de soldadura, nubes de revisión).

**Las polilíneas cerradas se abren.** `get_points()` devuelve los vértices, pero el cierre es un indicador aparte (`closed`) que no se guarda. La sección de la brida vuelve como un contorno abierto.

**Los bloques se rompen por completo.** En una referencia a bloque, el lector guarda el *contenido* del bloque, pero no el punto de inserción, el giro ni la escala de la propia referencia. El escritor coloca entonces la referencia en el `insert_point` de la primera entidad anidada, que en un círculo no existe, así que acaba en el origen. Y la definición del bloque nunca se escribe en el archivo nuevo. ezdxf lo guarda de todos modos, pero al ejecutar su `audit()` sobre la salida elimina las dos referencias por ser un *«INSERT without required BLOCK definition»*. Los símbolos de tornillo, los cajetines y las piezas normalizadas suelen ser bloques, así que en un plano real esto sería la mayor parte del contenido.

**Algunas ramas no pueden ejecutarse nunca.** Seis ramas del escritor llaman a métodos que el espacio modelo de ezdxf no tiene, como `add_light`, `add_mleader` o `add_viewport`. Un plano con alguna de esas entidades detendría el escritor con un `AttributeError`.

## Qué cambiaría

1. **Conservar la entidad completa, no un subconjunto elegido a mano.** Para copiar, ezdxf ya lo hace bien. `Importer` o `entity.copy()` mantienen todos los atributos, y los bloques viajan con sus definiciones. Los diccionarios escritos a mano solo tienen sentido para la parte de *análisis*.
2. **Hacer el registro de análisis explícito y completo.** Cada registro debería guardar `type`, `layer`, `linetype`, `color` y `handle`, además de los campos de forma. Así la lista de diccionarios es algo en lo que se puede confiar al contar, filtrar o exportar.
3. **Expandir los bloques para el análisis.** `virtual_entities()` devuelve el contenido de una referencia a bloque ya transformado por su punto de inserción, su giro y su escala. Es lo que hace falta para contar taladros o leer los textos de los atributos.
4. **Incluir la prueba de ida y vuelta con el código.** La comparación de este artículo ocupa unas 40 líneas. Una prueba que construya un plano conocido, ejecute el proceso y compruebe el número de entidades, las capas y el resultado de la auditoría habría detectado todos los problemas anteriores.
5. **Corregir el README.** Nombra un script y una URL de clonado que no coinciden con el repositorio y promete una «representación vectorial» que el código no genera.

## El alcance honesto

Como **extractor**, el script ya es útil. Recorre un espacio modelo real sin romperse con los tipos de entidad habituales, y los diccionarios contienen la geometría y los textos correctos. Como **conversor**, no debería usarse. Pierde información sin avisar, que es peor que fallar de forma visible.

Esa diferencia importa más en ingeniería que en casi cualquier otro campo. Un plano que parece correcto pero ha perdido las cotas o la estructura de capas es justo el tipo de documento que llega al taller y causa un problema tres pasos después.

Los scripts están en el [repositorio extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf), con licencia MIT. El plano de prueba se generó con ezdxf 1.4.5 y no contiene datos de ningún cliente.

{{< /lang-panel >}}
