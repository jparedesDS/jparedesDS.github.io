---
title: "scoutzknivez_gravity_v2 in CS2: the jumps, the shots and the light of 1.6"
title_es: "scoutzknivez_gravity_v2 en CS2: los saltos, los tiros y la luz de 1.6"
date: 2026-12-30T18:30:00+01:00
draft: false
lang: en
locale: en_US
description: "How the CS 1.6 map scoutzknivez_gravity_v2 was copied to Counter-Strike 2 from its original .bsp: gravity by zones in a script, damage measured in the game against 1.6 and every wall painted with its original light."
description_es: "Cómo se copió a Counter-Strike 2 el mapa de CS 1.6 scoutzknivez_gravity_v2 a partir de su .bsp original: gravedad por zonas con un script, daño medido en el juego frente a 1.6 y cada muro pintado con su luz original."
summary: "The fourth map in Mods, free on the Steam Workshop: scoutzknivez_gravity_v2, scouts and knives with almost no gravity. What was measured against 1.6, what CS2 does not do by itself and the bugs that only showed up by playing."
summary_es: "El cuarto mapa de Mods, gratis en la workshop de Steam: scoutzknivez_gravity_v2, scouts y cuchillos casi sin gravedad. Qué se ha medido frente a 1.6, qué no hace CS2 por sí solo y los fallos que solo salieron jugando."
readTime: 6
tags: [cs2, counter-strike, mods, steam-workshop, source-2, goldsrc, python, javascript]
slug: "scoutzknivez-gravity-v2"
images: ["/images/scoutzknivez-gravity-v2.jpg"]
---

{{< lang-panel en >}}
**One scout, one knife, almost no gravity.** `scoutzknivez_gravity_v2` is a community classic of Counter-Strike 1.6. This is a 1:1 copy for Counter-Strike 2, made from the original `.bsp`: the same walls, textures and shadows, and the same jumps, shots and falls. It is part of [propovcs2.com](https://propovcs2.com/), like [PROPOVCS2 LAB](/en/blog/2026/12/30/propovcs2-lab/) and [he_tennis](/en/blog/2026/12/30/he-tennis/).

The map is free on the [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866585646), and you can see it in action on [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/scoutzknivez_gravity_v2). The code is private, so this post is the tour: how it plays, what was measured against 1.6 and what CS2 does not do by itself.

{{< clip src="scoutzknivez-gravity-v2" poster="scoutzknivez-gravity-v2-map.jpg" label="The map in 1.6, and then long jumps with the scout in CS2. 8 seconds, no sound" >}}

## How to play

1. **Everyone has a scout and a knife.** You get 10 bullets per life and no reload. There is no buying, no bomb and no armor.
2. **Jump.** Gravity depends on where you stand: you jump 450 units high in your base, 150 in the rest of the map and 45 in the pits, like a normal jump.
3. **Build up speed in the air.** Air acceleration is 100: turn the mouse while you jump and you go faster.
4. **Mind the landing.** Falls take as much health as in 1.6.
5. **Look for the secrets.** A wall that breaks, a tower that throws you into the sky and a room with only one way in.

![In the middle of a jump, with the scout in hand and the rooftops below](/images/scoutzknivez-gravity-v2-jump.jpg)

It opens ready to play with the rules of 1.6, whatever game mode CS2 starts it in: no bots, no warm-up, no time limit and no friendly fire. Rounds last 5 minutes, and if the time runs out nobody wins.

## Read, not placed by eye

The generator reads the faces, the textures, the light and the entities of the original map and writes them again in Source 2, in the same units.

![Left: the map in Counter-Strike 1.6. Right: this copy in CS2, from the same three cameras](/images/scoutzknivez-gravity-v2-comparison.jpg)

Left: Counter-Strike 1.6. Right: this map in CS2, from the same three cameras.

How it plays was measured too, in the game, with a script that is not part of the map:

| Part | In 1.6 | Measured in CS2 |
|---|---|---|
| **Jump** in the pits, the map and the bases | 45, 150 and 450 u | 44, 147 and 440 u |
| **Scout** to the chest, stomach and legs | 75, 94 and 56 | 74, 93 and 56 |
| **Knife**, two slashes in a row | 20 and 15 | 20 and 15 |
| **Knife**, stab from the front and from behind | 65 and 195 | 65 and 195 |
| **Tower**, launch speed standing up | 790 u/s | 825 u/s |
| **Falling** at 555, 707, 847 and 942 u/s, health lost | 11, 43, 72 and 92 | 12, 44, 73 and 93 |
| **Breakable walls**, shots they take | 4 and 7 | 4 and 7 |
| **Spawns** | 18 CT and 16 T | 18 CT and 16 T |

## Gravity by zones

In 1.6 the map changes your gravity with invisible volumes. CS2 has the same kind of volume, but it does not work on players: it notices that you are inside and your gravity stays the same. The one that pushes you up the tower does not work well either, because it pushes on every step of the game.

So a script of the map does it. On every step it checks which zone you are touching and gives you back the part of the gravity you should not feel. As in 1.6, you keep the gravity of the last zone you touched.

One detail took a while to find. CS2 moves you with the speed of the middle of the step, so at take-off half a step was missing. Without it, a jump of 450 units stays at 431.

The same script gives out the weapons, does the damage of the scout, the knife and the falls with the numbers of 1.6, and sets the rules of the match.

## The light of 1.6, painted on the walls

The original map stores the light of every wall, shadow by shadow. Instead of lighting the copy again, the generator multiplies each texture by its own light, and CS2 shows the result as it is. Compared with the 1.6 screenshots, the colors are 1 or 2 points apart out of 255.

The sky is the one from 1.6 too. The map asks for one that never came with it, and then the game shows its own, `desert`. Until version 1.3.0, of January 2, 2027, only the part that appears in the 1.6 screenshots was real, and a program filled in the rest. Now it is the original, pixel by pixel.

Players and weapons do need light of their own, and Valve's tool for baking it only works with a graphics card with ray tracing. Here the processor does it: [Mesa](https://www.mesa3d.org/) includes a graphics card made of software that can trace rays, and it takes about three minutes.

![The street under the walkway, with the shadows of 1.6 on the floor](/images/scoutzknivez-gravity-v2-street.jpg)

With 9 bots moving, at 1366 × 768, it runs at 155 FPS on the test PC, the same as Dust II with the same settings.

## Bugs that only showed up by playing

- **15 of the 34 spawns left you stuck.** CS2 lifts players 32 units when they spawn, and in the low rooms their heads ended up inside the ceiling. Now they spawn with their feet on the floor, and in six rounds with 19 bots nobody got stuck.
- **The sky was not solid.** In 1.6 it closes the map; in CS2 you go through it. There is now an invisible wall behind each piece of sky, and none of 36 launches against the edge at 3400 u/s got out.
- **Bots did not join.** The compiler did not know where to start the navigation mesh.
- **Falls took less health than in 1.6,** and the scout came with 20 extra bullets.

107 tests now check that the map looks like the 1.6 screenshots, that nobody can get out or spawn stuck, and that the script jumps, pushes and hurts like 1.6.

## What is different

- **The weapon is the SSG 08.** It looks, sounds and aims like in CS2, also in the air. In 1.6, shooting mid-jump was very inaccurate.
- **Players, weapons and sounds** are the ones from CS2.
- **Crouched players are taller:** 54 units in CS2 and 36 in 1.6. There are five corners where you no longer fit, and none of them blocks a path.
- **A scout shot to the head** takes 148, not 300. With 100 health it is the same.
- **The radar shows the map,** but not the secret room. In 1.6 it only showed your teammates.
- **Four small propovcs2.com plates:** one on each side of the map and one next to each of Joey's signs, which stay as they were.

## Known limits

- It has only been tested on local games, alone and with bots, not on a remote server.
- The light is painted on the walls: muzzle flashes do not light them up and players cast no shadow on them.

## Play it

1. Open [scoutzknivez_gravity_v2 on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866585646) and press **Subscribe**.
2. In CS2, go to **Play → Workshop Maps**, choose it and press **Go**.
3. To play with bots, type `bot_quota 9` in the console once the first round has started.

It is a normal map made with Valve's official tools: it collects nothing and does not touch your game. If something is not like in 1.6, say so in the Workshop comments or [on GitHub](https://github.com/jparedesDS/game-mods/issues). The other maps are in [Mods](/en/mods/).

## Credits

`scoutzknivez_gravity_v2` is a community map for Counter-Strike 1.6. Joey (Dragonjoey14) signs it on the sign inside, and it is based on `scoutzknivez`, whose author is not named in the file. If you know who made it, [get in touch](/en/contact/) and the credit goes here.

Counter-Strike and Steam are trademarks of Valve Corporation, and this project is not affiliated with Valve.

{{< /lang-panel >}}

{{< lang-panel es >}}
**Una scout, un cuchillo y casi sin gravedad.** `scoutzknivez_gravity_v2` es un clásico de la comunidad de Counter-Strike 1.6. Esta es una copia a escala 1:1 para Counter-Strike 2, hecha a partir del `.bsp` original: los mismos muros, texturas y sombras, y se salta, se dispara y se cae igual. Es parte de [propovcs2.com](https://propovcs2.com/), como [PROPOVCS2 LAB](/en/blog/2026/12/30/propovcs2-lab/) y [he_tennis](/en/blog/2026/12/30/he-tennis/).

El mapa es gratis y está en la [workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866585646), y en [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/scoutzknivez_gravity_v2) puedes verlo en marcha. El código es privado, así que esta entrada es la visita guiada: cómo se juega, qué se ha medido frente a 1.6 y qué no hace CS2 por sí solo.

{{< clip src="scoutzknivez-gravity-v2" poster="scoutzknivez-gravity-v2-map.jpg" label="El mapa en 1.6 y, después, saltos largos con la scout en CS2. 8 segundos, sin sonido" >}}

## Cómo se juega

1. **Todos llevan scout y cuchillo.** Son 10 balas por vida, sin recarga. No hay compra, bomba ni chaleco.
2. **Salta.** La gravedad cambia según dónde pises: en tu base subes 450 unidades, en el resto del mapa 150 y en los fosos 45, como en un salto normal.
3. **Coge velocidad en el aire.** La aceleración en el aire está a 100: gira el ratón mientras saltas e irás más rápido.
4. **Cuidado al caer.** Las caídas quitan la misma vida que en 1.6.
5. **Busca los secretos.** Una pared que se rompe, una torre que te lanza al cielo y una sala a la que solo se llega de una manera.

![En mitad de un salto, con la scout en la mano y los tejados debajo](/images/scoutzknivez-gravity-v2-jump.jpg)

Se abre listo para jugar con las reglas de 1.6, sea cual sea el modo de CS2 con el que empiece: sin bots, sin calentamiento, sin límite de tiempo y sin fuego amigo. Las rondas duran 5 minutos y, si se acaba el tiempo, no gana nadie.

## Leído, no puesto a ojo

El generador lee las caras, las texturas, la luz y las entidades del mapa original y las vuelve a escribir en Source 2, en las mismas unidades.

![Izquierda: el mapa en Counter-Strike 1.6. Derecha: esta copia en CS2, desde las mismas tres cámaras](/images/scoutzknivez-gravity-v2-comparison.jpg)

Izquierda: Counter-Strike 1.6. Derecha: este mapa en CS2, desde las mismas tres cámaras.

También está medido cómo se juega, dentro de CS2 y con un script que no va en el mapa:

| Parte | En 1.6 | Medido en CS2 |
|---|---|---|
| **Salto** en foso, mapa y base | 45, 150 y 450 u | 44, 147 y 440 u |
| **Scout** en pecho, estómago y piernas | 75, 94 y 56 | 74, 93 y 56 |
| **Cuchillo**, dos tajos seguidos | 20 y 15 | 20 y 15 |
| **Cuchillo**, puñalada de frente y por la espalda | 65 y 195 | 65 y 195 |
| **Torre**, velocidad de salida de pie | 790 u/s | 825 u/s |
| **Caer** a 555, 707, 847 y 942 u/s, vida que quita | 11, 43, 72 y 92 | 12, 44, 73 y 93 |
| **Paredes rompibles**, disparos que aguantan | 4 y 7 | 4 y 7 |
| **Apariciones** | 18 CT y 16 T | 18 CT y 16 T |

## Gravedad por zonas

En 1.6, el mapa te cambia la gravedad con volúmenes invisibles. CS2 tiene ese mismo tipo de volumen, pero no funciona con jugadores: detecta que estás dentro y tu gravedad sigue igual. El que te empuja torre arriba tampoco funciona bien, porque empuja en cada paso del juego.

Así que lo hace un script del mapa. En cada paso mira qué zona estás tocando y te devuelve la parte de la gravedad que no deberías notar. Como en 1.6, conservas la gravedad de la última zona que tocaste.

Hubo un detalle que costó encontrar. CS2 te mueve con la velocidad de la mitad del paso, así que al despegar faltaba medio paso. Sin él, un salto de 450 unidades se queda en 431.

El mismo script reparte las armas, aplica el daño de la scout, del cuchillo y de las caídas con los números de 1.6 y pone las reglas de la partida.

## La luz de 1.6, pintada en los muros

El mapa original guarda la luz de cada muro, sombra a sombra. En lugar de volver a iluminar la copia, el generador multiplica cada textura por su propia luz, y CS2 enseña el resultado tal cual. Frente a las capturas de 1.6, los colores se separan 1 o 2 puntos sobre 255.

El cielo también es el de 1.6. El mapa pide uno que nunca vino con él, y entonces el juego enseña el suyo, `desert`. Hasta la versión 1.3.0, del 2 de enero de 2027, solo era real la parte que sale en las capturas de 1.6, y un programa rellenaba el resto. Ahora es el original, píxel a píxel.

Los jugadores y las armas sí necesitan su propia luz, y la herramienta de Valve que la hornea solo funciona con una gráfica con trazado de rayos. Aquí lo hace el procesador: [Mesa](https://www.mesa3d.org/) incluye una gráfica hecha por software que sabe trazar rayos, y tarda unos tres minutos.

![La calle bajo la pasarela, con las sombras de 1.6 en el suelo](/images/scoutzknivez-gravity-v2-street.jpg)

Con 9 bots moviéndose, a 1366 × 768, va a 155 FPS en el PC de pruebas, lo mismo que Dust II con la misma configuración.

## Fallos que solo salieron jugando

- **15 de las 34 apariciones te dejaban clavado.** CS2 sube 32 unidades a los jugadores al aparecer, y en las salas bajas la cabeza quedaba dentro del techo. Ahora aparecen con los pies en el suelo, y en seis rondas con 19 bots no se quedó clavado nadie.
- **El cielo no era sólido.** En 1.6 cierra el mapa; en CS2 lo atraviesas. Ahora hay un muro invisible detrás de cada trozo de cielo, y ninguno de los 36 lanzamientos contra el borde a 3400 u/s logró salir.
- **No entraban bots.** El compilador no sabía por dónde empezar la malla de navegación.
- **Las caídas quitaban menos vida que en 1.6,** y la scout traía 20 balas de más.

Ahora 107 tests comprueban que el mapa se parece a las capturas de 1.6, que nadie puede salirse ni aparecer clavado y que el script salta, empuja y hace daño como 1.6.

## Qué cambia

- **El arma es la SSG 08.** Se ve, suena y apunta como en CS2, también en el aire. En 1.6, disparar saltando era muy impreciso.
- **Los jugadores, las armas y los sonidos** son los de CS2.
- **Agachado se es más alto:** 54 unidades en CS2 y 36 en 1.6. Hay cinco rincones donde ya no cabes, y ninguno corta un paso.
- **Un tiro de scout en la cabeza** quita 148, no 300. Con 100 de vida es lo mismo.
- **El radar enseña el mapa,** pero no la sala secreta. En 1.6 solo salían tus compañeros.
- **Cuatro placas pequeñas de propovcs2.com:** una a cada lado del mapa y otra junto a cada cartel de Joey, que quedan como estaban.

## Límites conocidos

- Solo está probado en partidas locales, a solas y con bots, no en un servidor remoto.
- La luz va pintada en los muros: los fogonazos no los iluminan y los jugadores no les hacen sombra.

## Jugarlo

1. Abre [scoutzknivez_gravity_v2 en la workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866585646) y pulsa **Suscribirse**.
2. En CS2, entra en **Jugar → Mapas del Workshop**, elígelo y pulsa **Iniciar**.
3. Para jugar con bots, escribe `bot_quota 9` en la consola cuando haya empezado la primera ronda.

Es un mapa normal, hecho con las herramientas oficiales de Valve: no recoge nada y no toca tu juego. Si algo no es como en 1.6, dilo en los comentarios de la workshop o [en GitHub](https://github.com/jparedesDS/game-mods/issues). Los otros mapas están en [Mods](/mods/).

## Créditos

`scoutzknivez_gravity_v2` es un mapa de la comunidad de Counter-Strike 1.6. Lo firma Joey (Dragonjoey14) en el cartel que hay dentro, y parte de `scoutzknivez`, cuyo autor no aparece en el archivo. Si sabes quién lo hizo, [escríbeme](/contact/) y el crédito aparecerá aquí.

Counter-Strike y Steam son marcas de Valve Corporation, y este proyecto no está afiliado a Valve.

{{< /lang-panel >}}
