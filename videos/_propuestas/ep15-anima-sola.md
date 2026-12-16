# Episodio 15 — El Ánima Sola (propuesta de guion, PENDIENTE DE APROBACIÓN)

> Propuesta hecha el 2026-12-16 a petición del usuario («Propon el guion del episodio 15»). **No se ha generado voz ni gastado créditos.** Si el usuario dice «Sí, aprobado, genera la voz», seguir el flujo de la skill `leyenda-tiktok-hyperframes` (scaffold `videos/anima-sola`, `tools/guion.txt` con este texto, voz con etiquetas v4 de terror, 2 tomas, `estimate_only` antes).

- **Registro de la narración: TERROR** (abre en susurro, pausas de suspenso). Voz Lázaro (`3amlBWhQrrewyPfd6zPh`, modelo v4).
- **Leyenda**: devoción popular de las ánimas del purgatorio, no un relato con un solo origen. Estampa: mujer entre llamas rompiendo sus cadenas. Versiones del pecado: cambió su salvación por un amor / la condenó una traición. Se le piden favores y hay que cumplir la promesa al pie de la letra. Es una devoción viva: tratar con respeto, «cuentan / dicen»; el miedo viene de faltar a la promesa. La minihistoria es un micro-relato propio, no un hecho real.
- **Fuentes** (resúmenes; los sitios completos están bloqueados en el contenedor): El Diario (`eldiario.com/2025/10/31/leyendas-venezolanas-halloween-anima-sola/`), EcuRed (`ecured.cu/Ánima_Sola`), The Wild Hunt (`wildhunt.org/2020/11/column-condemned-to-loneliness-anima-sola-in-venezuela.html`), Wikipedia (`en.wikipedia.org/wiki/Anima_Sola`).
- **Medidas**: 18 líneas, **1 279 caracteres** (gancho 57 · leyenda 710 · minihistoria 450 · cierre 62), 239 palabras. Leyenda ≈ 52 s y minihistoria ≈ 30 s (algo más larga que 18–24 s porque el giro pide seis pasos; el total no cambia). Voz estimada ≈ 93–96 s (si pasa de 96 s, `el_tighten.py`); video ≈ 98–101 s.
- **Costo de voz**: ≈ 700 créditos por toma, ≈ 1 400 con 2 tomas (confirmar con `estimate_only`). Saldo antes: 16 473 usados de 35 736 (quedan 19 263; reinicio ≈ 2027-01-14).
- **Textos en pantalla**: gancho «NO LE PROMETAS NADA» · tarjeta «MINIHISTORIA» (luz ámbar de vela) · cierre «¿A QUIÉN LE DEBES UNA PROMESA?».
- **Etiquetas v4 previstas (terror)**: `[whispers]` al abrir; `[pause]` antes de «Ella escucha» y de «Hace algo peor»; `[slowly]` en «Pero el trato es exacto…»; `[softly]` en la minihistoria con `[whispers]` en la voz de la oscuridad; `[sad] [whispers]` en el último verso.
- **Audio previsto**: drones disonantes, viento caliente, cadenas, velas que se apagan, capa «sting» para los sustos (como La Sayona).
- **Mejora de método sobre el ep. 14**: el render 4K tardó ≈ 38 min (no ≈ 28) por procesos Chromium vivos del `check`/`snapshot`; `render.sh` debe revisar y avisar de Chromium vivos antes de lanzar y esperar a que terminen los propios. Registrarlo en la skill y en `CLAUDE.md` al entregar.

## Guion (una línea = una unidad de narración)

```
No le prometas nada al ánima sola… si no piensas cumplir.
En Venezuela cuentan que en el purgatorio hay un alma a la que nadie recuerda: una mujer entre llamas, rompiendo sus cadenas.
Nadie sabe su nombre. Unos dicen que cambió su salvación por un amor. Otros, que la condenó una traición.
Nadie reza por ella. Nadie le enciende una vela. Por eso la llaman Sola.
Y a ella acuden los desesperados: los que no tienen dinero, ni amor, ni a quién más pedirle.
Ella escucha. Y concede.
Pero el trato es exacto: la vela prometida, el día prometido.
Si le fallas, primero se apagan las velas solas. Luego un viento caliente da vueltas en la casa cerrada.
Se oye arrastrar cadenas, y un lamento de mujer que se acerca.
Dicen que no te mata. Hace algo peor: te deja tan solo como ella.
Cuentan que una viuda de un pueblo de Miranda iba a perder su casa por una deuda.
Le encendió una vela al ánima: «Ayúdame, y cada lunes te enciendo otra.»
La deuda desapareció. Y ella cumplió… tres años.
Hasta un lunes en que pensó: «Una noche no importa.»
Las velas se apagaron. Y en la oscuridad, una voz susurró: «Nadie encendió una vela por mí.»
Temblando, la viuda encendió la suya. Ardió hasta el amanecer. Y por primera vez en años, no durmió sola.
¿A quién le debes una promesa?
Sígueme para la próxima leyenda.
```

Bloques: líneas 1 gancho · 2–10 leyenda · 11–16 minihistoria (giro: «no durmió sola», juega con el nombre «Ánima Sola») · 17–18 cierre.
