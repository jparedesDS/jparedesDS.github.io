---
title: "Turning CAD drawings into data: extracting DXF entities with Python"
title_es: "Convertir planos CAD en datos: extracción de entidades DXF con Python"
date: 2026-12-13T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "How my extract-data-dxf scripts convert DWG drawings to DXF in batch, read every entity with ezdxf into plain Python records and rebuild the geometry in a new file, tested on a small flange drawing."
description_es: "Cómo mis scripts de extract-data-dxf convierten planos DWG a DXF por lotes, leen cada entidad con ezdxf como registros de Python y reconstruyen la geometría en un archivo nuevo, probado con un plano sencillo de una brida."
summary: "A small Python toolkit for industrial drawings: batch DWG to DXF conversion, a reader for 31 entity types and a writer that rebuilds the geometry. With a worked example on a weld-neck flange."
summary_es: "Un pequeño conjunto de herramientas en Python para planos industriales: conversión por lotes de DWG a DXF, un lector de 31 tipos de entidad y un escritor que reconstruye la geometría. Con un ejemplo práctico sobre una brida de cuello para soldar."
readTime: 6
tags: [python, cad, dxf, ezdxf, engineering, automation]
slug: "dxf-round-trip"
---

{{< lang-panel en >}}
Most of my day-to-day work in industrial engineering is documents: data sheets, drawings and the tables that connect them. A lot of that information lives in CAD files, and getting it out reliably is half of any automation project. [extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf) is a small toolkit I wrote for exactly that first step: turning a drawing into data you can search, count and transform.

## Two scripts, one pipeline

**`dwg-to-dxf.py`** handles the format problem. Most drawings arrive as DWG, AutoCAD's binary format, which Python libraries cannot read directly. The script calls the free **ODA File Converter** on a whole folder at once, with an audit pass on every file, and writes DXF. DXF is the open text format that libraries like [ezdxf](https://ezdxf.readthedocs.io/) understand.

```python
cmd = [ODA_CONVERTER, INPUT_FOLDER, OUTPUT_FOLDER,
       "ACAD2018", "DXF", "0", "1", "*.DWG"]
subprocess.run(cmd)
```

**`extract-data-dxf.py`** does the reading. It walks the drawing's model space with ezdxf and turns each entity into a plain Python dictionary. It covers **31 entity types**: lines, circles, arcs, polylines, ellipses, text and multiline text, dimensions, block references, hatches, splines, images, meshes and more. Each record keeps the fields that define the entity:

```python
{"type": "CIRCLE", "center_point": Vec3(0, 0, 0), "radius": 82.5}
{"type": "TEXT", "text": 'WN FLANGE 2" CL300', "insert_point": Vec3(-60, -100, 0)}
```

Block references are expanded recursively, so the contents of a title block or a standard part end up in the same list as the rest of the drawing. Finally, a writer function rebuilds a new DXF from those records.

## A worked example

To show the pipeline end to end, I drew a simplified **2-inch Class 300 weld-neck flange** with ezdxf: the outer edge, the bore, eight bolt holes on a pitch circle, a centre line, the section outline, a title and a note with the standard.

Running the extractor gives one record per entity. From there, the questions you usually ask of a drawing become a few lines of Python:

```python
data = extract_dwg_data("flange.dxf")

circles = [e for e in data if e.get("type") == "CIRCLE"]
holes = [c for c in circles if c["radius"] < 15]
texts = [e["text"] for e in data if e.get("type") in ("TEXT", "MTEXT")]

print(len(holes), "bolt holes")   # 8 bolt holes
print(texts)                       # ['WN FLANGE 2" CL300', 'ASME B16.5\\PRF']
```

Then the writer rebuilds the drawing. Comparing the two files entity by entity, all **ten circles, the centre line, the polyline vertices, and both texts with their positions come back identical**. That is the core promise of the tool: the geometry and the written information survive the trip from CAD to data and back.

## Where it is useful

- **Data sheet cross-checks.** Pull every text string from a drawing and compare tags, sizes and ratings against the data sheet or the purchase order.
- **Counting and measuring.** Bolt holes, nozzle positions or the overall dimensions of a part can be read straight from the geometry.
- **Indexing large archives.** Converting a folder of DWG files and extracting their texts makes a drawing archive searchable.
- **Feeding other tools.** Plain records are easy to export to pandas, JSON or a database, or to use as structured input for document AI.

## What comes next

The reader already extracts a lot more than the writer uses. The natural next steps are to carry it through:

1. **Layers, line types and colours.** On engineering drawings the layer often *is* the meaning: hidden lines, dimensions, welding symbols. Keeping them in every record makes filtering by layer possible.
2. **Dimensions and blocks in the rebuilt file.** ezdxf can render dimensions and copy block definitions, so the rebuilt drawing can keep its annotations and standard parts too.
3. **A round-trip test in the repository.** A small known drawing, run through the pipeline on every change, so new entity types can be added with confidence.
4. **A command-line interface.** Input and output paths as arguments, plus a JSON export option, so the scripts can run in batch jobs.

The scripts are in the [extract-data-dxf repository](https://github.com/jparedesDS/extract-data-dxf), MIT licensed. The example drawing was generated with ezdxf 1.4.5 and contains no client data.

{{< /lang-panel >}}

{{< lang-panel es >}}
La mayor parte de mi trabajo diario en ingeniería industrial son documentos: hojas de datos, planos y las tablas que los relacionan. Mucha de esa información vive en archivos CAD, y sacarla de forma fiable es la mitad de cualquier proyecto de automatización. [extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf) es un pequeño conjunto de herramientas que escribí justo para ese primer paso: convertir un plano en datos que se puedan buscar, contar y transformar.

## Dos scripts, un proceso

**`dwg-to-dxf.py`** resuelve el problema del formato. La mayoría de los planos llegan en DWG, el formato binario de AutoCAD, que las librerías de Python no pueden leer directamente. El script ejecuta el conversor gratuito **ODA File Converter** sobre una carpeta entera de una vez, con una auditoría de cada archivo, y genera DXF. DXF es el formato de texto abierto que entienden librerías como [ezdxf](https://ezdxf.readthedocs.io/).

```python
cmd = [ODA_CONVERTER, INPUT_FOLDER, OUTPUT_FOLDER,
       "ACAD2018", "DXF", "0", "1", "*.DWG"]
subprocess.run(cmd)
```

**`extract-data-dxf.py`** se encarga de la lectura. Recorre el espacio modelo del plano con ezdxf y convierte cada entidad en un diccionario de Python. Cubre **31 tipos de entidad**: líneas, círculos, arcos, polilíneas, elipses, textos y textos multilínea, cotas, referencias a bloques, sombreados, splines, imágenes, mallas y más. Cada registro guarda los campos que definen la entidad:

```python
{"type": "CIRCLE", "center_point": Vec3(0, 0, 0), "radius": 82.5}
{"type": "TEXT", "text": 'WN FLANGE 2" CL300', "insert_point": Vec3(-60, -100, 0)}
```

Las referencias a bloques se expanden de forma recursiva, así que el contenido de un cajetín o de una pieza normalizada acaba en la misma lista que el resto del plano. Por último, una función de escritura reconstruye un DXF nuevo a partir de esos registros.

## Un ejemplo práctico

Para mostrar el proceso completo dibujé con ezdxf una **brida de cuello para soldar de 2 pulgadas y clase 300**, simplificada: el borde exterior, el interior, ocho taladros sobre el círculo de tornillos, un eje, el contorno de la sección, un título y una nota con la norma.

El extractor devuelve un registro por entidad. A partir de ahí, las preguntas que se suelen hacer a un plano son unas pocas líneas de Python:

```python
data = extract_dwg_data("flange.dxf")

circles = [e for e in data if e.get("type") == "CIRCLE"]
holes = [c for c in circles if c["radius"] < 15]
texts = [e["text"] for e in data if e.get("type") in ("TEXT", "MTEXT")]

print(len(holes), "bolt holes")   # 8 bolt holes
print(texts)                       # ['WN FLANGE 2" CL300', 'ASME B16.5\\PRF']
```

Después, el escritor reconstruye el plano. Al comparar los dos archivos entidad por entidad, **los diez círculos, el eje, los vértices de la polilínea y los dos textos con sus posiciones vuelven idénticos**. Es la promesa central de la herramienta: la geometría y la información escrita sobreviven al viaje de CAD a datos y de vuelta.

## Para qué sirve

- **Contrastar hojas de datos.** Sacar todos los textos de un plano y comparar etiquetas, tamaños y clases con la hoja de datos o el pedido.
- **Contar y medir.** Los taladros, la posición de las tubuladuras o las dimensiones generales de una pieza se pueden leer directamente de la geometría.
- **Indexar archivos grandes.** Convertir una carpeta de DWG y extraer sus textos hace que un archivo de planos se pueda buscar.
- **Alimentar otras herramientas.** Los registros simples son fáciles de exportar a pandas, JSON o una base de datos, o de usar como entrada estructurada para IA documental.

## Qué viene después

El lector ya extrae bastante más de lo que usa el escritor. Los siguientes pasos naturales son aprovecharlo:

1. **Capas, tipos de línea y colores.** En los planos de ingeniería la capa suele *ser* el significado: líneas ocultas, cotas, símbolos de soldadura. Guardarlas en cada registro permite filtrar por capa.
2. **Cotas y bloques en el plano reconstruido.** ezdxf puede generar las cotas y copiar las definiciones de bloque, así que el plano reconstruido también puede conservar sus anotaciones y piezas normalizadas.
3. **Una prueba de ida y vuelta en el repositorio.** Un plano pequeño y conocido que pase por el proceso en cada cambio, para añadir nuevos tipos de entidad con seguridad.
4. **Una interfaz de línea de comandos.** Las rutas de entrada y salida como argumentos, más una opción de exportar a JSON, para poder ejecutar los scripts en procesos por lotes.

Los scripts están en el [repositorio extract-data-dxf](https://github.com/jparedesDS/extract-data-dxf), con licencia MIT. El plano de ejemplo se generó con ezdxf 1.4.5 y no contiene datos de ningún cliente.

{{< /lang-panel >}}
