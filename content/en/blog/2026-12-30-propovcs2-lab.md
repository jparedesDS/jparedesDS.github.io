---
title: "PROPOVCS2 LAB: an aim warm-up map for CS2, built on the real hitboxes"
title_es: "PROPOVCS2 LAB: un mapa de calentamiento para CS2, sobre los hitbox reales"
date: 2026-12-30T01:00:00+01:00
draft: false
lang: en
locale: en_US
description: "A free aim warm-up map for Counter-Strike 2 on the Steam Workshop: eight ball modes, five levels, targets sized from the game's real hitboxes and hit detection that rewinds the moving balls."
description_es: "Un mapa gratuito de calentamiento de puntería para Counter-Strike 2 en la workshop de Steam: ocho modos con pelotas, cinco niveles, objetivos del tamaño de los hitbox reales y una detección de impactos que rebobina las pelotas en movimiento."
summary: "PROPOVCS2 LAB is on the Steam Workshop: an eight-minute aim warm-up for CS2 with eight ball modes, targets the size of a real head and chest, and a map that rewinds its moving balls the way CS2 rewinds players."
summary_es: "PROPOVCS2 LAB ya está en la workshop de Steam: un calentamiento de puntería de ocho minutos para CS2 con ocho modos, objetivos del tamaño de una cabeza y un pecho reales, y un mapa que rebobina sus pelotas en movimiento como CS2 rebobina a los jugadores."
readTime: 7
tags: [cs2, counter-strike, mods, steam-workshop, javascript, aim-training]
slug: "propovcs2-lab"
images: ["/images/propovcs2-lab-night.png"]
---

{{< lang-panel en >}}
[PROPOVCS2 LAB](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) is a free aim warm-up map for Counter-Strike 2, now on the Steam Workshop. One round room, eight ball modes, five levels and targets based on the real hitboxes. You shoot one button and you are already training. It is part of [propovcs2.com](https://propovcs2.com/), the site with the settings, crosshairs and POVs of the pros.

The code is private, so this post is the tour: how it plays, what each mode trains and the measurements behind the numbers.

![The start screen inside CS2: WARM UP and PICK MODE, with the level, ball, spread and gun settings below](/images/propovcs2-lab-night.png)

## Eight minutes, one button

Everything is a button you shoot. There is no cursor and nowhere to walk.

- **WARM UP** jumps through the eight modes in rounds of 20 seconds, three times, and goes up one level each time, from your level up to level 5. Eight modes, three rounds of 20 seconds: eight minutes.
- **PICK MODE** plays one mode for 90 seconds.
- **The clock starts when you shoot the ball in the middle**, so you begin when you are ready. Then there are only the balls, the name of the mode and a time bar.
- **To leave**, turn around and shoot the big **EXIT** behind you. The first shot stops the mode and shows how you were doing; the second one takes you to the menu. A mode you cut short never counts for a record.

## The eight modes

| Mode | What you do | What counts for the record |
|---|---|---|
| **GRID** | Three big balls on a grid. Hit one and another one appears. Pure speed. | Time per ball |
| **SIX** | Six small balls on a wall. Hit one and another one appears. Precision. | Time per ball |
| **MICRO** | One ball, very close to the last one. Small corrections. | Time per ball |
| **REFLEX** | The ball shows for about a second. Shoot it before it disappears. | Balls hit, then reaction time |
| **MOTION** | One ball that crosses from side to side. One shot. | Time per ball |
| **TRACKING** | The ball strafes like a player and moves closer and further. Hold fire and stay on it. | Time on target |
| **SPRAY** | Three balls, several bullets each, then transfer. | Balls per minute |
| **STRAFE** | Move towards the ball, stop, shoot. Shots on the move do not count. | Balls per minute |

![The PICK MODE page with the eight modes](/images/propovcs2-lab-modes.png)

Recoil is real and there is no reloading. TRACKING is the exception: the gun fires no bullets there, so nothing moves your aim, and what counts is keeping the crosshair on the ball with the fire button held.

## Five levels

Every level puts the balls further away and makes them faster, with wider angles and less time. You start on level 3, with BALL 4, and the map remembers your choice.

| Level | Distance | REFLEX window | MOTION speed | TRACKING speed | SPRAY |
|---|---|---|---|---|---|
| **1** | 6.5 m | 1.6 s | 120 u/s | 150 u/s | 3 bullets, still |
| **2** | 8.6 m | 1.2 s | 160 u/s | 200 u/s | 4 bullets, still |
| **3** | 10.7 m | 1.0 s | 200 u/s | 250 u/s | 5 bullets, moving |
| **4** | 12.6 m | 0.8 s | 250 u/s | 310 u/s | 5 bullets, faster |
| **5** | 14.4 m | 0.6 s | 300 u/s | 380 u/s | 6 bullets, fastest |

TRACKING moves a little closer and further around that distance. For reference, a player with an AK-47 runs at 215 u/s.

## Targets measured, not guessed

The size of the balls is a setting of its own, BALL 1 to 8, and it does not change with the level. Two of the sizes come from the game itself:

- **BALL 6 is a real head:** the radius of the head hitbox in CS2's own player model, 4.3 units.
- **BALL 3 is a real chest:** it covers the same area as the chest capsule.
- **Each size is 20% smaller than the one before.** In GRID they are twice as big.

The distance is real too. The balls are really that far away, with no trick on the size. In GRID, SIX and MICRO they are always still, so a higher level makes them look smaller only because they are further away.

Real guns also have spread. A standing AK misses about half of its perfect shots at 30 m, and a record should not depend on that luck. So in GRID, SIX, MICRO, MOTION and STRAFE a record needs 85% of good shots, and a shot is good if your crosshair *or* the bullet was on the ball. ACCURACY only counts bullets, so a record can show less than 85%. For pure aim, **SPREAD OFF** removes the spread.

## Hitting a ball that moves

This was the hardest part to get right. When you fire, the server compares the path of the bullet with the ball. For players, CS2 rewinds the target to where you saw it when you fired. It does not do that for other objects, so a moving ball would be checked where it is when the bullet arrives, not where you saw it.

How large is that gap? With the crosshair moving, the bullet goes out 60 to 80 ms behind where the player was aiming. At 200 u/s, 62 ms is 12 units: more than the radius of BALL 2. Without a correction, a perfect shot at a moving ball would miss.

So the map does the rewind itself. It measures the delay on every shot fired with the crosshair moving, takes the median of the last nine, and checks each moving ball where it was then, and one tick earlier for the delay of the image. The same measurement made REFLEX fairer: since version 0.4.0 it no longer counts the delay of the bullet, so the reaction it shows is about 60 ms lower and closer to the real one.

The tests, fired from the console with the Glock, no spread and recoil on:

| Test | Result |
|---|---|
| Still ball at 393.7 u, radius 4.3, aim from 0 to 2 radii | 47 of the first 50 automatic shots as predicted |
| Moving ball at 215 u/s, image against server (16 frames) | median 9 ms, maximum 15 ms |
| Delay of the bullet when turning with `setang` (63 shots) | median 62.5 ms |

Of the other three shots in the first test, one was aimed at 1.1 radii and the bullet still passed inside, and two coincide with a client stall. What is not measured yet matters just as much: shots by a person at a moving ball, since every shot above was fired from the console, and play on a remote server with latency.

## X1 … X10

Hits in a row take you up from **X1** to **X2**, **X3**, **X5**, **X7** and **X10**: three hits for each of the first two steps and five for each of the rest, so X10 comes at 21. A miss takes you back to X1, and so does a ball you let go in REFLEX. In SPRAY, each stray bullet takes you down one step.

![Going up to X10 in GRID: the label shows next to the ball you hit](/images/propovcs2-lab-streak.png)

The label is small and plain, and it stands out only when you go up. Each ball you break lands with the thud of the CS2 kill card. In WARM UP the streak counts: every point above X1 adds 10% to what that ball is worth, so X10 is +90%. The record of each single mode does not change, and the X2 icon turns off the labels and the sounds without touching the score.

## What you learn after each mode

After a single mode you get two figures, your record and a few details: time per ball to the left and to the right, how many misses overshoot or land behind a moving ball, and balls hit with the first shot. TRACKING gives the average error in degrees and the time it takes you to get back on the ball when it turns.

![A mode cut short: the figures above the big EXIT behind you](/images/propovcs2-lab-exit.png)

After WARM UP you get a score, the points of each mode, your weakest one and your top 5. Before the streak, a very fast and accurate round scores about 1000. It is the map's own scale, not a comparison with other players: CS2 maps cannot go online, so the top 5 is only yours.

![End of WARM UP: the score, the points of each mode, the weakest one and the top 5](/images/propovcs2-lab-warmup.png)

The figures in these screenshots come from automated runs: nobody reacts that fast in REFLEX.

## Settings that stay out of the way

Four small buttons sit under the two big ones, and the map remembers them:

- **LEVEL 1 to 5** and **BALL 1 to 8**, with a dot that changes the colour of the balls: there are five.
- **SPREAD ON / OFF**: real weapon spread, or none.
- **GUN**: twelve guns from both teams. You start with the USP-S.

Above the logo there are icons to reset every setting, hide the CS2 HUD, mute the game while you are in the map and switch between three looks: NIGHT, DAY and FLUX. FLUX is a warm paper tone for long sessions: in every colour, blue stays below a fifth of the red, and a test checks it.

There is a separate record for each mode, gun, level, ball and spread setting. If you change the gun or the spread halfway, that run does not count.

## A map made from code

Hammer was not needed: the room, the models, the sounds and the HUD are all generated by code. The rules of each mode are plain JavaScript and only one file talks to CS2, so everything else is tested outside the game with Node's test runner: 477 tests in version 1.0.0. One command generates, copies and compiles the map, and the times, levels, distances, speeds and sizes all come from a single config file.

That is what made the tuning possible. A change to a level, a size or a rule is one number in one place and a test run of a couple of seconds, long before anyone loads the map.

## What it does not do

- **No bots, no ranking, no multiplayer.** It is a warm-up for one person.
- **No telemetry.** Nobody sees your scores. CS2 saves your records and settings on your PC and in your Steam Cloud, so they are still there if you reinstall.
- **No pop-ups.** The brand is on the wall and it stays out of the area where the balls appear.

Known limits: the hit detection has been measured on a local game, not on a remote server with latency; the levels are tuned with numbers and automated runs, and feedback from real warm-ups is what will adjust them; and shotguns are not supported, because only the first pellet of each shot counts.

## Play it

1. Open [PROPOVCS2 LAB on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) and press **Subscribe**.
2. In CS2, go to **Play → Workshop Maps** and choose **PROPOVCS2 LAB**.
3. Shoot **WARM UP**, then the ball in the middle.

It is free, there is nothing else to install and Steam keeps it up to date. It is a normal map made with Valve's official tools: it does not modify the game or run alongside it, and it does not touch your crosshair, sensitivity or resolution. If a mode or a level feels wrong, say so in the Workshop comments: that feedback is what tunes the next version.

The map is inspired by the classic aim maps of CS:GO, Yprac above all, and no code, materials or exercise names come from them. More mods are on the way, and they will all be listed in [Mods](/en/mods/). Counter-Strike and Steam are trademarks of Valve Corporation, and this project is not affiliated with Valve.

{{< /lang-panel >}}

{{< lang-panel es >}}
[PROPOVCS2 LAB](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) es un mapa gratuito de calentamiento de puntería para Counter-Strike 2, ya disponible en la workshop de Steam. Una sala redonda, ocho modos con pelotas, cinco niveles y objetivos medidos sobre los hitbox reales. Disparas a un botón y ya estás entrenando. Es parte de [propovcs2.com](https://propovcs2.com/), la web con los ajustes, las miras y los POV de los pros.

El código es privado, así que esta entrada es la visita guiada: cómo se juega, qué entrena cada modo y las medidas que hay detrás de los números.

![La pantalla de inicio dentro de CS2: WARM UP y PICK MODE, con los ajustes de nivel, pelota, dispersión y arma debajo](/images/propovcs2-lab-night.png)

## Ocho minutos, un botón

Todo son botones a los que se dispara. No hay cursor ni hay que caminar a ningún sitio.

- **WARM UP** salta por los ocho modos en rondas de 20 segundos, tres veces, y sube un nivel en cada vuelta, desde tu nivel hasta el 5. Ocho modos, tres vueltas de 20 segundos: ocho minutos.
- **PICK MODE** juega un solo modo durante 90 segundos.
- **El tiempo empieza al disparar a la bola del centro**, así que arrancas cuando quieras. Después, solo las pelotas, el nombre del modo y la barra de tiempo.
- **Para salir,** gira y dispara al **EXIT** grande que tienes a la espalda. El primer disparo corta el modo y te enseña cómo ibas; el segundo te lleva al menú. Un modo cortado nunca cuenta para el récord.

## Los ocho modos

| Modo | Qué haces | Qué cuenta para el récord |
|---|---|---|
| **GRID** | Tres pelotas grandes en una cuadrícula. Aciertas una y sale otra. Pura velocidad. | Tiempo por pelota |
| **SIX** | Seis pelotas pequeñas en una pared. Aciertas una y sale otra. Precisión. | Tiempo por pelota |
| **MICRO** | Una pelota muy cerca de la anterior. Correcciones pequeñas. | Tiempo por pelota |
| **REFLEX** | La pelota se ve alrededor de un segundo. Dispara antes de que desaparezca. | Pelotas acertadas y, si empatas, la reacción |
| **MOTION** | Una pelota que cruza de lado a lado. Un solo tiro. | Tiempo por pelota |
| **TRACKING** | La pelota se mueve como un jugador, y se acerca y se aleja. Mantén el disparo y no la sueltes. | Tiempo encima |
| **SPRAY** | Tres pelotas, varias balas en cada una y cambio. | Pelotas por minuto |
| **STRAFE** | Muévete hacia la pelota, para y dispara. En movimiento no cuenta. | Pelotas por minuto |

![La página PICK MODE con los ocho modos](/images/propovcs2-lab-modes.png)

El retroceso es real y no hay recargas. TRACKING es la excepción: ahí el arma no gasta balas y nada te mueve la mira; lo que cuenta es tenerla encima de la pelota con el disparo pulsado.

## Cinco niveles

Cada nivel aleja las pelotas y las hace más rápidas, con más ángulo y menos tiempo. Se empieza en el 3, con BALL 4, y el mapa recuerda lo que elijas.

| Nivel | Distancia | Tiempo en REFLEX | Velocidad en MOTION | Velocidad en TRACKING | SPRAY |
|---|---|---|---|---|---|
| **1** | 6,5 m | 1,6 s | 120 u/s | 150 u/s | 3 balas, quietas |
| **2** | 8,6 m | 1,2 s | 160 u/s | 200 u/s | 4 balas, quietas |
| **3** | 10,7 m | 1,0 s | 200 u/s | 250 u/s | 5 balas, en movimiento |
| **4** | 12,6 m | 0,8 s | 250 u/s | 310 u/s | 5 balas, más rápidas |
| **5** | 14,4 m | 0,6 s | 300 u/s | 380 u/s | 6 balas, las más rápidas |

En TRACKING la pelota se acerca y se aleja un poco de esa distancia. Como referencia, un jugador con la AK-47 corre a 215 u/s.

## Objetivos medidos, no a ojo

El tamaño de las pelotas tiene su propio ajuste, de BALL 1 a BALL 8, y no cambia con el nivel. Dos de los tamaños salen del propio juego:

- **BALL 6 es una cabeza real:** el radio del hitbox de la cabeza en el modelo de jugador de CS2, 4,3 unidades.
- **BALL 3 es un pecho real:** cubre la misma superficie que la cápsula del pecho.
- **Cada tamaño es un 20 % más pequeño que el anterior.** En GRID son el doble de grandes.

La distancia también es real: las pelotas están de verdad así de lejos, sin ningún truco con el tamaño. En GRID, SIX y MICRO están siempre quietas, así que un nivel más alto solo las hace parecer más pequeñas porque están más lejos.

Las armas de verdad también tienen dispersión. Una AK parada falla más o menos la mitad de sus tiros perfectos a 30 m, y un récord no debería depender de esa suerte. Por eso, en GRID, SIX, MICRO, MOTION y STRAFE el récord pide un 85 % de tiros buenos, y un tiro es bueno si tu mira *o* la bala estaban sobre la pelota. ACCURACY solo cuenta balas, así que un récord puede mostrar menos de un 85 %. Para puntería pura, **SPREAD OFF** quita la dispersión.

## Acertar a una pelota que se mueve

Fue la parte más difícil de afinar. Cuando disparas, el servidor compara la trayectoria de la bala con la pelota. Con los jugadores, CS2 rebobina al objetivo hasta donde lo viste al disparar. Con el resto de objetos no lo hace, así que una pelota en movimiento se comprobaría donde está cuando llega la bala, no donde la viste.

¿Cuánto es esa diferencia? Con la mira en movimiento, la bala sale de 60 a 80 ms por detrás de donde apuntaba el jugador. A 200 u/s, 62 ms son 12 unidades: más que el radio de BALL 2. Sin corregirlo, un tiro perfecto a una pelota en movimiento fallaría.

Así que el rebobinado lo hace el mapa. Mide el retraso en cada disparo hecho con la mira en movimiento, usa la mediana de los nueve últimos y comprueba cada pelota en movimiento donde estaba entonces, y también un tick antes, por el retraso de la imagen. La misma medida hizo REFLEX más justo: desde la versión 0.4.0 ya no cuenta el retraso de la bala, así que la reacción que muestra es unos 60 ms más baja y más cercana a la real.

Las pruebas, por consola, con la Glock, sin dispersión y con el retroceso activo:

| Prueba | Resultado |
|---|---|
| Pelota quieta a 393,7 u, radio 4,3, apuntando de 0 a 2 radios | 47 de los 50 primeros tiros automáticos según lo previsto |
| Pelota móvil a 215 u/s, imagen frente a servidor (16 fotos) | mediana de 9 ms, máximo de 15 ms |
| Retraso de la bala girando con `setang` (63 tiros) | mediana de 62,5 ms |

De los otros tres tiros de la primera prueba, uno se apuntó a 1,1 radios y la bala aun así pasó por dentro, y dos coinciden con una parada del cliente. Lo que todavía no está medido importa igual: los tiros de una persona a una pelota en movimiento, porque todos los de arriba se dispararon por consola, y jugar en un servidor remoto con latencia.

## X1 … X10

Con aciertos seguidos subes de **X1** a **X2**, **X3**, **X5**, **X7** y **X10**: tres aciertos para cada uno de los dos primeros escalones y cinco para cada uno de los demás, así que X10 llega con 21. Un fallo te devuelve a X1, y también una pelota que dejas escapar en REFLEX. En SPRAY, cada bala suelta te baja un escalón.

![Subida a X10 jugando a GRID: el rótulo sale junto a la pelota acertada](/images/propovcs2-lab-streak.png)

El rótulo es pequeño y discreto, y solo se remarca al subir. Cada bola que rompes suena con el golpe de la carta de baja de CS2. En WARM UP la racha cuenta: cada punto por encima de X1 suma un 10 % a lo que vale esa pelota, así que X10 es un +90 %. El récord de cada modo suelto no cambia, y el icono X2 quita los rótulos y los sonidos sin tocar la puntuación.

## Lo que aprendes tras cada modo

Tras un modo suelto ves dos cifras, tu récord y algunos detalles: el tiempo por pelota hacia la izquierda y hacia la derecha, cuántos fallos se pasan de largo o van por detrás de una pelota en movimiento y cuántas pelotas aciertas al primer tiro. TRACKING da el error medio en grados y lo que tardas en volver a la pelota cuando gira.

![Un modo cortado: los datos encima del EXIT grande de la espalda](/images/propovcs2-lab-exit.png)

Tras WARM UP ves la puntuación, los puntos de cada modo, el más flojo y tus cinco mejores. Sin contar la racha, una ronda muy rápida y precisa da unos 1000 puntos. Es una escala propia del mapa, no una comparación con otros jugadores: los mapas de CS2 no pueden conectarse a internet, así que el top 5 es solo tuyo.

![Final de WARM UP: la puntuación, los puntos de cada modo, el más flojo y los cinco mejores](/images/propovcs2-lab-warmup.png)

Las cifras de estas capturas son de partidas automáticas: nadie reacciona tan rápido en REFLEX.

## Ajustes que no estorban

Hay cuatro botones pequeños debajo de los dos grandes, y el mapa los recuerda:

- **LEVEL 1 a 5** y **BALL 1 a 8**, con un punto que cambia el color de las pelotas: hay cinco.
- **SPREAD ON / OFF**: la dispersión real del arma, o ninguna.
- **GUN**: doce armas de los dos equipos. Se empieza con la USP-S.

Encima del logo hay iconos para volver a los ajustes de fábrica, esconder el HUD de CS2, silenciar el juego mientras estás en el mapa y cambiar entre tres aspectos: NIGHT, DAY y FLUX. FLUX es un tono cálido de papel para sesiones largas: en todos sus colores, el azul se queda por debajo de una quinta parte del rojo, y un test lo comprueba.

Hay un récord distinto para cada modo, arma, nivel, pelota y dispersión. Si cambias el arma o la dispersión a mitad, esa partida no cuenta.

## Un mapa hecho con código

No hizo falta Hammer: la sala, los modelos, los sonidos y el HUD salen de código. Las reglas de cada modo son JavaScript normal y solo un archivo habla con CS2, así que todo lo demás se prueba fuera del juego con el test runner de Node: 477 tests en la versión 1.0.0. Un solo comando genera, copia y compila el mapa, y los tiempos, niveles, distancias, velocidades y tamaños salen de un único archivo de configuración.

Eso es lo que permitió afinarlo. Cambiar un nivel, un tamaño o una regla es tocar un número en un solo sitio y pasar unos tests que tardan un par de segundos, mucho antes de que nadie cargue el mapa.

## Lo que no hace

- **Ni bots, ni ranking, ni multijugador.** Es un calentamiento para una persona.
- **Sin telemetría.** Nadie ve tus puntuaciones. CS2 guarda tus récords y ajustes en tu PC y en tu Steam Cloud, así que siguen ahí si reinstalas.
- **Sin ventanas emergentes.** La marca está en la pared, fuera de la zona donde salen las pelotas.

Límites conocidos: la detección de impactos se ha medido en una partida local, no en un servidor remoto con latencia; los niveles están ajustados con números y partidas automáticas, y se afinarán con lo que cuente la gente que caliente con él; y las escopetas no están contempladas, porque solo cuenta el primer perdigón de cada tiro.

## Jugarlo

1. Abre [PROPOVCS2 LAB en la workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) y pulsa **Suscribirse**.
2. En CS2, ve a **Jugar → Mapas de la Workshop** y elige **PROPOVCS2 LAB**.
3. Dispara a **WARM UP** y después a la bola del centro.

Es gratis, no hay que instalar nada más y Steam lo mantiene al día. Es un mapa normal, hecho con las herramientas oficiales de Valve: no modifica el juego ni se ejecuta a su lado, y no toca tu mira, tu sensibilidad ni tu resolución. Si un modo o un nivel se hace raro, dilo en los comentarios de la workshop: eso es lo que afina la siguiente versión.

El mapa está inspirado en los mapas de puntería clásicos de CS:GO, sobre todo en Yprac, y no usa código, materiales ni nombres de ejercicios suyos. Hay más mods en camino, y todos estarán en [Mods](/mods/). Counter-Strike y Steam son marcas de Valve Corporation, y este proyecto no está afiliado a Valve.

{{< /lang-panel >}}
