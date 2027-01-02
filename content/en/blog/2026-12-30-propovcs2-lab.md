---
title: "PROPOVCS2 LAB: an aim map for CS2, built on the real hitboxes"
title_es: "PROPOVCS2 LAB: un mapa de puntería para CS2, sobre los hitbox reales"
date: 2026-12-30T01:00:00+01:00
draft: false
lang: en
locale: en_US
description: "A free aim map for Counter-Strike 2 on the Steam Workshop: twelve modes, two of them for the AWP, a warm-up of under three minutes, an estimate of your FACEIT level and hit detection that rewinds the moving balls."
description_es: "Un mapa gratuito de puntería para Counter-Strike 2 en la workshop de Steam: doce modos, dos de ellos para la AWP, un calentamiento de menos de tres minutos, una estimación de tu nivel de FACEIT y una detección de impactos que rebobina las pelotas en movimiento."
summary: "PROPOVCS2 LAB is on the Steam Workshop: twelve modes, from flicks to the AWP, a warm-up of under three minutes, an estimate of your FACEIT level and a map that rewinds its moving balls the way CS2 rewinds players."
summary_es: "PROPOVCS2 LAB está en la workshop de Steam: doce modos, de los tiros rápidos a la AWP, un calentamiento de menos de tres minutos, una estimación de tu nivel de FACEIT y un mapa que rebobina sus pelotas en movimiento como CS2 rebobina a los jugadores."
readTime: 9
tags: [cs2, counter-strike, mods, steam-workshop, javascript, aim-training]
slug: "propovcs2-lab"
images: ["/images/propovcs2-lab-menu.jpg"]
---

{{< lang-panel en >}}
**Twelve modes. One room. Warm up, lock in.** [PROPOVCS2 LAB](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) is a free aim map for Counter-Strike 2, on the Steam Workshop: flicks, tracking, sprays, peeks and the AWP, in one round room. You shoot one button and you are already training. It is part of [propovcs2.com](https://propovcs2.com/), the site with the settings, crosshairs and POVs of the pros.

The code is private, so this post is the tour: how it plays, what each mode trains and the measurements behind the numbers. It is up to date with version 1.2.1, of January 2, 2027, and there is more on [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/propovcs2-lab).

{{< clip src="propovcs2-lab" poster="propovcs2-lab-menu.jpg" label="The twelve modes of PROPOVCS2 LAB, one after another, from GRID to AWP HOLD. 22 seconds, no sound" >}}

## Two buttons

Everything is a button you shoot. There is no cursor and nowhere to walk.

- **WARM UP** goes through eight modes, 20 seconds each, on your level: under three minutes before your match. If you want more, shoot **REPEAT**.
- **PICK MODE** plays one mode for 90 seconds.
- **The clock starts when you shoot the ball in the middle**, so you begin when you are ready. In WARM UP every mode waits for that first shot: there are no countdowns. Then there are only the balls, the name of the mode and a time bar.
- **To leave**, turn around and shoot the big **EXIT** behind you. The first shot stops the mode and shows how you were doing; the second one takes you to the menu. A mode you cut short never counts for a record.

## The twelve modes

| Mode | What you do | What counts for the record |
|---|---|---|
| **GRID** | Three big balls on a grid. Hit one and another one appears. Pure speed. | Time per ball |
| **SIX** | Six tiny balls on the same grid. Precision. | Time per ball |
| **MICRO** | One ball, very close to the last one. Small corrections. | Time per ball |
| **REFLEX** | The ball shows for about a second. Shoot it before it disappears, then go back to the one in the middle. | Balls hit, then reaction time |
| **SPIDER** | Break the ball in the middle, flick to another one in any direction and come back. | Time per ball |
| **MOTION** | One ball that crosses from side to side. One shot. | Time per ball |
| **TRACKING** | The ball strafes like a player and moves closer and further. Hold fire and stay on it. | Time on target |
| **SPRAY** | Three balls, several bullets each, then transfer. | Balls per minute |
| **STRAFE** | Move towards the ball, stop, shoot. Shots on the move do not count. | Balls per minute |
| **PEEK** | A cover in front of you. Peek right, stop, shoot and hide. Then left. | Balls per minute |
| **AWP FLICK** | Aim at the dot. A ball appears to one side: flick, one shot, back to the dot. | Balls per minute |
| **AWP HOLD** | Hold the gap between two corners. One shot. | Balls hit, then reaction time |

![The PICK MODE page with the twelve modes](/images/propovcs2-lab-modes.jpg)

Recoil is real and there is no reloading. TRACKING is the exception: the gun fires no bullets there, so nothing moves your aim, and what counts is keeping the crosshair on the ball with the fire button held.

![PEEK: out on one side of the cover, with the ball in sight](/images/propovcs2-lab-peek.jpg)

You play with your own gun, except where it makes no sense. SPRAY and TRACKING lend you an AK-47 if yours is not automatic, and the two AWP modes lend you an AWP. You get your gun back when the mode ends.

## For AWPers

With an AWP or an SSG 08 in your hands, WARM UP changes: MICRO, AWP FLICK, MOTION, AWP HOLD, STRAFE and PEEK, in just over two minutes.

![AWP HOLD through the scope: a ball crosses the gap between two corners](/images/propovcs2-lab-awp-hold.jpg)

**AWP HOLD moves like a player.** The ball swings at up to 250 u/s, jumps 57 units and crouches 18, as in CS2. Sometimes it feints first: half a ball that shows up and hides. Shoot at that, and the real one catches you on the bolt.

**The next ball waits for the bolt too.** It never appears while the gun cannot fire, and it always fits inside the first zoom.

![AWP FLICK: the dot in the middle and the ball to one side](/images/propovcs2-lab-awp-flick.jpg)

## Five levels

Every level puts the balls further away and makes them faster, with wider angles and less time. You start on level 3, with BALL 4, and the map remembers your choice.

| Level | Distance | REFLEX window | MOTION speed | TRACKING speed | SPRAY |
|---|---|---|---|---|---|
| **1** | 6.5 m | 1.6 s | 120 u/s | 150 u/s | 3 bullets, still |
| **2** | 8.6 m | 1.2 s | 160 u/s | 200 u/s | 4 bullets, still |
| **3** | 10.7 m | 1.0 s | 200 u/s | 250 u/s | 5 bullets, moving |
| **4** | 12.6 m | 0.8 s | 250 u/s | 310 u/s | 5 bullets, faster |
| **5** | 14.4 m | 0.6 s | 300 u/s | 380 u/s | 6 bullets, fastest |

In the AWP modes the level is the time you have: from 1.6 to 0.75 seconds in AWP FLICK, and from 1 to 0.48 in AWP HOLD. TRACKING moves a little closer and further around its distance. In STRAFE and PEEK the balls stay at 12.2 m on levels 4 and 5, so that they never leave the room. For reference, a player with an AK-47 runs at 215 u/s.

## Targets measured, not guessed

The size of the balls is a setting of its own, BALL 1 to 8, and it does not change with the level. Where it comes from depends on the mode:

- **The drills you know, at their size.** On level 3 with BALL 4, GRID, SIX, MICRO, REFLEX, SPIDER, MOTION and TRACKING have the ball size and the distances of the classic drills they come from, measured one by one.
- **Real hitboxes in the other five.** BALL 6 is a real head: the radius of the head hitbox in CS2's own player model, 4.3 units. BALL 3 covers the same area as the chest capsule.
- **Each size is 20% smaller than the one before.**

The distance is real too. The balls are really that far away, with no trick on the size. In GRID, SIX, MICRO and SPIDER they are always still, so a higher level makes them look smaller only because they are further away.

Real guns also have spread. A standing AK misses about half of its perfect shots at 30 m, and a record should not depend on that luck. So in GRID, SIX, MICRO, SPIDER, MOTION, STRAFE and PEEK a record needs 85% of good shots, and a shot is good if your crosshair *or* the bullet was on the ball. ACCURACY only counts bullets, so a record can show less than 85%. For pure aim, turn **SPREAD** off in SETTINGS.

## Hitting a ball that moves

This was the hardest part to get right. When you fire, the server compares the path of the bullet with the ball. For players, CS2 rewinds the target to where you saw it when you fired. It does not do that for other objects, so a moving ball would be checked where it is when the bullet arrives, not where you saw it.

How large is that gap? With the crosshair moving, the bullet goes out 60 to 80 ms behind where the player was aiming. At 200 u/s, 62 ms is 12 units: almost three times the radius of a real head. Without a correction, a perfect shot at the center of a moving head would miss.

So the map does the rewind itself. It measures the delay on every shot fired with the crosshair moving, takes the median of the last nine, and checks each moving ball where it was then, and one tick earlier for the delay of the image. REFLEX uses the same measurement to leave the delay of the bullet out of your reaction time.

The tests, fired from the console with the Glock, no spread and recoil on:

| Test | Result |
|---|---|
| Still ball at 393.7 u, radius 4.3, aim from 0 to 2 radii | 47 of the first 50 automatic shots as predicted |
| Moving ball at 215 u/s, image against server (16 frames) | median 9 ms, maximum 15 ms |
| Delay of the bullet when turning with `setang` (63 shots) | median 62.5 ms |

Of the other three shots in the first test, one was aimed at 1.1 radii and the bullet still passed inside, and two coincide with a client stall. What is not measured yet matters just as much: shots by a person at a moving ball, since every shot above was fired from the console, and play on a remote server with latency.

## X1 … X10 {#x1-to-x10}

Hits in a row take you up from **X1** to **X2**, **X3**, **X5**, **X7** and **X10**: three hits for each of the first two steps and five for each of the rest, so X10 comes at 21. A miss takes you back to X1, and so does a ball you let go in REFLEX, AWP FLICK or AWP HOLD. In SPRAY, each stray bullet takes you down one step.

The label is small and plain, and it stands out only when you go up. Each ball you break sounds like a short, low tap on wood, always the same and with nothing sharp in it, because you will hear it thousands of times. Each step up adds the thud of the CS2 kill card.

In WARM UP the streak counts: every point above X1 adds 10% to what that ball is worth, so X10 is +90%. The record of each single mode does not change. Turning **COMBO** off removes the labels and the extra sound without touching the score.

## What you learn after each mode

After a single mode you get two figures, your record and a few details that depend on the mode: time per ball to the left and to the right, how many misses overshoot or land behind a moving ball, how long the ball could see you in PEEK, or the time it takes you to get back on the ball in TRACKING.

![A mode cut short: the figures above the big EXIT behind you](/images/propovcs2-lab-exit.png)

After WARM UP you get a score, the points of each mode, your weakest one and your top 5. Before the streak, a very fast and accurate round scores about 1000. It is the map's own scale, and those records are yours: nobody else sees them.

![End of WARM UP: the score, the estimated FACEIT level, the points of each mode, the weakest one and the top 5](/images/propovcs2-lab-warmup.jpg)

The figures in these screenshots come from automated runs: nobody reacts that fast in REFLEX.

## Your FACEIT level, roughly

After a full WARM UP, the map tells you which FACEIT level matches the speed of your aim. It takes GRID and SIX, works out how long an average player needs for those same balls, and looks up your place among the players of each level. Your LEVEL and your BALL do not change it.

**It is an estimate of your aim, not of your level.** Your real level also depends on positioning, utility, your team and your hours. Use it to see if you are getting faster. The level data is by [Leetify](https://leetify.com), and the map is not affiliated with FACEIT or Leetify.

**STATS**, on the start screen, keeps the average of your last five WARM UPs and your best in each mode, how many you have played, your hours and how that level changes over time.

![The STATS page: last five and best for each mode, the estimated FACEIT level with its chart, and the WARM UPs and hours played](/images/propovcs2-lab-stats.png)

## Settings that stay out of the way

The start screen only has what you change often: **LEVEL**, **BALL**, **GUN**, with twelve guns from both teams, and **STATS**. You start with the USP-S. The gear at the top right opens the rest:

- **THEME:** NIGHT, DAY or FLUX. FLUX is a warm paper tone for long sessions: in every color, blue stays below a fifth of the red, and a test checks it.
- **BALL:** round or square, in five colors. A square covers the same area, so it is no easier.
- **SHUFFLE WARM UP:** the same modes in a different order every time.
- **HIT FLASH, SPREAD, COMBO, HUD and SOUND:** each one on or off.

![The SETTINGS page: theme, ball, shuffle, hit flash, spread, combo, HUD and sound](/images/propovcs2-lab-settings.jpg)

There is a separate record for each mode, gun, level, ball and spread setting. If you change the gun or the spread halfway, that run does not count.

## A map made from code

Hammer was not needed: the room, the models, the sounds and the HUD are all generated by code. The rules of each mode are plain JavaScript and only one file talks to CS2, so everything else is tested outside the game with Node's test runner: 660 tests in version 1.2.1. One command generates, copies and compiles the map, and the times, levels, distances, speeds and sizes all come from a single config file.

That is what made the tuning possible. A change to a level, a size or a rule is one number in one place and a test run of a couple of seconds, long before anyone loads the map.

## What it does not do

- **No bots, no multiplayer, no accounts.** It is you and the next ball.
- **No telemetry.** Nobody sees your scores. CS2 saves your records and settings on your PC and in your Steam Cloud, so they are still there if you reinstall.
- **No pop-ups.** The brand is on the wall and it stays out of the area where the balls appear.
- **No LADDER MODE.** The endless mode of version 1.1.0 and its codes are gone since 1.2.0, to put all the work into the training modes.

Known limits: the hit detection has been measured on a local game, not on a remote server with latency; the levels are tuned with numbers and automated runs, and feedback from real warm-ups is what will adjust them; and shotguns are not supported, because only the first pellet of each shot counts.

## Play it

1. Open [PROPOVCS2 LAB on the Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) and press **Subscribe**.
2. In CS2, go to **Play → Workshop Maps** and choose **PROPOVCS2 LAB**.
3. Shoot **WARM UP**, then the ball in the middle.

It is free, there is nothing else to install and Steam keeps it up to date. It is a normal map made with Valve's official tools: it does not modify the game or run alongside it, and it does not touch your crosshair, sensitivity or resolution. If a mode or a level feels wrong, say so in the Workshop comments or [on GitHub](https://github.com/jparedesDS/game-mods/issues): that feedback is what tunes the next version.

The map is inspired by the classic aim maps of CS:GO, Yprac above all, and no code, materials or exercise names come from them. The other maps are in [Mods](/en/mods/). Counter-Strike and Steam are trademarks of Valve Corporation, and this project is not affiliated with Valve.

{{< /lang-panel >}}

{{< lang-panel es >}}
**Doce modos. Una sala. Calienta y a jugar.** [PROPOVCS2 LAB](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) es un mapa gratuito de puntería para Counter-Strike 2, en la workshop de Steam: tiros rápidos, seguimiento, ráfagas, asomadas y AWP, en una sala redonda. Disparas a un botón y ya estás entrenando. Es parte de [propovcs2.com](https://propovcs2.com/), la web con los ajustes, las miras y los POV de los pros.

El código es privado, así que esta entrada es la visita guiada: cómo se juega, qué entrena cada modo y las medidas que hay detrás de los números. Está al día con la versión 1.2.1, del 2 de enero de 2027, y hay más en [GitHub](https://github.com/jparedesDS/game-mods/tree/main/counter-strike-2/propovcs2-lab).

{{< clip src="propovcs2-lab" poster="propovcs2-lab-menu.jpg" label="Los doce modos de PROPOVCS2 LAB, uno tras otro, de GRID a AWP HOLD. 22 segundos, sin sonido" >}}

## Dos botones

Todo son botones a los que se dispara. No hay cursor ni hay que caminar a ningún sitio.

- **WARM UP** pasa por ocho modos, 20 segundos cada uno, en tu nivel: menos de tres minutos antes de la partida. Si quieres más, dispara a **REPEAT**.
- **PICK MODE** juega un solo modo durante 90 segundos.
- **El tiempo empieza al disparar a la bola del centro**, así que arrancas cuando quieras. En WARM UP cada modo espera a ese primer tiro: no hay cuentas atrás. Después, solo las pelotas, el nombre del modo y la barra de tiempo.
- **Para salir,** gira y dispara al **EXIT** grande que tienes a la espalda. El primer disparo corta el modo y te enseña cómo ibas; el segundo te lleva al menú. Un modo cortado nunca cuenta para el récord.

## Los doce modos

| Modo | Qué haces | Qué cuenta para el récord |
|---|---|---|
| **GRID** | Tres pelotas grandes en una cuadrícula. Aciertas una y sale otra. Pura velocidad. | Tiempo por pelota |
| **SIX** | Seis pelotas diminutas en la misma cuadrícula. Precisión. | Tiempo por pelota |
| **MICRO** | Una pelota muy cerca de la anterior. Correcciones pequeñas. | Tiempo por pelota |
| **REFLEX** | La pelota se ve alrededor de un segundo. Dispara antes de que desaparezca y vuelve a la del centro. | Pelotas acertadas y, si empatas, la reacción |
| **SPIDER** | Rompe la pelota del centro, salta a otra en cualquier dirección y vuelve. | Tiempo por pelota |
| **MOTION** | Una pelota que cruza de lado a lado. Un solo tiro. | Tiempo por pelota |
| **TRACKING** | La pelota se mueve como un jugador, y se acerca y se aleja. Mantén el disparo y no la sueltes. | Tiempo encima |
| **SPRAY** | Tres pelotas, varias balas en cada una y cambio. | Pelotas por minuto |
| **STRAFE** | Muévete hacia la pelota, para y dispara. En movimiento no cuenta. | Pelotas por minuto |
| **PEEK** | Una cobertura delante. Asómate por la derecha, para, dispara y escóndete. Luego, por la izquierda. | Pelotas por minuto |
| **AWP FLICK** | Apunta al punto. Sale una pelota a un lado: un tiro rápido y de vuelta al punto. | Pelotas por minuto |
| **AWP HOLD** | Aguanta el hueco entre dos esquinas. Un solo tiro. | Pelotas acertadas y, si empatas, la reacción |

![La página PICK MODE con los doce modos](/images/propovcs2-lab-modes.jpg)

El retroceso es real y no hay recargas. TRACKING es la excepción: ahí el arma no gasta balas y nada te mueve la mira; lo que cuenta es tenerla encima de la pelota con el disparo pulsado.

![PEEK: asomado a un lado de la cobertura, con la pelota a la vista](/images/propovcs2-lab-peek.jpg)

Juegas con tu arma, salvo donde no tiene sentido. SPRAY y TRACKING te prestan una AK-47 si la tuya no es automática, y los dos modos de AWP te prestan una AWP. Al acabar el modo recuperas la tuya.

## Para quien juega con la AWP

Con una AWP o una SSG 08 en la mano, WARM UP cambia: MICRO, AWP FLICK, MOTION, AWP HOLD, STRAFE y PEEK, en poco más de dos minutos.

![AWP HOLD por la mira telescópica: una pelota cruza el hueco entre dos esquinas](/images/propovcs2-lab-awp-hold.jpg)

**AWP HOLD se mueve como un jugador.** La pelota sale a un máximo de 250 u/s, salta 57 unidades y se agacha 18, como en CS2. A veces amaga antes: media pelota que asoma y se esconde. Si disparas al amago, la de verdad te pilla con el cerrojo.

**La siguiente pelota también espera al cerrojo.** Nunca sale mientras el arma no puede disparar, y siempre cabe en el primer zoom.

![AWP FLICK: el punto del centro y la pelota a un lado](/images/propovcs2-lab-awp-flick.jpg)

## Cinco niveles

Cada nivel aleja las pelotas y las hace más rápidas, con más ángulo y menos tiempo. Se empieza en el 3, con BALL 4, y el mapa recuerda lo que elijas.

| Nivel | Distancia | Tiempo en REFLEX | Velocidad en MOTION | Velocidad en TRACKING | SPRAY |
|---|---|---|---|---|---|
| **1** | 6,5 m | 1,6 s | 120 u/s | 150 u/s | 3 balas, quietas |
| **2** | 8,6 m | 1,2 s | 160 u/s | 200 u/s | 4 balas, quietas |
| **3** | 10,7 m | 1,0 s | 200 u/s | 250 u/s | 5 balas, en movimiento |
| **4** | 12,6 m | 0,8 s | 250 u/s | 310 u/s | 5 balas, más rápidas |
| **5** | 14,4 m | 0,6 s | 300 u/s | 380 u/s | 6 balas, las más rápidas |

En los modos de AWP, el nivel es el tiempo que tienes: de 1,6 a 0,75 segundos en AWP FLICK, y de 1 a 0,48 en AWP HOLD. En TRACKING la pelota se acerca y se aleja un poco de su distancia. En STRAFE y PEEK las pelotas se quedan a 12,2 m en los niveles 4 y 5, para que no se salgan de la sala. Como referencia, un jugador con la AK-47 corre a 215 u/s.

## Objetivos medidos, no a ojo

El tamaño de las pelotas tiene su propio ajuste, de BALL 1 a BALL 8, y no cambia con el nivel. De dónde sale depende del modo:

- **Los ejercicios de siempre, a su tamaño.** En el nivel 3 con BALL 4, GRID, SIX, MICRO, REFLEX, SPIDER, MOTION y TRACKING tienen el tamaño y las distancias de los ejercicios clásicos de los que vienen, medidos uno a uno.
- **Hitbox reales en los otros cinco.** BALL 6 es una cabeza real: el radio del hitbox de la cabeza en el modelo de jugador de CS2, 4,3 unidades. BALL 3 cubre la misma superficie que la cápsula del pecho.
- **Cada tamaño es un 20 % más pequeño que el anterior.**

La distancia también es real: las pelotas están de verdad así de lejos, sin ningún truco con el tamaño. En GRID, SIX, MICRO y SPIDER están siempre quietas, así que un nivel más alto solo las hace parecer más pequeñas porque están más lejos.

Las armas de verdad también tienen dispersión. Una AK parada falla más o menos la mitad de sus tiros perfectos a 30 m, y un récord no debería depender de esa suerte. Por eso, en GRID, SIX, MICRO, SPIDER, MOTION, STRAFE y PEEK el récord pide un 85 % de tiros buenos, y un tiro es bueno si tu mira *o* la bala estaban sobre la pelota. ACCURACY solo cuenta balas, así que un récord puede mostrar menos de un 85 %. Para puntería pura, apaga **SPREAD** en SETTINGS.

## Acertar a una pelota que se mueve

Fue la parte más difícil de afinar. Cuando disparas, el servidor compara la trayectoria de la bala con la pelota. Con los jugadores, CS2 rebobina al objetivo hasta donde lo viste al disparar. Con el resto de objetos no lo hace, así que una pelota en movimiento se comprobaría donde está cuando llega la bala, no donde la viste.

¿Cuánto es esa diferencia? Con la mira en movimiento, la bala sale de 60 a 80 ms por detrás de donde apuntaba el jugador. A 200 u/s, 62 ms son 12 unidades: casi tres veces el radio de una cabeza real. Sin corregirlo, un tiro perfecto al centro de una cabeza en movimiento fallaría.

Así que el rebobinado lo hace el mapa. Mide el retraso en cada disparo hecho con la mira en movimiento, usa la mediana de los nueve últimos y comprueba cada pelota en movimiento donde estaba entonces, y también un tick antes, por el retraso de la imagen. REFLEX usa la misma medida para dejar el retraso de la bala fuera de tu tiempo de reacción.

Las pruebas, por consola, con la Glock, sin dispersión y con el retroceso activo:

| Prueba | Resultado |
|---|---|
| Pelota quieta a 393,7 u, radio 4,3, apuntando de 0 a 2 radios | 47 de los 50 primeros tiros automáticos según lo previsto |
| Pelota móvil a 215 u/s, imagen frente a servidor (16 fotos) | mediana de 9 ms, máximo de 15 ms |
| Retraso de la bala girando con `setang` (63 tiros) | mediana de 62,5 ms |

De los otros tres tiros de la primera prueba, uno se apuntó a 1,1 radios y la bala aun así pasó por dentro, y dos coinciden con una parada del cliente. Lo que todavía no está medido importa igual: los tiros de una persona a una pelota en movimiento, porque todos los de arriba se dispararon por consola, y jugar en un servidor remoto con latencia.

## X1 … X10 {#x1-a-x10}

Con aciertos seguidos subes de **X1** a **X2**, **X3**, **X5**, **X7** y **X10**: tres aciertos para cada uno de los dos primeros escalones y cinco para cada uno de los demás, así que X10 llega con 21. Un fallo te devuelve a X1, y también una pelota que dejas escapar en REFLEX, AWP FLICK o AWP HOLD. En SPRAY, cada bala suelta te baja un escalón.

El rótulo es pequeño y discreto, y solo se remarca al subir. Cada bola que rompes suena como un golpe corto y grave sobre madera, siempre igual y sin nada agudo, porque lo vas a oír miles de veces. Cada subida añade el golpe de la carta de baja de CS2.

En WARM UP la racha cuenta: cada punto por encima de X1 suma un 10 % a lo que vale esa pelota, así que X10 es un +90 %. El récord de cada modo suelto no cambia. Si apagas **COMBO**, desaparecen los rótulos y el sonido de las subidas, y la puntuación sigue igual.

## Lo que aprendes tras cada modo

Tras un modo suelto ves dos cifras, tu récord y algunos detalles que dependen del modo: el tiempo por pelota hacia la izquierda y hacia la derecha, cuántos fallos se pasan de largo o van por detrás de una pelota en movimiento, cuánto rato te ve la pelota en PEEK o lo que tardas en volver a ella en TRACKING.

![Un modo cortado: los datos encima del EXIT grande de la espalda](/images/propovcs2-lab-exit.png)

Tras WARM UP ves la puntuación, los puntos de cada modo, el más flojo y tus cinco mejores. Sin contar la racha, una ronda muy rápida y precisa da unos 1000 puntos. Es una escala propia del mapa, y esos récords son tuyos: nadie más los ve.

![Final de WARM UP: la puntuación, el nivel de FACEIT estimado, los puntos de cada modo, el más flojo y los cinco mejores](/images/propovcs2-lab-warmup.jpg)

Las cifras de estas capturas son de partidas automáticas: nadie reacciona tan rápido en REFLEX.

## Tu nivel de FACEIT, más o menos

Tras un WARM UP completo, el mapa te dice a qué nivel de FACEIT corresponde la velocidad de tu puntería. Toma GRID y SIX, calcula cuánto necesita un jugador medio para esas mismas pelotas y busca tu sitio entre los jugadores de cada nivel. Ni LEVEL ni BALL lo cambian.

**Es una estimación de tu puntería, no de tu nivel.** El de verdad también depende de la colocación, las granadas, el equipo y las horas. Úsalo para ver si vas más rápido. Los datos de los niveles son de [Leetify](https://leetify.com), y el mapa no está afiliado a FACEIT ni a Leetify.

**STATS**, en la pantalla de inicio, guarda la media de tus cinco últimos WARM UP y tu mejor marca en cada modo, cuántos llevas, tus horas y cómo cambia ese nivel con el tiempo.

![La página STATS: los cinco últimos y la mejor marca de cada modo, el nivel de FACEIT estimado con su gráfica y los WARM UP y las horas jugadas](/images/propovcs2-lab-stats.png)

## Ajustes que no estorban

En la pantalla de inicio está solo lo que se cambia a menudo: **LEVEL**, **BALL**, **GUN**, con doce armas de los dos equipos, y **STATS**. Se empieza con la USP-S. El engranaje de arriba a la derecha abre lo demás:

- **THEME:** NIGHT, DAY o FLUX. FLUX es un tono cálido de papel para sesiones largas: en todos sus colores, el azul se queda por debajo de una quinta parte del rojo, y un test lo comprueba.
- **BALL:** redonda o cuadrada, en cinco colores. La cuadrada ocupa la misma superficie, así que no es más fácil.
- **SHUFFLE WARM UP:** los mismos modos en otro orden cada vez.
- **HIT FLASH, SPREAD, COMBO, HUD y SOUND:** cada uno se enciende o se apaga.

![La página SETTINGS: tema, pelota, orden al azar, destello, dispersión, racha, HUD y sonido](/images/propovcs2-lab-settings.jpg)

Hay un récord distinto para cada modo, arma, nivel, pelota y dispersión. Si cambias el arma o la dispersión a mitad, esa partida no cuenta.

## Un mapa hecho con código

No hizo falta Hammer: la sala, los modelos, los sonidos y el HUD salen de código. Las reglas de cada modo son JavaScript normal y solo un archivo habla con CS2, así que todo lo demás se prueba fuera del juego con el test runner de Node: 660 tests en la versión 1.2.1. Un solo comando genera, copia y compila el mapa, y los tiempos, niveles, distancias, velocidades y tamaños salen de un único archivo de configuración.

Eso es lo que permitió afinarlo. Cambiar un nivel, un tamaño o una regla es tocar un número en un solo sitio y pasar unos tests que tardan un par de segundos, mucho antes de que nadie cargue el mapa.

## Lo que no hace

- **Ni bots, ni multijugador, ni cuentas.** Solo tú y la siguiente pelota.
- **Sin telemetría.** Nadie ve tus puntuaciones. CS2 guarda tus récords y ajustes en tu PC y en tu Steam Cloud, así que siguen ahí si reinstalas.
- **Sin ventanas emergentes.** La marca está en la pared, fuera de la zona donde salen las pelotas.
- **Sin LADDER MODE.** El modo sin final de la versión 1.1.0 y sus códigos ya no están desde la 1.2.0, para dedicar todo el trabajo a los modos de entrenamiento.

Límites conocidos: la detección de impactos se ha medido en una partida local, no en un servidor remoto con latencia; los niveles están ajustados con números y partidas automáticas, y se afinarán con lo que cuente la gente que caliente con él; y las escopetas no están contempladas, porque solo cuenta el primer perdigón de cada tiro.

## Jugarlo

1. Abre [PROPOVCS2 LAB en la workshop de Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3866184653) y pulsa **Suscribirse**.
2. En CS2, ve a **Jugar → Mapas del Workshop** y elige **PROPOVCS2 LAB**.
3. Dispara a **WARM UP** y después a la bola del centro.

Es gratis, no hay que instalar nada más y Steam lo mantiene al día. Es un mapa normal, hecho con las herramientas oficiales de Valve: no modifica el juego ni se ejecuta a su lado, y no toca tu mira, tu sensibilidad ni tu resolución. Si un modo o un nivel se hace raro, dilo en los comentarios de la workshop o [en GitHub](https://github.com/jparedesDS/game-mods/issues): eso es lo que afina la siguiente versión.

El mapa está inspirado en los mapas de puntería clásicos de CS:GO, sobre todo en Yprac, y no usa código, materiales ni nombres de ejercicios suyos. Los otros mapas están en [Mods](/mods/). Counter-Strike y Steam son marcas de Valve Corporation, y este proyecto no está afiliado a Valve.

{{< /lang-panel >}}
