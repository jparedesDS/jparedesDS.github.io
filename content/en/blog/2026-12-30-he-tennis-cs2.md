---
title: "he_tennis_cs2: the 1.6 classic, on a rooftop at sunset"
title_es: "he_tennis_cs2: el clásico de 1.6, en una azotea al atardecer"
date: 2026-12-30T06:00:00+01:00
draft: false
lang: en
locale: en_US
description: "he_tennis_cs2 puts the exact measurements of the CS 1.6 map he_tennis inside a glass padel court on a rooftop at sunset, for Counter-Strike 2: the same solids, a sun from the side that blinds neither team and reflections drawn by code."
description_es: "he_tennis_cs2 lleva las medidas exactas del mapa de CS 1.6 he_tennis a una pista de pádel de cristal en una azotea al atardecer, para Counter-Strike 2: los mismos sólidos, un sol de lado que no ciega a ningún equipo y reflejos dibujados por código."
summary: "The third map in Mods: he_tennis with a modern look. A glass padel court on a rooftop at sunset, built on the same solids as the exact copy, with a test that fails if anything you can touch moves a single unit."
summary_es: "El tercer mapa de Mods: he_tennis con un aspecto actual. Una pista de pádel de cristal en una azotea al atardecer, sobre los mismos sólidos que la copia exacta, con un test que falla si algo que puedes tocar se mueve una sola unidad."
readTime: 4
tags: [cs2, counter-strike, mods, steam-workshop, source-2, python]
slug: "he-tennis-cs2"
images: ["/images/he-tennis-cs2.jpg"]
---

{{< lang-panel en >}}
**The 1.6 classic, on a rooftop at sunset.** Two teams, one glass wall and 68 grenades: the measurements of the original `he_tennis`, inside a glass padel court high above the city. It is the sibling of [he_tennis](/en/blog/2026/12/30/he-tennis/), the exact copy, and part of [propovcs2.com](https://propovcs2.com/).

The map is free on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866268084), and you can see it in action on [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/he_tennis_cs2). The code is private, so this post is the tour: how it plays, what is new and what does not change. Every picture is from the game.

![The blue court behind the glass, with the sun setting behind the city](/images/he-tennis-cs2-court.jpg)

## How to play

1. **Pick up a grenade.** Nobody starts with one: they are on the floor, 30 on each side.
2. **Throw it over the glass.** The glass works like a tennis net: it does not break, and a low throw comes back to you. The line of light on top shows you how high to throw.
3. **Climb for the AWP.** Three invisible ladders on the side wall of each court take you up to a ledge with an AWP and four more grenades.

There is no buying, no bomb and no hostages. Every weapon is back in its place on the next round.

The map opens with the rules of 1.6: no bots, no warm-up and no time limit. You start with a knife and a pistol, you can carry one grenade at a time, and the last team standing wins the round. To play with bots, type `bot_add` in the console.

![The court from the eyes of a T player: the glass net, the blue floor and the CT ledge](/images/he-tennis-cs2-player.jpg)

## What is new

| Part | What you see |
|---|---|
| **Glass court** | Glass instead of concrete on the four sides, held by a steel frame like a padel court |
| **Rooftop** | A wooden deck, palm trees and hedges, with a city and mountains behind them |
| **Sunset** | A low sun with real shadows. It comes in from the side, so it blinds neither team |
| **Court** | Painted blue concrete with lines and a fine grain, and reflections made for this room |
| **Light** | Four floodlights with their beams, and a white line on top of the glass |
| **Team colors** | Amber line on the T ledge, blue line on the CT ledge |
| **Radar** | The court, the glass, the ledges and the terrace, with the PRO POV icon behind them |

![The court from above, on the rooftop, with the city around it](/images/he-tennis-cs2-city.jpg)

![The line of light on top of the glass and the CT ledge, with its blue line](/images/he-tennis-cs2-light.jpg)

The sun and the lamps stay out of the line between the two teams, so nobody plays against the glare.

![The radar: the blue court, the glass, the ledges in the color of each team and the palm trees](/images/he-tennis-cs2-radar.png)

The radar is drawn from the same solids as the map, and like in `he_tennis` it does not show the ladders or the AWPs.

## What does not change

Everything you can touch is where it was in 1.6. A test compares the map with `he_tennis`, which is read from the original map, and fails if a single unit moves.

| Part | Original and this map |
|---|---|
| **Room** | 1536 × 640 × 688 units, one court on each side |
| **Glass** | 32 units thick, 144 high, wall to wall, unbreakable |
| **Grenades** | 60 on the floor and 8 on the ledges |
| **AWP** | 2, one on each ledge |
| **Ledges** | T side at 446 units, CT side at 448, like the original |
| **Ladders** | 3 on each side, invisible |
| **Players** | 5 spawns for each team, in their original positions |

The frame, the lamps, the lines and the city are only there to look at: grenades and players go through them, or never reach them. The glass on the sides works like the old concrete walls, so grenades bounce off it in the same places, and a throw from `he_tennis` lands in the same place here.

![The same camera in Counter-Strike 1.6, in he_tennis and in he_tennis_cs2](/images/he-tennis-cs2-comparison.jpg)

The same camera in Counter-Strike 1.6, in `he_tennis` and in `he_tennis_cs2`.

## Two looks, one set of measurements

It comes from the same generator as `he_tennis`, and Hammer was not needed here either. The measurements are shared, and on top of them there are two looks: `classic`, as dark as in 1.6, and `cs2`, this one.

- **One tool builds the glass, the frame, the rooftop, the city and the sun.**
- **Another one paints the court** and adds the lines of light, the lamps and the textures.
- **The reflections of the room are drawn by code too,** without a graphics card with ray tracing.
- **The radar comes from the same solids** as the map.

102 tests, 98 in Python and 4 in Node, check that nothing you can touch has moved from the original, the rules of the match, that both teams get the same light, that the sun comes in from the side, that no light needs baking and that every texture the map uses is written.

## Known limits

- It has only been tested on a local game, not on a remote server.
- In 1.6 a round went on after the clock reached zero. CS2 calls it a draw.
- If a rival joins once the round has started, that round goes to whoever was waiting.
- All the lights are dynamic, because baking them needs a graphics card with ray tracing. It asks more of your graphics card than the dark version.
- Ladders are solid in CS2. Right against the wall you cannot grab them with a jump: take a short run.

## Play it

1. Open [he_tennis_cs2 on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866268084) and press **Subscribe**.
2. In CS2, go to **Play → Workshop Maps**, choose it and press **Go**.

The other maps are in [Mods](/en/mods/).

## Credits

`he_tennis` is a community map for Counter-Strike 1.6, and it belongs to its author. The copy used as a reference comes from [GameMaps 12445](https://www.gamemaps.com/details/12445), and its files do not name who made it. If you know, [get in touch](/en/contact/) and the credit goes here. The first picture of the comparison is a screenshot of the original from that same page. The city, the mountains, the palm trees, the hedges, the sky and the wood are Valve's, and come with CS2.

Counter-Strike and Steam are trademarks of Valve Corporation, and this project is not affiliated with Valve.

{{< /lang-panel >}}

{{< lang-panel es >}}
**El clásico de 1.6, en una azotea al atardecer.** Dos equipos, un cristal y 68 granadas: las medidas del `he_tennis` original, dentro de una pista de pádel de cristal sobre la ciudad. Es el hermano de [he_tennis](/en/blog/2026/12/30/he-tennis/), la copia exacta, y es parte de [propovcs2.com](https://propovcs2.com/).

El mapa es gratis y está en la [workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866268084), y en [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/he_tennis_cs2) puedes verlo en marcha. El código es privado, así que esta entrada es la visita guiada: cómo se juega, qué hay nuevo y qué no cambia. Todas las imágenes son del juego.

![La pista azul detrás del cristal, con el sol poniéndose tras la ciudad](/images/he-tennis-cs2-court.jpg)

## Cómo se juega

1. **Coge una granada.** Nadie empieza con una: están en el suelo, 30 en cada lado.
2. **Lánzala por encima del cristal.** Hace de red de tenis: no se rompe, y un tiro bajo vuelve hacia ti. La línea de luz de arriba te dice a qué altura tirar.
3. **Sube a por la AWP.** Tres escaleras invisibles en la pared lateral de cada campo llevan a una repisa con una AWP y cuatro granadas más.

No hay compra, bomba ni rehenes. Todas las armas vuelven a su sitio en la ronda siguiente.

El mapa se abre con las reglas de 1.6: sin bots, sin calentamiento y sin límite de tiempo. Empiezas con cuchillo y pistola, llevas una granada como mucho y la ronda es del último equipo en pie. Para jugar con bots, escribe `bot_add` en la consola.

![La pista desde los ojos de un jugador T: la red de cristal, el suelo azul y la repisa de los CT](/images/he-tennis-cs2-player.jpg)

## Qué hay nuevo

| Parte | Qué se ve |
|---|---|
| **Pista de cristal** | Cristal en lugar de hormigón en los cuatro lados, con una estructura de acero como la de una pista de pádel |
| **Azotea** | Tarima de madera, palmeras y setos, con una ciudad y montañas al fondo |
| **Atardecer** | Un sol bajo con sombras de verdad. Entra de lado, así que no ciega a ningún equipo |
| **Pista** | Hormigón pintado de azul, con líneas y grano fino, y reflejos hechos para esta sala |
| **Luz** | Cuatro focos con sus haces y una línea blanca sobre el cristal |
| **Colores de equipo** | Línea ámbar en la repisa de T y azul en la de CT |
| **Radar** | La pista, el cristal, las repisas y la terraza, con el icono de PRO POV detrás |

![La pista desde arriba, en la azotea, con la ciudad alrededor](/images/he-tennis-cs2-city.jpg)

![La línea de luz sobre el cristal y la repisa de los CT, con su línea azul](/images/he-tennis-cs2-light.jpg)

El sol y los focos quedan fuera de la línea entre los dos equipos, así que nadie juega deslumbrado.

![El radar: la pista azul, el cristal, las repisas con el color de cada equipo y las palmeras](/images/he-tennis-cs2-radar.png)

El radar se dibuja con los mismos sólidos que el mapa y, como en `he_tennis`, no enseña las escaleras ni las AWP.

## Qué no cambia

Todo lo que puedes tocar está donde estaba en 1.6. Un test compara el mapa con `he_tennis`, que sale del mapa original, y falla si se mueve una sola unidad.

| Parte | Original y este mapa |
|---|---|
| **Sala** | 1536 × 640 × 688 unidades, un campo a cada lado |
| **Cristal** | 32 unidades de grosor, 144 de alto, de pared a pared, irrompible |
| **Granadas** | 60 en el suelo y 8 en las repisas |
| **AWP** | 2, una en cada repisa |
| **Repisas** | La de T a 446 unidades y la de CT a 448, como en el original |
| **Escaleras** | 3 en cada lado, invisibles |
| **Jugadores** | 5 apariciones por equipo, en sus posiciones originales |

La estructura, los focos, las líneas y la ciudad son solo para mirar: las granadas y los jugadores los atraviesan, o nunca llegan a ellos. El cristal de los lados hace lo mismo que las antiguas paredes de hormigón, así que las granadas rebotan en los mismos sitios, y un tiro de `he_tennis` cae aquí en el mismo sitio.

![La misma cámara en Counter-Strike 1.6, en he_tennis y en he_tennis_cs2](/images/he-tennis-cs2-comparison.jpg)

La misma cámara en Counter-Strike 1.6, en `he_tennis` y en `he_tennis_cs2`.

## Dos aspectos, unas mismas medidas

Sale del mismo generador que `he_tennis`, y aquí tampoco hizo falta Hammer. Las medidas son compartidas y, encima de ellas, hay dos aspectos: `classic`, tan oscuro como en 1.6, y `cs2`, este.

- **Una herramienta levanta el cristal, la estructura, la azotea, la ciudad y el sol.**
- **Otra pinta la pista** y pone las líneas de luz, los focos y las texturas.
- **Los reflejos de la sala también se dibujan por código,** sin una gráfica con trazado de rayos.
- **El radar sale de los mismos sólidos** que el mapa.

102 tests, 98 de Python y 4 de Node, comprueban que nada de lo que puedes tocar se ha movido respecto al original, las reglas de la partida, que los dos equipos reciben la misma luz, que el sol entra de lado, que ninguna luz necesita hornearse y que se escriben todas las texturas que usa el mapa.

## Límites conocidos

- Solo está probado en una partida local, no en un servidor remoto.
- En 1.6, la ronda seguía con el reloj a cero. CS2 la da por empatada.
- Si un rival entra con la ronda empezada, esa ronda se la lleva quien estaba esperando.
- Todas las luces son dinámicas, porque hornearlas exige una gráfica con trazado de rayos. Pide más a tu gráfica que la versión oscura.
- Las escaleras son sólidas en CS2. Pegado a la pared no te agarras saltando: coge algo de carrerilla.

## Jugarlo

1. Abre [he_tennis_cs2 en la workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866268084) y pulsa **Suscribirse**.
2. En CS2, entra en **Jugar → Mapas del Workshop**, elígelo y pulsa **Iniciar**.

Los otros mapas están en [Mods](/mods/).

## Créditos

`he_tennis` es un mapa de la comunidad de Counter-Strike 1.6, y es de su autor. La copia de referencia viene de [GameMaps 12445](https://www.gamemaps.com/details/12445), y sus archivos no dicen quién lo hizo. Si lo sabes, [escríbeme](/contact/) y el crédito aparecerá aquí. La primera imagen de la comparación es una captura del original de esa misma página. La ciudad, las montañas, las palmeras, los setos, el cielo y la madera son de Valve y vienen con CS2.

Counter-Strike y Steam son marcas de Valve Corporation, y este proyecto no está afiliado a Valve.

{{< /lang-panel >}}
