---
name: leyenda-tiktok-hyperframes
description: Hacer un video vertical 9:16 de una leyenda, mito o cuento en español para TikTok/Reels con HyperFrames - guion, voz narradora local y gratis (Piper), ilustración vectorial 2D plana con personajes animados, subtítulos con palabra resaltada sincronizados, banda sonora sintetizada con ducking, revisión por fotogramas y render. Usar cuando pidan "video de una leyenda/mito/historia para TikTok", un video narrado animado en 2D, o repetir el estilo de La Llorona (videos/llorona).
---

# Leyenda animada para TikTok con HyperFrames

Pipeline reproducible y **100 % local/gratis** que produjo `videos/llorona` (99 s, 29 escenas, 1080x1920, 30 fps).
Antes de escribir composiciones, carga también `/hyperframes` (contrato de render) y `/hyperframes-cli`.

CLI: `node <repo>/.agents/skills/hyperframes/scripts/plugin-cli.mjs <comando>` (en este repo; ver `hyperframes/references/plugin-installation.md`).

## 0. Qué se obtiene y qué NO

| Pieza | Estado | Nota |
|---|---|---|
| Voz | Piper `es_MX-claude-high`, local | Buena y clara, pero sintética. Para voz realmente humana: motor externo vía `voice.py --from-dir` (ver §3) |
| Subtítulos | Tiempos por palabra alineados contra la envolvente de energía del audio (`align.py`) | Precisión ~±100 ms; no es alineación forzada fonética |
| Arte | SVG codificado: personajes con rig (ojos que parpadean, caminar, balanceo), parallax, niebla, luciérnagas, tinte nocturno, grano, viñeta | Plano y geométrico; no llega al detalle de ilustraciones pintadas |
| Audio | Sintetizado con numpy (pads, viento, río, grillos, lluvia, pasos, latido, gritos) con ducking bajo la voz | Nunca se escuchó en la sesión de origen: **revisar niveles con ffmpeg**, no a oído |

## 1. Flujo (en orden)

```
scaffold.sh videos/<nombre>          # copia scripts a <proyecto>/tools y crea package/meta
tools/guion.txt                      # 1 línea = 1 unidad de narración (≈ 2-5 s)
python3 tools/voice.py               # Piper (o --from-dir DIR con otro motor) -> assets/audio/seg/NN.wav + tools/voice.json
python3 tools/align.py               # -> tools/words.json (tiempos por palabra)
python3 tools/build.py --audio       # -> index.html, compositions/*.html, assets/audio/{voice,bed}.wav, tools/timing.json
<cli> check                          # 0 errores obligatorio; revisar warnings
<cli> snapshot --at t1,t2,...        # mirar los fotogramas (contact-sheet.jpg) ANTES de renderizar
<cli> render -o renders/<n>.mp4 --skill hyperframes   # ~14 min para 99 s en GL por software
```

Render: lánzalo con `run_in_background` del propio Bash tool. Un `nohup ... &` se cancela cuando termina el shell padre (`render_cancelled_parent_exited`). **No reconstruyas ni toques `compositions/`, `index.html` ni `assets/audio` mientras renderiza.**

Dependencias: `pip install "sherpa-onnx<2" numpy scipy soundfile` (sherpa-onnx 2.x quitó el frontend espeak: error `phoneme_codepoints is empty`). Modelo de voz: descargar `vits-piper-es_MX-claude-high.tar.bz2` del release `tts-models` de k2-fsa/sherpa-onnx en GitHub a `~/.cache/piper/` (HuggingFace suele estar bloqueado).

## 2. Cómo adaptar a otra leyenda

1. **Guion** (`guion.txt`): 18-24 líneas. Estructura probada: gancho/advertencia → origen → conflicto → tragedia → aparición → encuentro con un testigo → clímax de terror → cierre con regreso al presente ("aún se oye…"). Frases clave más lentas (índices en `voice.py`, `GAP` en `build.py`).
2. **`SCENE_DEF`** en `build.py`: lista `(id, línea, fracción)`; **una escena nueva cada 2-4 s** y que ilustre literalmente lo que dice la narración (nada de planos genéricos). Los tiempos de escena salen de la duración real del audio.
3. **Escenas** `sNN()`: cada una arma `svg + js` y llama `wrap(p, svg, js, html, css)`. Fondos reutilizables: `BG_NIGHT` (cielo/estrellas/luna/montañas/colinas/río + marco de copas y murciélagos opcionales). Personajes: `person()`, `child()`, `llorona()`, `mule()`; extender `art.py` para nuevos (animales, trajes).
4. **Motion en cada escena**: cámara (`CAM`), parallax (`PAR`), niebla, reflejos, balanceo (`SWAY`), parpadeo (`BLINK`), caminar (`WALK`). Una escena estática se nota.
5. `python3 tools/build.py --audio` y revisar con snapshot **cada** escena (usa `snapshot --at` con un instante dentro de cada una).

## 3. Voz: motores y qué se verificó

- **Local (por defecto)**: Piper `es_MX-claude-high` vía sherpa-onnx; parámetros `noise_scale=0.72 noise_scale_w=0.9`; masterización ffmpeg (recorte de silencios, EQ cálido, compresión, mini-reverb, loudnorm -16 LUFS). Kokoro (`hyperframes tts`, voz `ef_dora`) también funciona pero suena menos natural.
- **Motor externo** (mejor realismo): generar un archivo por línea del guion con el motor que tengas (ElevenLabs, Speko, grabación propia) en `DIR/01.mp3 … NN.mp3` y correr `python3 tools/voice.py --from-dir DIR [--dry]` (`--dry` = sin eco/EQ añadidos). Después `align.py` y `build.py --audio` como siempre.
- Conectores del catálogo de Claude evaluados (ver `references/conectores.md`): ninguno gratis y ya conectado servía para voz; **Adobe Enhance Speech** no es utilizable desde el contenedor porque `at.adobe.com` está bloqueado por la red.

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
- Bloqueos de red típicos: huggingface.co (Whisper/Parakeet/clonación de voz), vt.tiktok.com (subir el MP4 de referencia), cdn.jsdelivr.net, hosts de muchos MCP.
- La referencia de estilo (video de TikTok de leyenda rural): 2D plano 9:16, paleta nocturna, ojos grandes con esclerótica blanca, subtítulos al centro con palabra resaltada, planos amplios con mucha profundidad (copas, hierba, animales). Los vectores "Open Peeps" y similares no son animables: dibujar todo en SVG con rig propio.

## 6. Referencias

- `references/conectores.md` — auditoría de conectores/herramientas gratis (voz, arte, video) y siguiente paso para subir calidad.
- `scripts/` — plantilla completa (art/build/audio/voice/align + guion de ejemplo). Ejemplo vivo: `videos/llorona`.
