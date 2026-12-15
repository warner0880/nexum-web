---
name: leyenda-tiktok-hyperframes
description: Hacer un video vertical 9:16 de una leyenda, mito o cuento en español para TikTok/Reels con HyperFrames - guion, voz narradora con ElevenLabs (plan gratis, vía conector) o Piper local de respaldo, ilustración vectorial 2D plana con personajes y animales animados, subtítulos con palabra resaltada sincronizados por palabra, banda sonora sintetizada con ducking, revisión por fotogramas y render. USAR SIEMPRE que el usuario pida hacer, crear, generar o armar un video (de cualquier tema: leyenda, mito, cuento, historia, relato, terror rural, TikTok, Reel, Short, "otro video", "el siguiente video"), un video narrado/animado en 2D, o repetir el estilo de La Llorona (videos/llorona). Se invoca ANTES de planear o escribir nada.
---

# Leyenda animada para TikTok con HyperFrames

> **Activación automática.** Esta skill se dispara sola cada vez que el usuario pide hacer un video: (1) el hook `UserPromptSubmit` de `.claude/settings.json` (script `.claude/hooks/video-skill.py`) inyecta la orden de invocarla; (2) la `description` de arriba la hace elegible por sí misma; (3) `CLAUDE.md` lo exige como regla del proyecto. Para apagarla: quitar el bloque `hooks` de `.claude/settings.json`.

Pipeline reproducible que produjo la serie **Susurros del Pueblo**: ep. 1 `videos/llorona` (99 s, 29 escenas) y ep. 2 `videos/mohan` (53,6 s, 23 escenas) y ep. 3 `videos/patasola` (98,3 s, 42 escenas, con minihistoria) y ep. 4 `videos/sombreron` (97,3 s, 42 escenas, guion entregado por el usuario) y ep. 5 `videos/madremonte` (98,4 s, 42 escenas, guion propuesto por mí y aprobado) y ep. 6 `videos/silbon` (97,8 s, 42 escenas, guion propuesto por mí y aprobado) y ep. 7 `videos/candileja` (95,1 s, 42 escenas, guion propuesto por mí y aprobado), 1080x1920, 30 fps. Costo real de ElevenLabs: Llorona 1 421 créditos por toma y Mohán 771 por toma (el conector genera 2 tomas por defecto: ≈ 2 842 y 1 542 gastados; plan gratis = 10 000/mes); arte, audio y render son locales y gratis.

**Versión aprobada por el usuario: v6** (voz Lázaro + el estilo plano con fauna y atrezo). Commit `46b5885` en `claude/zen-wright-4r157n`; el MP4 no se versiona (60 MB, se regenera con el flujo de abajo).
Antes de escribir composiciones, carga también `/hyperframes` (contrato de render) y `/hyperframes-cli`.

CLI: `node <repo>/.agents/skills/hyperframes/scripts/plugin-cli.mjs <comando>` (en este repo; ver `hyperframes/references/plugin-installation.md`).

## 0. Qué se obtiene y qué NO

| Pieza | Estado | Nota |
|---|---|---|
| Voz | **ElevenLabs v4** (conector de Claude, plan gratis 10 000 car./mes) en una sola toma continua; respaldo local Piper `es_MX-claude-high` | Mucho más humana que Piper. Sin ElevenLabs conectado, usar Piper (`voice.py`) |
| Subtítulos | Con ElevenLabs: tiempos reales por palabra de `creative_transcribe_audio` (0 créditos), recortados contra la envolvente del audio (`el_import.py`). Con Piper: estimación por energía (`align.py`, ±100 ms) | Verificado: 238/238 arranques de palabra caen sobre voz |
| Arte | SVG codificado: personajes con rig (ojos que parpadean, caminar, balanceo) y detalle de ropa/cara, fauna animada (vacas, perros, gallinas, búho, garza, bandadas), parallax, niebla, luciérnagas, cirros, estrellas fugaces, tinte nocturno | Plano y geométrico, sin volumen ni texturas; no llega a ilustraciones pintadas. Aceptado por el usuario como "ese estilo" |
| Audio | Sintetizado con numpy (pads, viento, río, grillos, lluvia, pasos, latido, gritos) con ducking bajo la voz | Nunca se escuchó en la sesión de origen: **revisar niveles con ffmpeg**, no a oído |

## 1. Flujo (en orden)

```
scaffold.sh videos/<nombre>          # copia scripts a <proyecto>/tools y crea package/meta
tools/guion.txt                      # 1 línea = 1 unidad de narración (≈ 2-5 s)
# Voz A (recomendada) - ElevenLabs, ver §3:  tools/el_import.py take.mp3 words.json  -> master.wav + tools/{el,words,voice}.json
# Voz B (respaldo local):
python3 tools/voice.py               # Piper (o --from-dir DIR con otro motor) -> assets/audio/seg/NN.wav + tools/voice.json
python3 tools/align.py               # -> tools/words.json (tiempos por palabra estimados)
# Si existe tools/el.json, build.py/audio.py lo usan (narración continua); bórralo para volver a Piper.
# Si la voz (v4 con [pause]) sale > 96 s: python3 tools/el_tighten.py take.mp3 words.json  (comprime silencios largos; ver ep. 5) y luego el_import.py con la salida
python3 tools/build.py --audio       # -> index.html, compositions/*.html, assets/audio/{voice,bed}.wav, tools/timing.json; corre solo tools/lint.py (errores = sale con código 2; --force para seguir)
<cli> check                          # 0 errores obligatorio; revisar warnings
<cli> snapshot --at t1,t2,...        # mirar los fotogramas (contact-sheet.jpg) ANTES de renderizar
<cli> render -o renders/<n>.mp4 --skill hyperframes   # ~14 min para 99 s en GL por software
```

Render: lánzalo con `run_in_background` del propio Bash tool. Un `nohup ... &` se cancela cuando termina el shell padre (`render_cancelled_parent_exited`). **No reconstruyas ni toques `compositions/`, `index.html` ni `assets/audio` mientras renderiza.**

Dependencias: `pip install "sherpa-onnx<2" numpy scipy soundfile` (sherpa-onnx 2.x quitó el frontend espeak: error `phoneme_codepoints is empty`). Modelo de voz: descargar `vits-piper-es_MX-claude-high.tar.bz2` del release `tts-models` de k2-fsa/sherpa-onnx en GitHub a `~/.cache/piper/` (HuggingFace suele estar bloqueado).

## 2. Cómo adaptar a otra leyenda

1. **Guion** (`guion.txt`): 18-24 líneas (para la serie «Susurros del Pueblo» sigue el formato fijo de §7: ≈ 98 s con minihistoria al final). Estructura probada: gancho/advertencia → origen → conflicto → tragedia → aparición → encuentro con un testigo → clímax de terror → cierre con regreso al presente ("aún se oye…"). Frases clave más lentas (índices en `voice.py`, `GAP` en `build.py`).
2. **`SCENE_DEF`** en `build.py`: lista `(id, línea, fracción)`; **una escena nueva cada 2-4 s** y que ilustre literalmente lo que dice la narración (nada de planos genéricos). Los tiempos de escena salen de la duración real del audio.
3. **Escenas** `sNN()`: cada una arma `svg + js` y llama `wrap(p, svg, js, html, css)`. Fondos reutilizables: `BG_NIGHT` (cielo/estrellas/luna/montañas/colinas/río + marco de copas y murciélagos opcionales). Personajes: `person()`, `child()`, `llorona()`, `mule()`.

   **Kit de vida y atrezo (`art.py`)** — lo que más acerca el resultado a una referencia ilustrada:
   - Fauna con rig listo para GSAP: `cow` (`-head` pasta, `-tail`), `dog` (`-tail`, `-head`, patas `-lf/-lb` para correr), `hen` (`-head` picotea), `owl` (`-owlh`, `-owle`), `egret` (`-egn`), `fishjump`, `birds` (bandada en V con alas `…-wl{k}/wr{k}`), `bats`.
   - Cielo: `wisps` (cirros), `shoot` (estrella fugaz), `rays` (rayos de sol), `clouds`, `birds`.
   - Campo y atrezo: `terraces` (cafetales), `field` (surcos), `haystack`, `stall` (puesto con toldo), `well`, `laundry`, `cypress_row`, `fence`.
   - Detalle de `person()` (ya incluido por defecto): cuello y botones de camisa, puños y sombras en mangas, manos con dedos, rodilla y bota del pantalón, alpargatas con correa y suela; en mujeres blusa con encaje, collar de cuentas, faja, pliegues de falda, sandalias, pestañas, labios y aretes dorados. La nariz y las sombras de cara también.
   - Escala: los animales pequeños no se leen en vertical 9:16. Referencia que funcionó: perro 1.3–1.4, gallina .8–1.1, vaca .5–.9, búho 1.05, garza .72. Revisa siempre con `snapshot` a tamaño real.
   - Variedad de personajes: `person(..., hairstyle="long|braid|bun|short", vest=, apron=, scarf=, mustache=, flower=)`. Mantén SIN cambios el look de la protagonista entre escenas (continuidad) y varía a los secundarios.
   - Helpers JS en `build.py`: `FLOCK`, `COW`, `DOG`, `DOGRUN`, `HEN`, `OWL`, `FISH`, `SHOOT`, `EGRET`, `LAUNDRY`. `BG_NIGHT(..., owl_xy=(x,y,s), shoot_t=segundos)` añade cirros, búho y estrella fugaz a cualquier escena nocturna.
   - Reglas aprendidas: el rig va en `<g transform=translate><g id=…>` (GSAP rota el interior con `svgOrigin:"0 0"`); verifica con `snapshot` que el animal no queda tapado por palmas/hierba de primer plano; no taparlos con el texto de los subtítulos (zona y≈1150–1350); sombrea con `tint="dusk|night"` en escenas tintadas.
4. **Motion en cada escena**: cámara (`CAM`), parallax (`PAR`), niebla, reflejos, balanceo (`SWAY`), parpadeo (`BLINK`), caminar (`WALK`). Una escena estática se nota.
5. `python3 tools/build.py --audio` y revisar con snapshot **cada** escena (usa `snapshot --at` con un instante dentro de cada una).

## 3. Voz: ElevenLabs (verificado) y respaldo local

**ElevenLabs por el conector de Claude** (`mcp__ElevenLabs__*` restringido o `Elevenlabs_MCP` completo; el usuario lo conecta en claude.ai → Conectores). Flujo probado:
1. `account_get_usage` (plan gratis = 10 000 caracteres/mes) y `creative_list_voices` con `languages:["es"]`, `use_cases:["narrative_story"]`. Para terror/misterio: **Lázaro – Deep Suspense Narrator** `3amlBWhQrrewyPfd6zPh` (latino, grave, serena). Alternativa de "leyenda": Roiman `pxQ7TsB3g9pbFQmf3pq9`.
2. Una sola toma con TODO el guion, líneas separadas por línea en blanco y etiquetas de v4 donde cambia la entrega: `[whispers]` al abrir, `[pause]`/`[long pause]` en suspensos, `[slowly]` en el clímax, `[sad] [whispers]` en el último verso. `creative_generate_speech` con `model_id:"eleven_v4"`, `estimate_only:true` primero. **Por defecto genera 2 tomas (cuesta el doble)**; 1 421 caracteres = 1 421 créditos por toma. No reintentar: cobra de nuevo.
3. Sondear `creative_get_flow_run_status` (la toma de ~95 s tarda 2-3 min). Devuelve `content_url` de cada toma.
4. `creative_add_flow_asset_node` (modality audio + generation_id) y `creative_transcribe_audio` (`eleven_scribe_v1`, 0 créditos) con `connect_from`. El resultado trae `words` con `start/end` por palabra y `words_download_url`.
5. **Descargar** `content_url` y `words_download_url` con curl. Requiere que el entorno permita `elevenlabsusercontent.com` (pedirlo con `update_environment`; si no, la red devuelve 403). Los enlaces firmados caducan (~2 h): descargar enseguida.
6. `python3 tools/el_import.py take.mp3 words.json`: descarta etiquetas, verifica que las palabras coinciden con el guion, masteriza (-16 LUFS, sin eco), recorta el final de cada palabra con la envolvente real (el TTS incluye la pausa posterior en `end`), y escribe `el.json/words.json/voice.json`. La voz arranca a 0.5 s; los huecos entre líneas salen de la propia narración.
7. `build.py --audio`: las escenas se anclan a los tiempos reales de cada línea.

Detalles: el "transcript" refleja el prompt (con etiquetas) y los tiempos provienen del propio TTS; igualmente se comprobó contra el audio. El último verso lo muestra el título final (`s29`) y se omite de los subtítulos para no duplicarlo.

**Respaldo local**: Piper `es_MX-claude-high` vía sherpa-onnx; `voice.py` (parámetros `noise_scale=0.72 noise_scale_w=0.9`, masterización ffmpeg con mini-reverb). Kokoro (`hyperframes tts`, `ef_dora`) suena menos natural. Otro motor cualquiera: `voice.py --from-dir DIR [--dry]` con `DIR/01.mp3 … NN.mp3` (un archivo por línea).

Conectores evaluados y descartados: ver `references/conectores.md`.

## 4. Revisión como senior (checklist antes de entregar)

- [ ] `check`: 0 errores. Warnings entendidos (`overlapping_gsap_tweens` y `text_over_line` son esperables aquí).
- [ ] Snapshots de todas las escenas: sin personajes cortados, sin brazos desprendidos, sin recuadros duros en brillos (filtros con región -60 %/220 %), texto fuera de la zona segura vertical **y 288-1248**.
- [ ] Subtítulos: máx. 4 palabras por grupo, palabra activa en blanco, cortes en puntuación, baja de 900 px.
- [ ] Audio: `ffmpeg -i out.mp4 -af volumedetect -f null -` → media ≈ -16 a -20 dB, pico < -1 dB; la voz se entiende sobre la cama (ducking 0.5).
- [ ] `ffprobe`: h264 1080x1920, aac, duración = `END` de `timing.json`.
- [ ] Un fotograma por cada 10 s del MP4 final (no solo snapshots del proyecto).

## 5. Trampas (todas costaron tiempo)

- HyperFrames: `fromTo` (no `from`); nunca animar visibilidad/`autoAlpha` sobre un `.clip` (animar un hijo); sin `repeat:-1` ni `Math.random()`/`Date.now()`; cada `<audio>` con `id`; subcomposición en `<template>` con raíz `#root`; id del host = id de composición = clave de `window.__timelines`.
- GSAP + SVG: pivotes con `svgOrigin` (espacio del padre); animar el grupo interno del miembro (`-aL`), no el envoltorio trasladado (`-aLw`) o los brazos se desprenden; `transformOrigin:"100% 100%"` sirve para alas.
- `feColorMatrix` de tinte con región pequeña recorta los brillos en cajas duras: usar x/y -60 %, w/h 220 %.
- Tinte nocturno demasiado azul vuelve la piel azul: matriz suave (`0.66/0.70/0.92`).
- Anillos de ondas: `vector-effect="non-scaling-stroke"` o se engrosan al escalar.
- `ffmpeg tremolo f` mínimo 0.1.
- `elevenlabsusercontent.com` (MP3 de ElevenLabs) y `at.adobe.com` (subida a Adobe) están bloqueados por defecto: permitir el primero con `update_environment`.
- Bloqueos de red típicos: huggingface.co (Whisper/Parakeet/clonación de voz), vt.tiktok.com (subir el MP4 de referencia), cdn.jsdelivr.net, hosts de muchos MCP.
- **Episodio 2 (El Mohán), lo aprendido**:
  - GSAP **pisa el atributo `transform`** del elemento animado: si animas `scale` con `fromTo` sobre un grupo que ya traía `translate(..) scale(..)`, el escalado original se pierde (la insignia final salió a 1024 px). Pon el `translate/scale` en un `<g>` externo y anima solo un `<g>` interno (con `svgOrigin` en coordenadas locales del padre).
  - Nada de `random()` de GSAP ni `Math.random()`: calcula desfases fijos en Python (gotas, partículas).
  - Una lámina de «agua» oscura delante de algo que asoma se ve como un bloque negro si no iguala al río: mejor recortar con `clipPath` en la línea de agua (ver `s09`) y para brazos usar `hand_rising(..., up=N)` (cuánto del brazo asoma antes de la mano).
  - Ajusta los cortes de escena a las **palabras** (`wt/lw/wk` en `build.py`): el cambio de imagen debe caer cuando se nombra lo que muestra. Imprime `timing.json` y compara con los tiempos por palabra antes de mirar fotogramas.
  - Escenas de ≈2 s: la acción importante debe ocurrir en el primer segundo (los últimos 0,45 s se solapan con el fundido de la siguiente).
  - Mezcla: voz + cama no deben pasar de −1 dB de pico; con `data-volume` voz 0.92 / cama 0.78 la mezcla quedó en −1,2 dB pico y −17,4 dB RMS. Para cambiar volúmenes hay que parar el render, editar y relanzarlo (no tocar `index.html` ni `assets/audio` mientras renderiza).
  - **Fundido cruzado entre escenas**: dos cosas lo rompen y daban una caída a negro en cada corte (también en La Llorona): (1) el `#root` de cada escena tenía fondo opaco (`#04060d`) y tapaba la escena anterior mientras la nueva entraba; (2) clips contiguos en la misma `data-track-index` no se solapan. Solución (ya en `build.py`): `#root{background:transparent}` y alternar pistas (`1` / `5`) en los hosts de escena; fundido de entrada 0,35 s.
  - Los enlaces firmados de `words_download_url` exigen la URL **completa** (con `response-content-disposition=…`); sin ese parámetro devuelven 403.
  - `scaffold.sh` sigue siendo válido; el ejemplo completo de escenas con el kit nuevo está en `scripts/ejemplos/mohan/`.
- **Episodio 3 (La Patasola, 98 s + minihistoria, 42 escenas), lo aprendido**:
  - **Origen de GSAP en SVG = centro del bbox.** Animar `x` en un grupo con `scale≠1` (sobre todo `scaleX` negativo, o con un hacha/leña «sostenida» que ensancha el bbox) desplaza la figura `ox·(1−scale)`: usa `svgOrigin:"0 0"` en el propio tween (ver `s13`, leñador volteado: `FT(#l-pos,{x:1110,svgOrigin:"0 0"},{x:850})`).
  - **Un tween de `x`/`y` sobre un `<g transform="translate(x,y)">` pisa esa traslación** y el grupo salta al borde de la pantalla (pasó con los reflejos de `s38`). Si la posición vive en el `translate`, anima solo `opacity`/`scale` o anida un `<g>` interno.
  - **Ojos que brillan dentro de una silueta**: el tinte `sil` apaga todo; en `patasola()` los ojos van en una capa sin tinte dentro de `<g id=i>` (así siguen el salto `{i}-pos`/`{i}`).
  - `person(kind="woman", old=True)` ya no pinta bigote (solo `kind=="man"`); las arrugas sí.
  - Los subtítulos (`.cg`, `bottom:900px`) ocupan y≈830–1030 de los 1920 px: una cara o un detalle en esa franja queda tapado. Para planos de rostro, pon el rostro por encima de y≈800 o por debajo de y≈1060.
  - **Minihistoria**: tarjeta «MINIHISTORIA» (`s29`, ámbar, insignia pequeña) + luz de farol (`PAL "amber"` / `TINT "amber"`) en 4-5 escenas de 2-3 s; la última línea del relato (el giro) cae en la escena de cierre del giro, y el cierre vuelve al azul nocturno con la tarjeta final.
  - Presupuesto real: guion 1 246 car. → voz 94,5 s → vídeo 98,3 s (`END`); costó 2 722 créditos con 2 tomas (1 361 por toma, 1 246 + etiquetas).
  - Mezcla simulada antes de renderizar (voz×0.92 + cama×0.78): pico −1,19 dB, RMS −17,0 dB. Cama con tiple Karplus-Strong solo en la minihistoria; silbido largo sobre `wtime(6,"silb")`.
  - Higiene de git: los `renders/snap*/` pesan decenas de MB; están en `.gitignore`. No versionar snapshots.
  - Ejemplo completo: `scripts/ejemplos/patasola/` (`build.py` con 42 escenas, helpers `W()`, `HAS`, `STEP`, `HOP`, `GLOW`, `ZOOMFIG`, `VEIL`; `audio.py`; `guion.txt`).
- **Episodio 4 (El Sombrerón, 97,3 s, 42 escenas, guion del usuario), lo aprendido**:
  - **El usuario puede traer el guion hecho** (con textos en pantalla marcados). Se usa **sin cambios** (1 265 car., 23 líneas): solo se mide, se avisa del costo y se genera la voz. Los textos en pantalla se anclan a la palabra con `lw()`/`W()`.
  - **Salto de origen de GSAP (la trampa más cara de la serie)**: tweenear `x/y/scale` con `svgOrigin:"0 0"` sobre un grupo `-pos` que ya trae `translate(..) scale(s≠1)` en su atributo desplaza la figura cientos de px (aunque pongas `smoothOrigin:false`). Solución adoptada en `build.py`: envolver el rig en un `<g id="{i}-mv">` **sin transform** (`MV(i, rig)`), dibujar el rig en (0,0,s) y animar el envoltorio con `MOVE(i, x0,x1,t0,t1,y0,y1,s0,s1,ease)`. Para figuras que no se mueven en x, no tweenees `-pos`. Tweens solo de `x` con origen por defecto (`WALK`, `DOGRUN`) sí funcionan.
  - **Helpers nuevos**: `F(l,k,off)` (tiempo de palabra + desfase), `GALLOP(i,x0,x1,t0,t1,per,amp,y,bob,tail,ease,legs,cape)` (galope con patas alternas, bamboleo, cola, crin y capa; `cape=False` si el caballo no lleva jinete), `SPARKS(p,pts,t0,t1,...)` → (svg, js) chispas en cada golpe de casco/cadena, `SPEED` rayas de velocidad, `BG_PUEBLO(p, moon_xy, horizon, seed, pal, lit, ...)` pueblo con iglesia y empedrado, `STREET`/`calle_fuga` (calle en fuga con POV), `INT_CANTINA`, `NOMIRES`, `MELOPONGO` (textos de gancho/clímax).
  - **Kit del Sombrerón en `art.py`**: `sombrero`, `sombrero_bajo`, `caballo(..., rider, hat_w, eye, hat)`, `jinete`, `chain_links`, `perro_negro`, `huella_casco`, `huella_perro`, `empedrado`, `calle_fuga`, `cantina` (el letrero se dibuja al final para que la puerta iluminada no lo tape), `botella`, `vaso`, `dado`, `mesa`, `cadena_suelo`, `pelo_blanco_hint`. `person()` ahora lleva `id="{i}-hairf"` en el pelo (para volverlo blanco con un tween de `fill`). `mountains()` añade un punto final en x=1220 (antes dibujaba un corte vertical al borde derecho).
  - **Plan ElevenLabs «starter»**: la cuenta cambió a límite 35 736 car./mes; una toma de ≈1 265 car. costó **718 créditos** (no 1 400). Se generó 1 toma + 1 de respaldo (1 436). `account_get_usage` dice siempre el estado real: confírmalo antes de cada voz.
  - Mezcla simulada antes de renderizar (voz×0.92 + cama×0.78): **pico −1,07 dB, RMS −17,4 dB** con el limitador final de la cama en `0.66` (con `0.9` el pico llegaba a −0,47 dB por un `boom` coincidiendo con un pico de voz). Cuando un efecto grave coincide con el arranque de una línea, baja el `boom` en vez de la cama entera.
  - Layout: un título de dos líneas a 112 px con `line-height:1.02` hace saltar `content_overlap` (error) en `check`; usa `line-height:1.18`.
  - Ejemplo completo: `scripts/ejemplos/sombreron/` (`build.py` con 42 escenas, `audio.py` con galope sobre empedrado, cadenas, chispas, cantina, dados, tiple; `guion.txt`).
- **Episodio 5 (La Madremonte, 98,4 s, 42 escenas, guion propuesto por mí y aprobado), lo aprendido** (el usuario pidió «mejorar con cada video para que no haya errores en los que vienen»):
  - **Propuesta de leyenda cuando el usuario solo dice «seguimos con el episodio N»**: propón una (con 2-3 alternativas), escribe el guion completo con minihistoria (1 273 car. aquí), muéstralo con el gancho, el texto en pantalla y el costo de la voz, y espera el «sí» **antes** de gastar créditos. La minihistoria ligada al tema de la leyenda (aquí: el leñador que no pidió permiso al monte) hace de «giro» y enlaza con la pregunta del cierre.
  - **Voz con etiquetas v4 sale larga**: `[pause]`/`[long pause]`/`[slowly]` dejaron 1 273 car. en ≈ 99 s de voz (vs 93,6 s con 1 265 car. en el ep. 4) y el video se pasaba de 100 s. Solución: `tools/el_tighten.py` comprime silencios ≥ 0,65 s a 0,55 s y los ≥ 1,5 s (`--long-min`) a 1,1 s, y reescribe `words_tight.json` + audio; luego `el_import.py` como siempre. Mide la voz antes de diseñar escenas.
  - **Lint automático (`tools/lint.py`, enganchado al final de `build.py`)**: E1 selector de GSAP sin elemento (provocaba los avisos `GSAP target  not found` del `check` del ep. 4: faltaba la clase `.sNN-wisp` en fondos nuevos; el helper `decor_js` ahora solo anima `wisp` si el decorado lo declara), E2 tween con `svgOrigin` sobre un grupo con `scale≠1` (el salto de origen), W1 escena casi estática, W2 texto fuera de y 288–1248, W3 título de varias líneas con `line-height` < 1.12. Con errores `build.py` sale con código 2 (`--force` para continuar). Estado del ep. 5: 0 errores, 2 avisos (s18 y s35 «casi estática», con movimiento de cámara/cinta/farol).
  - **Limitador automático de la cama (`audio.py`)**: simula `voz×0.92 + cama×0.78` y baja la cama hasta que el pico quede ≤ −1,2 dB; imprime «mezcla simulada: pico … RMS …». El ep. 5 salió con −1,18 dB / −17,5 dB sin tocar nada a mano (en el ep. 4 hubo que bajar el `boom` a ojo). Plantilla `scripts/audio.py` ya lo trae; `build.py` de la plantilla ya fija `data-volume` voz 0.92 / cama 0.78.
  - **Coordenadas de `svgOrigin`**: están en el espacio del **padre** del elemento animado, no de la escena. La cinta atada al árbol marcado (`arbol_marca`) giraba mal con el origen en coordenadas de escena; con el origen local `"0 -380"` queda bien. `MV`/`MOVE` (envoltorio sin transform) ya están en la plantilla `build.py`.
  - **Fondos que dejan media pantalla vacía**: un bosque con la mitad inferior lisa se ve vacío. `SUELO(p, y0, seed, trail, ferns, col, rim, trunks)` pinta el suelo con filas de helechos, sendero y troncos en primer plano; úsalo siempre que el horizonte quede arriba de y≈1300. `BG_BOSQUE(...)` apila capas de bosque con niebla, luna y bejucos.
  - **Piel con tinte «bosque»**: la matriz fría volvía la piel verde lima; usa una matriz más cálida (`0.66 0 0 0 0  0 0.76 0 0 .02  0 0 0.68 0 .03`, ver `TINT["bosque"]`). Regla general: si la piel se ve verde/azul, sube el canal R y baja un poco B.
  - **Títulos en cortes con fundido**: con el solape de 0,45 s entre escenas dos títulos grandes seguidos se pisan (s23→s24). Apaga el título de la escena saliente ≈ 0,5 s antes de su final (`TO(#{p}-t, opacity 0, d-.5)`) y retrasa la etiqueta de la entrante (≈ 0,55 s). Título con `margin:0 .14em` por palabra si se animan por palabra (si no se pegan: «ESTEES»).
  - **Tarjeta «MINIHISTORIA»** debe quedar ≥ 0,4 s completa en pantalla: el `check` da `line_unread` si el texto vive menos. Entra a `.05` s y sale a `d-.3`.
  - **Texto en la zona de subtítulos** (y≈830–1030): un rostro o un detalle ahí queda tapado; en los primeros planos de cara (s21) el rostro va por encima de y≈800 (en el ep. 5 `y=360`).
  - **Novedades de arte** (`art.py`): `bez()` (Bézier cúbica para que hojas y pelo sigan la curva), `tronco(..., mc=, mdens=)` (color y densidad del musgo), `bejucos` reescrito, `madremonte()` (gigante de musgo con raíces, corona de astas, rostro con ceja/nariz/boca, cabello de bejucos `{p}-{i}v`), `mm_face`, `mm_eyes`, `rayo` (relámpago + destello), `tocon`, `hacha`, `escopeta`, `venado`, `pez_muerto`, `balde`, `palangana`, `mano_arriba`, `musgo_en`, `circulo_musgo`, `copas`, `ramas_fg`, `vela`, `sombrero_paja`, estado `"laugh"` en `eyes_svg/brows_svg/mouth_svg`, `arbol_marca`.
  - **Alternar luz**: ep. 5 usa azul-verde nocturno para la leyenda y ámbar de farol/vela para la minihistoria (como el ep. 3-4), y vuelve al verde con la tarjeta final; el amanecer (s24, s36) se hace con `BG_ALBA`/`BG_FINCA` (fondos de valle y finca).
  - **ElevenLabs**: 714 créditos por toma (1 427 con 2 tomas). Saldo tras el ep. 5 ≈ 32 034 de 35 736 (se reinicia ≈ 2027-01-14).
  - Ejemplo completo: `scripts/ejemplos/madremonte/` (`build.py` con 42 escenas, `audio.py` con trueno, hachazos, hojas, búho, vertido, musgo que crece, tala, vela; `guion.txt`).
- **Episodio 6 (El Silbón, 97,8 s, 42 escenas, guion propuesto por mí y aprobado), lo aprendido**:
  - **Flujo de propuesta repetido** (el usuario dijo «Propón el guion del episodio 6»): leyenda + guion de 22 líneas (1 287 car.) con gancho «SI OYES UN SILBIDO…», minihistoria del vaquero de un hato de Casanare que le silba de vuelta al Silbón (giro: el caballo llega solo con «un hueso tibio en la silla») y cierre «¿qué tan lejos crees que está?». Se mostró con costo (2 tomas ≈ 1 400 créditos) y se esperó el «sí».
  - **Audio: silbido humano sintético** (`audio.py` → `whistle(at, dur, f0, f1, g, wet, vib, vd, breath, curve)`: seno casi puro con glissando, vibrato leve que entra tarde, aire filtrado alrededor de la nota y entrada suave; `wet` > 0 lo aleja con reverb). El silbido «sube y baja» de la voz se sincroniza con `wtime(9,"sube")`/`wtime(9,"baja")`; el silbido lejano/cercano de L10 usa `wet` .9 vs .15. Otros sonidos nuevos: `bones` (huesos que chocan), `drag` (costal arrastrado), `whip`, `howl` (aullido), `neigh` (relincho), `hoof`/`trot`, `maracas` (acento cada 3, joropo), `tremble`, `pour`. `wk(l,k)` da el instante de la palabra k de la línea l (más preciso que `wtime` por prefijo cuando una palabra se repite: «suena» ×2 en L10). Arpa llanera = `tiple(..., wet=.5)` + `maracas`; música de fiesta lejana = `tiple(..., wet=.8, cut=1800)`.
  - **Mezcla**: simulada pico −1,78 dB / RMS −17,3 dB con la cama a ganancia 1,00 (el limitador no tuvo que intervenir).
  - **Arte nuevo (`art.py`, kit «Silbón»)**: `silbon(i,p,x,y,s,flip,tint,face,...)` (≈710 px a s=1; caras `front|side|back`; costal detrás/izquierda/encima según la cara), `costal(...)` con huesos, `hueso`, `calavera`, `arcos_silbido` (arcos concéntricos del silbido), `palma_moriche`, `pasto`, `rancho`, `aji`, `silla`, `latigo`, `cuerda_vueltas`, `vaquero_jinete(shirt,hatc,skin,i,laugh)` (se pasa a `caballo(..., extra=...)`). `PAL["llano"]` = llanura nocturna.
  - **Helpers de `build.py`**: `BG_LLANO` (llanura con palmas, pasto, niebla y luna), `BG_AMB` (llanura ámbar con luciérnagas para la minihistoria), `LLJS` (viento en pasto/palmas), `WAVES` (ondas de silbido que salen de un punto, devuelve `(svg, js)`), `SILM`/`PLACE` (el Silbón con envoltorio `MV`), `TIN(sel,t,out)` (título que entra y sale), `PBOX`.
  - **Lint nuevo W4**: títulos de escenas contiguas que se pisan en el fundido de 0,45 s (la saliente no se apaga ≥ 0,45 s antes del final y la entrante aparece en los primeros 0,5 s); se ignora si los títulos están a > 250 px de distancia vertical. `build.py` ahora llama `_lint.run("compositions", DUR)`.
  - **Trampas nuevas**: (1) `vaquero_jinete()` tiene `i="vq"` por defecto: si animas `#{p}h-vh` hay que pasar `i=f"{p}h"` o el lint da E1; (2) **`check` da `content_overlap` (error) si dos palabras iguales se apilan en la misma posición** aunque una se apague (FIUUU…/CLAC…): usa UN solo `<span>` y vuelve a «pop»ear con un segundo tween; (3) **siluetas oscuras sobre suelo oscuro desaparecen** (perros/caballos negros sobre la llanura): ponlos delante de la luna o con tinte más claro; (4) el rostro de un primer plano va por encima de y≈830 (franja de subtítulos 830–1030): `person(...)` a escala 2.0 con los pies en y≈1340 deja la cara en y≈700–850; (5) la luna puede chocar con el título: aléjala a esquinas (`moon_xy`) al lado opuesto del texto; (6) animales/props que cuelgan (costal) deben bajar lo bastante para que los huesos no toquen el título (tie y≈790 con título en 292); (7) un proyecto nuevo copiado de otro trae su `audio.py` viejo: crea `assets/audio/bed.wav` vacío (`touch`) para que `build.py` no lo ejecute antes de escribir el nuevo, y luego corre `build.py --audio`.
  - **Render**: lanzar con `run_in_background` **del propio Bash tool** (comando directo), nunca `( … ) &` dentro del comando: el render se cancela con `render_cancelled_parent_exited` al terminar el shell.
  - **ElevenLabs**: 700 créditos por toma (1 400 con 2 tomas, toma B elegida). Saldo tras el ep. 6 ≈ 5 103 usados de 35 736 (≈ 30 633 restantes, reinicio ≈ 2027-01-14).
  - Ejemplo completo: `scripts/ejemplos/silbon/` (`build.py` con 42 escenas, `audio.py` con silbido sintético, huesos, látigo, aullidos, relinchos, arpa llanera; `guion.txt`). Render medido: 97,8 s, 75,9 MB, media −17,4 dB, pico −1,8 dB; ≈ 15 min.
- **Episodio 7 (La Candileja, 95,1 s, 42 escenas, guion propuesto por mí y aprobado), lo aprendido**:
  - **Flujo de propuesta repetido** («Sigamos con el episodio 7»): leyenda + guion de 21 líneas (1 274 car.) con gancho «SI VES UNA BOLA DE FUEGO…», minihistoria de la abuela de una finca de Santander (el nieto se burla de la luz, deja la puerta abierta, la luz entra y se queda junto a la cama de la abuela hasta el amanecer; giro: «por primera vez, la abuela le dijo: no») y cierre «¿ya cerraste la puerta?». Se mostró con costo (2 tomas ≈ 1 400 créditos) y se esperó el «sí». Voz: toma A de 2, 693,5 créditos por toma (1 387), 253/253 palabras alineadas, voz 90,3 s sin `el_tighten`; el vídeo dura 95,1 s (`END` = fin de voz + 4,8 s de cola).
  - **MV/MOVE v2 (arregla la trampa más cara de la serie)**: con un solo envoltorio `{i}-mv` y `svgOrigin:"0 0"`, las cadenas/keyframes que mezclan x, y y scale (órbita de la bola alrededor de la finca, crecer + avanzar, entrar por la puerta) dejaban la figura en sitios equivocados. Ahora `MV(i,rig)` = `<g id="{i}-mv"><g id="{i}-sc">rig</g></g>`; `MOVE` tweenea x/y en `#{i}-mv` **sin origen** y scale en `#{i}-sc` con `svgOrigin:"0 0"`; `PLACE` y `ORBIT` (cadena de MOVE; `imm` solo en el primer tramo) se benefician solos. Ya está en la plantilla `scripts/build.py`. Si un `check` avisa `gsap_repeated_fromto_without_baseline` sobre `-mv/-sc` de figuras que crecen con dos MOVE seguidos, es esperable (el primer tramo lleva `immediateRender`).
  - **El fuego como luz** (el protagonista no es un personaje sino una luz): `LIGHT(p,x,y,r,cls,op)` + `FLK(sel,d,...)` (parpadeo determinista) + `FLAME`/`LLM` (llama animada) + `EMBERS` (necesita `brasas(...)` en la escena) + `luz_suelo` (charco de luz sobre el suelo); la llama se apaga/enciende con `OUT`/`ON` y el rostro de la anciana abre los ojos con `EYES_OPEN` (`-ec` cerrados / `-eo` abiertos). `FIRE(p,n)` exige `fireflies(p,n,...)` en la escena (selector `.pXX-ff`) y `EMBERS` exige `brasas`; si faltan, el lint da E1.
  - **Kit de arte nuevo (`art.py`)**: `llama` (bola de fuego con rostro de abuela, `-fa` llama, `-ec/-eo` ojos), `llama_chica`, `luz_suelo`, `brasas`, `corazon`, `jarra` (+ versión rota), `moneda`, `bolsa_monedas`, `zzz`, `globo` (bocadillo de diálogo con cola), `llave`, `cerradura`, `finca` (puerta `{i}-door` que gira con `transformOrigin:"0% 50%"` + `scaleX`, `{i}-in` interior, `{i}-spill` luz que sale, ventanas `{i}-win0/1`), `cuarto` (habitación de madera con ventana `{p}-win`), `cama` (`-head`, `-cov`), `mesita_vela` (`-fl`, `-lg`), `tumba_cruz`, `hamaca` (`-sw`) y `_rostro_abuela`; `TINT["fuego"]`, `PAL["interior"]` y el degradado `{p}-fire` en `defs`. Helpers de `build.py`: `BG_CAMPO` (campo con `DUSK`/`AMBR`/`DAWN`), `ABU`, `NIETO`, `MANO`, `HEARTS`, `PBREATH` (necesita `{i}-body`; la cama solo tiene `-head`/`-cov`), `DOOR`, `ORBIT`, `GIFT`, `XMARK`.
  - **Lint nuevo W5**: cabeza/rostro de un personaje con el centro en y≈830–1060 (franja de subtítulos `.cg`, que tapan y≈830–1030). Se calcula con el `translate/scale` de `{i}-pos` (cabeza ≈ y − 270·escala) y, si la figura va en un envoltorio MV, con los pares y/scale de los tweens `#{i}-mv`/`#{i}-sc` del mismo instante. Estado del ep. 7: 0 errores, 0 avisos (`check`: 0 errores, 0 avisos de craft). La tarjeta/etiqueta de 3 palabras necesita ≥ 1,05 s en pantalla (`line_unread`): entra a ≈ .1 s en escenas de 1,8 s.
  - **Planos de cara bajo los subtítulos**: en la cama (s13, s37–s38) el rostro va a y≈1300+; la abuela de pie en s40 con los pies en y≈1650 (cabeza ≈ 1150) para que el moño no roce el subtítulo; el rostro de la bola de fuego a escala 2.8–3.0 va por debajo de y≈1100.
  - **Audio (`ejemplos/candileja/audio.py`)**: fuego sintético (`crackle` chasquidos, `flame_whoosh` ráfaga, `flare` encendido, `hiss` apagón), `door_slam` + `creak`, `key_turn` + `lock_click` (la llave gira justo en «cerrar/llave»), `glass` (jarra), `rooster`/`cluck`/`chirp` (amanecer), `owl`, `moo`, `snore`, tiple en la minihistoria; huecos de silencio dramático multiplicando la cama por `window(a,b)` (apagón de la bola, «sin hacer ruido» y justo antes del «no.»). Mezcla simulada: pico −1,96 dB, RMS −17,25 dB sin que el limitador interviniera.
  - **Cierre de marca con puerta**: la tarjeta final (s42) dibuja la insignia + la finca en miniatura cuya puerta se cierra a 1,7–1,98 s y la pantalla se funde a negro a `d−2.0` s; el título «¿CERRASTE LA PUERTA?» repite la pregunta de la voz.
  - Render medido: h264 1080×1920 30 fps + AAC, 95,13 s, 76,0 MB, media −17,3 dB, pico −2,0 dB; **≈ 11 min** de render. Saldo ElevenLabs tras el ep. 7: 6 491 usados de 35 736 (quedan 29 245; reinicio ≈ 2027-01-14).
  - Ejemplo completo: `scripts/ejemplos/candileja/` (`build.py` con 42 escenas, `audio.py`, `guion.txt`).
- La referencia de estilo (video de TikTok de leyenda rural): 2D plano 9:16, paleta nocturna, ojos grandes con esclerótica blanca, subtítulos al centro con palabra resaltada, planos amplios con mucha profundidad (copas, hierba, animales). Los vectores "Open Peeps" y similares no son animables: dibujar todo en SVG con rig propio.

## 6. Referencias

- `references/conectores.md` — auditoría de conectores/herramientas gratis (voz, arte, video) y siguiente paso para subir calidad.
- `scripts/` — plantilla completa (art/build/audio/voice/align + guion de ejemplo). Ejemplos vivos: `videos/llorona`, `videos/mohan` y `videos/patasola`.
- `scripts/art.py` ya incluye el **kit de El Mohán** (episodio 2): `mohan_sit/mohan_bust` (rig con tiple, tabaco, garras, ojos que brillan; tinte `sil` = silueta), `hand_rising`, `water_eyes`, `canoe` (con pescador, farol y caña), `net`, `cave` (con luz dorada), `coin_pile/chest/idol/sparkle`, `offerings` (tabaco, sal, aguardiente), `smoke`, `notes`, `clothes`, `whirl`, `boulder`, `hat_float`.
- `scripts/art.py` también incluye el **kit de La Patasola** (episodio 3): `patasola(i,p,x,y,s,flip,tint,eyes,open_)` (un solo pie, ojos de brasa que brillan incluso en silueta, colmillos), `patasola_bella` (la mujer hermosa del engaño), `pat_head/pat_eyes`, `footprint` (la huella de un solo pie), `guadual`, `palma_cera`, `machete`.
- `scripts/ejemplos/candileja/` — `build.py` (42 escenas; **MV/MOVE v2**, `ORBIT`, `DOOR`, `OUT/ON`, `EYES_OPEN`, `LIGHT/FLK/FLAME/EMBERS`, `BG_CAMPO`, `ABU/NIETO`), `audio.py` (**fuego, puerta, llave, vidrio, gallo y gallinas sintéticos**, silencios dramáticos con `window`, limitador automático) y `guion.txt` (1 274 car., guion propuesto y aprobado): plantilla para leyendas de luz/fuego y de interior doméstico.
- `scripts/ejemplos/silbon/` — `build.py` (42 escenas; helpers `BG_LLANO`, `BG_AMB`, `WAVES`, `SILM`, `PLACE`, `TIN`), `audio.py` (**`whistle` silbido sintético**, huesos, látigo, aullidos, relinchos, arpa llanera + maracas, limitador automático) y `guion.txt` (1 287 car., guion propuesto y aprobado): plantilla para leyendas de llanura/sonido (el sonido es el protagonista).
- `scripts/ejemplos/madremonte/` — `build.py` (42 escenas; helpers `BG_BOSQUE`, `SUELO`, `RAYOS`, `VINES`, `SHAKE`, `GROW`, `EYES_ON`, `WORDS_POP`, `BG_ALBA`, `BG_FINCA`), `audio.py` (con **limitador automático**) y `guion.txt` (1 273 car., guion propuesto y aprobado): plantilla de referencia para leyendas de monte/naturaleza con relámpagos y niebla.
- `scripts/ejemplos/sombreron/` — `build.py` (42 escenas, envoltorio `MV`/`MOVE`, `GALLOP`, `SPARKS`, `BG_PUEBLO`), `audio.py` (galope, cadenas, chispas, cantina, dados, tiple ámbar) y `guion.txt` (1 265 car., guion del usuario): plantilla de referencia para escenas con jinete/galope.
- `scripts/ejemplos/patasola/` — `build.py` (42 escenas con minihistoria), `audio.py` (silbido, machete, saltos, tiple, fogón, perros, gallinas) y `guion.txt` (1 246 car.): **plantilla de referencia del formato fijo de 98 s**.
- `scripts/ejemplos/mohan/` — `build.py` (23 escenas, helpers `wt/lw/wk`, `NEAR`, `TITLE_CSS`, `FLOATUP`, `WATER_TOP`, `EYES_AT`, `EMBER_AT`), `audio.py` (tiple Karplus-Strong, burbujas, red, chapoteo, ofrendas, marea, latido) y `guion.txt`.

## 7. La serie «Susurros del Pueblo»

### Formato fijo (decisión del usuario, 2026-12-14; vale desde el episodio 3)

**Duración = la de La Llorona: ≈ 98 s** (rango aceptable 95–100 s; `END` de `timing.json`). El ep. 2 (El Mohán) quedó en 53,6 s y se mantiene así salvo que el usuario pida ampliarlo. **Al final de cada video va una minihistoria.**

| Tramo | Segundos | Narración | Qué lleva |
|---|---|---|---|
| Gancho | 0–4 | 1-2 líneas (~70 car.) | Advertencia/pregunta + texto grande en pantalla (p. ej. «NO PESQUES DE NOCHE») |
| La leyenda | 4–70 | 12-16 líneas (~800 car.) | 8-10 bloques con imagen literal (origen, conflicto, aparición, testigos, clímax) |
| **Minihistoria** | 70–92 | 4-6 líneas (~270 car.) | Micro-relato propio, ver abajo |
| Cierre | 92–98 | 2-3 líneas (~90 car.) | Pregunta al público + «Sígueme para la próxima leyenda» + tarjeta final con la insignia (`branding/susurros-del-pueblo/icono.svg`, copiada a `assets/brand/`) y texto en pantalla de cierre (p. ej. «¿TE ATREVERÍAS?») |

- **Presupuesto de voz**: ≈ 1 250-1 300 caracteres de guion (≈ 1 400-1 450 con etiquetas v4 = créditos por toma). Referencias medidas: La Llorona 1 257 car. → 98,5 s; El Mohán 701 car. → 53,6 s (voz a ≈ 14 car./s). Mide el guion con `len()` antes de gastar créditos y ajusta con `[pause]`.
- **Escenas**: ≈ 36-42 (El Mohán iba a 2,3 s por escena, La Llorona a 3,4 s). Render ≈ 14-17 min para 98 s: lánzalo en background como siempre.
- **Minihistoria** = relato corto y cerrado, de 18-24 s, **ligado a la leyenda del episodio** (un caso que «cuentan» en un pueblo concreto: un pescador, una lavandera, un arriero, una abuela…). Debe tener principio-nudo-giro: la última línea es un remate inquietante que enlaza con la pregunta del cierre. Redáctala con «cuentan que / dicen que»; **no inventes fechas, nombres de personas reales ni datos históricos presentados como ciertos**. Va **antes** del cierre para que lo último que oiga el público sea la pregunta + «Sígueme» (si el usuario la quiere después del cierre, basta con mover las líneas del `guion.txt` y los `SCENE_DEF`).
- **Cómo se distingue en pantalla** (recurso de marca propuesto): tarjeta de título «MINIHISTORIA» de ≈ 1,2 s con la insignia pequeña, y un cambio de luz (p. ej. tono cálido de farol/vela en vez del azul nocturno de la leyenda) con 8-10 escenas de 2-3 s. Misma voz y mismo estilo. Si el usuario prefiere otro look, cámbialo y anótalo.
- `guion.txt`: una línea por unidad; deja la minihistoria como bloque consecutivo para que `SCENE_DEF` la cubra con sus propios `wt/lw/wk`.

### Reglas de la serie

- Mismo formato en cada episodio: gancho de 3-4 s con texto grande en pantalla, bloques de narración con imagen literal, minihistoria, cierre con pregunta + «Sígueme para la próxima leyenda» + tarjeta final con la insignia del canal.
- Cada episodio mejora algo respecto al anterior (ep. 2: kit de arte propio del monstruo, siluetas, texto en pantalla, cortes por palabra, tarjeta final de marca; ep. 3: duración de 98 s + minihistoria). Anota en `CLAUDE.md` qué se mejoró y qué falta.
- Antes de cada voz: `account_get_usage` (plan gratis 10 000 créditos/mes; el contador se reinicia mensualmente y el conector genera 2 tomas por defecto: a ≈ 1 450 por toma, un video de 98 s cuesta ≈ 2 900 con 2 tomas o ≈ 1 450 con 1). Calcula cuántos videos caben antes de generar y avisa al usuario si no alcanza.
