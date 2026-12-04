---
title: "Debloating Android without root, and making it safe enough to hand to an agent"
title_es: "Quitar el bloatware de Android sin root, con la seguridad suficiente para dejárselo a un agente"
date: 2026-12-04T10:00:00+01:00
draft: false
lang: en
locale: en_US
description: "How CleanYourPhone disables preinstalled Android apps over ADB with no root and no uninstall: why it is a skill for coding agents, the guardrails in its CLI and how every change is undone."
description_es: "Cómo CleanYourPhone desactiva apps preinstaladas de Android por ADB sin root y sin desinstalar: por qué es una skill para agentes de código, las protecciones de su CLI y cómo se deshace cada cambio."
summary: "A phone is a daily driver, so debloating it has to be boring and reversible. Why CleanYourPhone is a text file for coding agents, what its CLI refuses to do, and what 176 profiles do and do not promise."
summary_es: "El móvil se usa todos los días, así que quitarle bloatware tiene que ser aburrido y reversible. Por qué CleanYourPhone es un archivo de texto para agentes de código, qué se niega a hacer su CLI y qué prometen (y qué no) sus 176 perfiles."
readTime: 7
tags: [android, adb, privacy, python, agents, open-source]
slug: "cleanyourphone-reversible-debloat"
images: ["/images/cleanyourphone-app-review.png"]
---

{{< lang-panel en >}}
Most Android phones ship with dozens of apps nobody asked for: a second browser, a second app store, recommendation rows, OEM telemetry, a theme shop that sends notifications. [CleanYourPhone](https://www.cleanyourphone.org/) turns them off. It is open source, needs no root and changes nothing that cannot be undone with one command. This post is about the design decisions behind that last sentence, because they matter more than the list of apps.

## A phone is not a TV

CleanYourPhone is the phone version of [cleanyour.tv](https://cleanyour.tv). On a TV, a bad change is an annoyance. On a phone, the same mistake can leave someone without calls, without a keyboard, without the alarm that wakes them up, or in a boot loop. The phone is also the banking token, the authenticator and often the work device.

So the starting point was not "how much can we remove" but "what is the smallest, most reversible change that still removes what people notice".

## Disable, never uninstall

The only change the tool makes to an app is this:

```bash
adb shell pm disable-user --user 0 <package>
```

and the undo is:

```bash
adb shell pm enable <package>
```

`pm uninstall --user 0` looks similar and is popular in debloat guides, but it can break OTA updates, factory reset behaviour and the manufacturer's restore flow. `pm hide`, `pm block` and `pm clear` have side effects of their own. None of them are used. A disabled app stays on the phone, takes no CPU, sends no notifications and comes back the moment it is enabled again.

## Why a skill and not an app

An Android app that disables other apps needs root, Shizuku or device-owner privileges. That is a lot of power to grant for something a shell command can already do from a computer.

So the main product is a **skill**: a Markdown file (`SKILL.md`) that a coding agent such as Claude Code, Codex, Cursor or Gemini CLI reads and follows. The agent connects to the phone over ADB, by QR code over Wi-Fi or with a cable, identifies the model, makes a backup, shows a table of packages with what each one does and what can stop working, asks the person what they use, and only then disables things in small batches. Nothing is installed on the phone and nothing keeps running afterwards.

The risk with an agent is that it improvises. That is why the skill comes with a CLI (`cleanyourphone`, also `cyp`, on PyPI and stdlib-only). The agent does not decide the rules; it calls a tool that enforces them:

- **Protected list.** Core Android, System UI, telephony, emergency alerts, the permission controller, Play Services, WebView, NFC and secure-element packages, and OEM security apps are refused before anything runs.
- **Role checks.** The current dialer, SMS app, Home app and keyboard are never disabled, so the phone cannot end up without one of them.
- **Backup first.** Package lists, settings, roles, input methods and `getprop` are saved before the first change. Without a backup for the current build, nothing is changed.
- **Five at a time.** Each batch is applied, read back and verified before the next one.
- **Ask, don't assume.** Banking, payments, WhatsApp, camera, alarms, VPN, authenticators, smartwatch, eSIM and Wi-Fi calling are a checklist for the person, not a default.
- **Stop on managed phones.** If there is a device owner, a work profile or more than one user, it stops.

```text
$ cleanyourphone plan --profile google-pixel-8
DISABLE  com.google.android.apps.wellbeing
         why: Digital Wellbeing: screen-time tracking and telemetry
         breaks: Screen-time dashboard and app timers
ASK      com.google.android.apps.turbo
         why: Adaptive Battery and Device Health
         breaks: Adaptive Battery, battery diagnostics
```

Every row says why the package is listed and what it can break. That second column is the one people read.

## Undo is a journal, not a guess

Every change is written to a journal. `restore` re-enables exactly what the tool disabled and leaves alone anything that was already disabled before. If the journal is lost, `restore --from-backup` rebuilds the change by comparing the phone with the backup. If something goes really wrong, there is a documented recovery path through safe mode, and factory reset is the last option, not the first.

There is also `bisect`: if something stops working days later, it re-enables half of the changes, asks whether the problem is gone, and narrows it down to the package responsible.

## Profiles, and being honest about them

The CLI ships **176 profiles** across 11 brands plus a generic one: 55 Samsung, 56 Redmi, 16 POCO, 15 Xiaomi, 8 OnePlus and others. The important part is the label each one carries:

- **`device`**: tested on a real phone with a specific firmware. Only these can auto-apply, and only on a tested build.
- **`documented`**: built from a primary firmware dump. Useful evidence, but never tested on a real phone, so it has no automatic list. Every package is a question, one at a time.

Only 4 profiles are `device` today. It would be easy to make the number look better by promoting the rest, and that is exactly what the rules forbid. A profile is versioned by firmware fingerprint, not by marketing name, because an OTA can rename packages.

For a phone with no profile, `cleanyourphone common` reads a catalog of 422 common apps, each with a risk word (`low`, `care` or `expert`) and a source, and nothing pre-ticked.

![The Windows app's review screen for a documented profile: a warning that the list comes from a firmware dump, an explicit checkbox to acknowledge it, and each package with why it is listed](/images/cleanyourphone-app-review.png)

## A Windows app for people who prefer buttons

Not everyone has a coding agent. The optional Windows app (an Early MVP) wraps the same CLI in a guided flow: connect, check, backup, review, apply, verify and undo. It follows the same profile rules. With an exact `device` profile it takes the tested path. With a `documented` profile it shows a warning, requires an explicit acknowledgement and applies one package per batch. With no profile it stops and points to the skill instead of guessing.

## What it does not promise

- **No miracle battery.** Realistic standby gains from debloating are 0–10 %. The big wins are background restrictions, brightness, refresh rate and DNS. There is a `bench` command for a local before/after snapshot, and it says clearly that the comparison is approximate and not causal.
- **No YouTube ad blocking.** Private DNS presets (AdGuard, Control D, Mullvad) block many in-app ads and trackers, but YouTube serves ads from the same domain as the video.
- **No telemetry.** The CLI makes no network calls. Feedback is opt-in, previewed first and excludes serial number, IP, IMEI and MAC. A hosted agent does see the session, so a local model is the option for people who care about that.
- **Not a hardened OS.** GrapheneOS on a Pixel is a better answer for some people. The point here is to remove the ad and telemetry surface most people notice without unlocking the bootloader.

## What's next

The next steps are speed and battery measurements on real phones, more `device` profiles tested by their owners, and realme and Honor profiles. The code, the profiles and the safety rules are on [GitHub](https://github.com/jparedesDS/cleanyourphone), and the website explains the whole flow in 10 languages at [cleanyourphone.org](https://www.cleanyourphone.org/).
{{< /lang-panel >}}

{{< lang-panel es >}}
La mayoría de los móviles Android vienen con decenas de apps que nadie ha pedido: un segundo navegador, una segunda tienda, filas de recomendaciones, telemetría del fabricante, una tienda de temas que manda notificaciones. [CleanYourPhone](https://www.cleanyourphone.org/) las desactiva. Es de código abierto, no necesita root y no cambia nada que no se pueda deshacer con un comando. Este post trata de las decisiones de diseño detrás de esa última frase, porque importan más que la lista de apps.

## Un móvil no es una tele

CleanYourPhone es la versión para móvil de [cleanyour.tv](https://cleanyour.tv). En una tele, un cambio mal hecho es una molestia. En un móvil, el mismo error puede dejar a alguien sin llamadas, sin teclado, sin la alarma que le despierta o en un bucle de arranque. El móvil también es el token del banco, el autenticador y muchas veces el dispositivo del trabajo.

Así que el punto de partida no fue «cuánto podemos quitar», sino «cuál es el cambio más pequeño y más reversible que aún quita lo que la gente nota».

## Desactivar, nunca desinstalar

El único cambio que la herramienta hace en una app es este:

```bash
adb shell pm disable-user --user 0 <paquete>
```

y se deshace así:

```bash
adb shell pm enable <paquete>
```

`pm uninstall --user 0` parece parecido y aparece en muchas guías de debloat, pero puede romper las actualizaciones OTA, el restablecimiento de fábrica y la restauración del fabricante. `pm hide`, `pm block` y `pm clear` tienen sus propios efectos secundarios. No se usa ninguno. Una app desactivada sigue en el móvil, no consume CPU, no manda notificaciones y vuelve en cuanto se reactiva.

## Por qué una skill y no una app

Una app de Android que desactiva otras apps necesita root, Shizuku o permisos de propietario del dispositivo. Es mucho poder para algo que un comando ya puede hacer desde el ordenador.

Por eso el producto principal es una **skill**: un archivo Markdown (`SKILL.md`) que un agente de código como Claude Code, Codex, Cursor o Gemini CLI lee y sigue. El agente se conecta al móvil por ADB, con un código QR por Wi-Fi o con cable, identifica el modelo, hace una copia de seguridad, muestra una tabla de paquetes con qué hace cada uno y qué puede dejar de funcionar, pregunta qué se usa y solo entonces desactiva en lotes pequeños. No se instala nada en el móvil y nada sigue funcionando después.

El riesgo de un agente es que improvise. Por eso la skill viene con un CLI (`cleanyourphone`, también `cyp`, en PyPI y solo con la biblioteca estándar). El agente no decide las reglas; llama a una herramienta que las aplica:

- **Lista protegida.** El núcleo de Android, System UI, telefonía, alertas de emergencia, el controlador de permisos, Play Services, WebView, NFC y elemento seguro, y las apps de seguridad del fabricante se rechazan antes de ejecutar nada.
- **Comprobación de roles.** Nunca se desactivan el marcador, la app de SMS, la pantalla de inicio ni el teclado actuales, así que el móvil no se queda sin ninguno.
- **Primero la copia.** Antes del primer cambio se guardan las listas de paquetes, ajustes, roles, métodos de entrada y `getprop`. Sin copia para la versión actual, no se cambia nada.
- **De cinco en cinco.** Cada lote se aplica, se relee y se verifica antes del siguiente.
- **Preguntar, no suponer.** Banca, pagos, WhatsApp, cámara, alarmas, VPN, autenticadores, reloj inteligente, eSIM y llamadas por Wi-Fi son una lista para la persona, no una opción por defecto.
- **Parar en móviles gestionados.** Si hay propietario del dispositivo, perfil de trabajo o más de un usuario, se detiene.

```text
$ cleanyourphone plan --profile google-pixel-8
DISABLE  com.google.android.apps.wellbeing
         why: Digital Wellbeing: screen-time tracking and telemetry
         breaks: Screen-time dashboard and app timers
ASK      com.google.android.apps.turbo
         why: Adaptive Battery and Device Health
         breaks: Adaptive Battery, battery diagnostics
```

Cada fila dice por qué está el paquete y qué puede romper. Esa segunda columna es la que la gente lee.

## Deshacer es un registro, no una suposición

Cada cambio se escribe en un registro. `restore` reactiva exactamente lo que desactivó la herramienta y deja como estaba lo que ya estaba desactivado antes. Si el registro se pierde, `restore --from-backup` reconstruye el cambio comparando el móvil con la copia. Si algo sale realmente mal, hay un camino de recuperación documentado por modo seguro, y el restablecimiento de fábrica es la última opción, no la primera.

También existe `bisect`: si algo deja de funcionar días después, reactiva la mitad de los cambios, pregunta si el problema ha desaparecido y acota hasta dar con el paquete responsable.

## Perfiles, y ser honesto con ellos

El CLI incluye **176 perfiles** de 11 marcas más uno genérico: 55 de Samsung, 56 de Redmi, 16 de POCO, 15 de Xiaomi, 8 de OnePlus y otros. Lo importante es la etiqueta de cada uno:

- **`device`**: probado en un móvil real con un firmware concreto. Solo estos pueden aplicarse automáticamente, y solo en una versión probada.
- **`documented`**: construido a partir de un volcado primario del firmware. Es una buena pista, pero nunca se ha probado en un móvil real, así que no tiene lista automática. Cada paquete es una pregunta, de uno en uno.

Hoy solo 4 perfiles son `device`. Sería fácil mejorar la cifra ascendiendo el resto, y eso es justo lo que las reglas prohíben. Un perfil se versiona por la huella del firmware, no por el nombre comercial, porque una OTA puede renombrar paquetes.

Para un móvil sin perfil, `cleanyourphone common` lee un catálogo de 422 apps comunes, cada una con una palabra de riesgo (`low`, `care` o `expert`) y una fuente, y sin nada marcado de antemano.

![Pantalla de revisión de la app de Windows con un perfil documentado: un aviso de que la lista viene de un volcado de firmware, una casilla para confirmarlo expresamente y cada paquete con el motivo por el que aparece](/images/cleanyourphone-app-review.png)

## Una app de Windows para quien prefiere botones

No todo el mundo tiene un agente de código. La app opcional de Windows (un Early MVP) envuelve el mismo CLI en un flujo guiado: conectar, comprobar, copia, revisar, aplicar, verificar y deshacer. Sigue las mismas reglas de perfiles. Con un perfil `device` exacto va por el camino probado. Con un perfil `documented` muestra un aviso, pide una confirmación expresa y aplica un paquete por lote. Sin perfil, se detiene y remite a la skill en vez de adivinar.

## Lo que no promete

- **Batería milagrosa, no.** La mejora realista en reposo al quitar bloatware es del 0–10 %. Lo que más se nota son las restricciones en segundo plano, el brillo, la tasa de refresco y el DNS. Hay un comando `bench` para una foto local de antes y después, y deja claro que la comparación es aproximada y no causal.
- **No bloquea anuncios de YouTube.** Los ajustes de DNS privado (AdGuard, Control D, Mullvad) bloquean muchos anuncios y rastreadores dentro de las apps, pero YouTube sirve los anuncios desde el mismo dominio que el vídeo.
- **Sin telemetría.** El CLI no hace llamadas de red. Los comentarios son opcionales, se previsualizan antes y excluyen número de serie, IP, IMEI y MAC. Un agente alojado sí ve la sesión, así que un modelo local es la opción para quien se preocupe por eso.
- **No es un sistema endurecido.** GrapheneOS en un Pixel es mejor respuesta para algunas personas. La idea aquí es quitar la publicidad y la telemetría que más se notan sin desbloquear el bootloader.

## Lo siguiente

Los próximos pasos son medir velocidad y batería en móviles reales, más perfiles `device` probados por sus dueños y perfiles de realme y Honor. El código, los perfiles y las reglas de seguridad están en [GitHub](https://github.com/jparedesDS/cleanyourphone), y la web explica todo el flujo en 10 idiomas en [cleanyourphone.org](https://www.cleanyourphone.org/).
{{< /lang-panel >}}
