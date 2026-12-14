# Memoria del proyecto — nexum-web

> Se carga sola al abrir una sesión en este repo. Actualízala al cerrar cada jornada (fecha de la última puesta al día: **2026-12-14**, tras el episodio 4 «El Sombrerón», con guion entregado por el usuario y el formato fijo de ≈98 s + minihistoria).
> Responder siempre en **español**. Rama de trabajo: `claude/zen-wright-4r157n`. No crear PRs salvo que se pida. Cada commit lleva el pie `Co-Authored-By` + `Claude-Session` que indique el sistema.

## 1. Qué hay en este repositorio (dos frentes independientes)

| Frente | Dónde | Estado |
|---|---|---|
| **Web de NEXUM** (`nexum-analytics-web`): Vite + React 18 + Tailwind + framer-motion, Vercel (`vercel.json`), Supabase (`supabase-setup.sql`), formulario de contacto con Resend (`api/contact.js`). Claves en `.env` (modelo en `.env.example`, nunca se versiona). | `src/`, `api/`, `public/`, `index.html` | Sin cambios en estas sesiones. Último trabajo previo: catálogo de servicios a las 6 divisiones de NexumGlobal. |
| **Canal de TikTok «Susurros del Pueblo»**: leyendas y mitos colombianos en video vertical animado 2D. | `videos/`, `branding/`, `.claude/` | Activo. Ver secciones 2–5. |

## 2. Regla principal: video = skill

- **Cada vez que el usuario pida hacer, crear o generar un video** (leyenda, mito, cuento, historia, TikTok, Reel, Short, «otro video»…), lo PRIMERO es invocar la skill `leyenda-tiktok-hyperframes` (`.claude/skills/leyenda-tiktok-hyperframes/SKILL.md`) y seguir su flujo completo, antes de planear, escribir código o llamar a otras herramientas.
- Se activa por tres capas: hook `UserPromptSubmit` (`.claude/hooks/video-skill.py`, registrado en `.claude/settings.json`, solo vale en este repo), `description` de la skill y esta regla. Si el hook no aparece, aplicar la regla igual. Apagarlo = quitar el bloque `hooks` de `settings.json`.
- Estilo y voz **aprobados por el usuario (v6)**: 2D plano vectorial 9:16, 1080×1920, 30 fps, subtítulos con palabra resaltada, narrador ElevenLabs «Lázaro – Deep Suspense Narrator» (`3amlBWhQrrewyPfd6zPh`, modelo v4, una sola toma continua). **No cambiarlos salvo que lo pida.**
- **Formato fijo de la serie (decisión del usuario, 2026-12-14; vale desde el episodio 3)**: cada video dura **≈ 98 s, como La Llorona** (95–100 s) y **termina con una minihistoria** (micro-relato de 18–24 s ligado a la leyenda, con giro final) puesta antes del cierre «pregunta + Sígueme para la próxima leyenda». Estructura y presupuesto en `SKILL.md` §7: gancho 0–4 s · leyenda 4–70 s · minihistoria 70–92 s · cierre 92–98 s; ≈ 1 250–1 300 caracteres de guion; ≈ 36–42 escenas. El Mohán (ep. 2, 53,6 s, sin minihistoria) no se rehace salvo que el usuario lo pida.

## 3. Canal y marca

- Nombre elegido: **Susurros del Pueblo**. @ sugerido: `@susurrosdelpueblo` (**sin verificar** que esté libre; desde el contenedor no se llega a TikTok).
- Logo hecho: `branding/susurros-del-pueblo/` → `susurros-del-pueblo-perfil-1024.png` (foto de perfil, solo ícono), `susurros-del-pueblo-logo-texto-1080.png` (con nombre), `icono.svg`. Se regenera con `python3 make_logo.py && node render.cjs`. Misma paleta nocturna que los videos; tipografía Oswald (la de los subtítulos).
- Aún no se publicó nada en TikTok. El usuario sube él mismo los videos.

## 4. Videos hechos

- **La Llorona** (`videos/llorona`, 98,5 s, 29 escenas). Versión aprobada **v6**, commit `46b5885`. Los MP4 v2–v6 y `master.wav` están en `.gitignore` (pesan 60+ MB) y **no viven en el repo**: se regeneran con el flujo de la skill. Lo único versionado es la v1 (`la-llorona-tiktok.mp4`); si el contenedor se reinicia, la v6 hay que volver a renderizarla (~13,5 min).
- Pipeline (en `videos/llorona/tools/` y copia reutilizable en `.claude/skills/.../scripts/`): `guion.txt` → voz ElevenLabs (`el_import.py`) → `words.json` con tiempos reales → `build.py` (escenas SVG + GSAP + subtítulos; `art.py` es el kit de personajes, fauna, atrezo y cielos) → `audio.py` (banda sintetizada con ducking) → `check` + `snapshot` → render.
- `scaffold.sh` crea un proyecto nuevo con los scripts; se validó que reproduce el mismo HTML byte a byte.

- **El Mohán** (`videos/mohan`, episodio 2 de la serie, 53,6 s, 23 escenas). Guion del usuario (gancho «NO PESQUES DE NOCHE» → 6 bloques → cierre «¿TE ATREVERÍAS?» + «Sígueme para la próxima leyenda»). Mismo estilo y misma voz Lázaro (v4, 1 toma elegida de 2; costó 771 créditos por toma = 1 542). Novedades: kit de arte propio del Mohán en `art.py` (silueta con tinte `sil`, tiple, humo, ojos bajo el agua, mano con garras, canoa con pescador, red, cueva dorada, tesoro, ofrendas, remolinos), cortes de escena anclados a las palabras (`wt/lw/wk`), texto grande en pantalla, tarjeta final con la insignia del canal y audio con tiple Karplus-Strong. MP4 en `videos/mohan/renders/el-mohan-tiktok.mp4` (git-ignorado, se regenera: `python3 tools/build.py --audio` + render ≈ 8 min). Pendiente de validar por el usuario: la voz a oído.

- **La Patasola** (`videos/patasola`, **episodio 3**, ≈98,3 s, 42 escenas; primer video con el **formato fijo de la serie**: gancho «NO SIGAS ESA VOZ» → leyenda → **minihistoria** del arriero que oye la voz de su mujer (tarjeta «MINIHISTORIA», luz ámbar de farol) → cierre «¿Sabrías distinguir su voz de la de quien más quieres?» + «Sígueme para la próxima leyenda» + tarjeta final «¿LA SEGUIRÍAS?»). Guion escrito por mí (1 246 car.) y aprobado por el usuario. Misma voz Lázaro (v4, toma B de 2; 2 722 créditos). Novedades: kit de arte propio (`patasola`, `patasola_bella`, huella de un pie, guadual, palma de cera, machete), ojos de brasa que brillan en silueta, transformación bella→monstruo, planos extremos (colmillos, ojos), cámara con zoom a la huella, audio con silbido, machete, saltos, tiple y fogón. Commit del trabajo: `9019c9e`. Render final medido: h264 1080×1920 30 fps + AAC, 98,27 s, 68,7 MB, media −17,0 dB, pico −1,3 dB (entregado al usuario). MP4 en `videos/patasola/renders/la-patasola-tiktok.mp4` (git-ignorado; se regenera con `python3 tools/build.py --audio` + render ≈ 15 min). **El usuario lo vio y dijo que «quedó perfecto» (2026-12-14): estilo, voz y formato de 98 s + minihistoria quedan validados para la serie.** Ejemplo reutilizable en `.claude/skills/leyenda-tiktok-hyperframes/scripts/ejemplos/patasola/`.

- **El Sombrerón** (`videos/sombreron`, **episodio 4**, 97,3 s, 42 escenas; mismo formato fijo: gancho «NO MIRES ATRÁS» → leyenda → **minihistoria** del hombre del Viejo Caldas que se jugó el mercado a los dados (tarjeta «MINIHISTORIA», luz ámbar de farol, pelo que se vuelve blanco) → cierre «¿LE CONTESTARÍAS?» + «Sígueme para la próxima leyenda» + tarjeta final). **El guion lo entregó el usuario y se usó sin cambios** (23 líneas, 1 265 car.). Misma voz Lázaro (v4, toma A de 2; 718 créditos por toma). Novedades: kit de arte propio (`sombrero`, `caballo`, `jinete`, `perro_negro` con cadenas, `empedrado`, `calle_fuga`, `cantina`, dados, huellas de casco y perro), galope con chispas sobre empedrado, eclipse con el sombrero, envoltorio `MV`/`MOVE` para animar figuras sin el salto de origen de GSAP, audio con galope, cadenas, cantina, dados y tiple. Commits: `cdac488` (proyecto) y `cc8ab9e` (skill). Render final medido: h264 1080×1920 30 fps + AAC, 97,3 s, 63,9 MB, media −17,4 dB, pico −1,1 dB (entregado al usuario). MP4 en `videos/sombreron/renders/el-sombreron-tiktok.mp4` (git-ignorado; se regenera con `python3 tools/build.py --audio` + render ≈ 14 min). **Pendiente: que el usuario valide la voz a oído y el resultado.** Ejemplo reutilizable en `.claude/skills/leyenda-tiktok-hyperframes/scripts/ejemplos/sombreron/`.

## 5. Trampas y datos operativos (aprendidos a la mala)

- **GSAP + SVG (ep. 4)**: tweenear `x/y/scale` con `svgOrigin:"0 0"` sobre un grupo `-pos` que ya trae `translate(..) scale(s≠1)` desplaza la figura cientos de px (ni `smoothOrigin:false` lo arregla). Solución: envolver el rig en `<g id="{i}-mv">` sin transform (`MV`) y animar ese envoltorio con `MOVE`. Un título de 2 líneas a 112 px necesita `line-height:1.18` o `check` da `content_overlap` (error).
- **GSAP + SVG**: el origen por defecto es el centro del bbox (usa `svgOrigin:"0 0"` si animas `x` en grupos con `scale≠1` o volteados), y un tween de `x`/`y` pisa el `translate(...)` del grupo (anima solo `opacity` o anida un `<g>`). Los subtítulos tapan y≈830–1030. No versionar `renders/snap*/` (ya ignorados).
- **Render**: ≈13,5 min para 98 s (Patasola: ≈15 min). Lanzar con Bash `run_in_background: true`. Mientras renderiza NO tocar `index.html`, `compositions/` ni `assets/audio` (git add/commit sí se puede).
- **CLI de HyperFrames**: `node /home/user/nexum-web/.agents/skills/hyperframes/scripts/plugin-cli.mjs <check|snapshot --at t1,t2 --output DIR|render -o archivo --skill hyperframes>`. `snapshot` **no** acepta `--skill`. Correr `check` tras cada cambio y **mirar los fotogramas** de lo editado antes de renderizar.
- **Reglas de composición**: `class="clip"` + `data-start`/`data-duration`; `window.__timelines[id]`; usar `fromTo` (no `from`); nada de `repeat:-1` ni `Math.random()`; zona segura vertical para texto y personajes: y entre 288 y 1248. Rigs: `<g transform=translate><g id=…>` y rotar el grupo interno con `svgOrigin:"0 0"`.
- **Fundido entre escenas** (arreglado en el ep. 2 y en la plantilla de la skill): `#root` de cada escena transparente + pistas alternas (1/5) en los hosts; antes cada corte caía a negro.
- **Voz / créditos**: la cuenta de ElevenLabs ahora es **plan «starter»** (límite 35 736 car./mes; antes era gratis con 10 000). Una toma de ≈1 265 car. cuesta **718 créditos** (El Sombrerón: 2 tomas = 1 436). Estado al 2026-12-14: **≈2 275 usados de 35 736, quedan ≈33 400; se reinicia ≈2027-01-14** (confirmar con `account_get_usage` antes de la próxima voz). Con ≈720 por toma caben decenas de episodios más; el conector genera 2 tomas por defecto (se puede elegir la mejor). La transcripción con `eleven_scribe_v1` cuesta 0. Respaldo gratis y local: Piper. Los tiempos por palabra salen de ElevenLabs, no de Whisper-tiny (no daba marcas de tiempo). **Consultar `account_get_usage` antes de cada video.**
- **No se puede escuchar audio** desde aquí: solo se miden niveles (media −16,3 dB, pico −1,1 dB) y tiempos. Pedir al usuario que valide la voz de cada video nuevo oyéndola.
- **Red del contenedor**: el host `elevenlabsusercontent.com` se permitió en el entorno personal «Yo» (el usuario lo aprobó); `at.adobe.com` sigue bloqueado.
- **Node en este repo**: el `package.json` raíz es `"type": "module"`; los scripts sueltos de Node van como `.cjs`.
- Conectores usados y auditados: ElevenLabs (verificado). Adobe/Figma/Canva etc. están anotados en `.claude/skills/leyenda-tiktok-hyperframes/references/conectores.md`.

## 6. Privacidad

- No poner el correo ni datos personales del usuario en llamadas a servicios externos, URLs ni archivos del repo. Ninguna clave en el repositorio: ElevenLabs va por conector; usar `request_credential` si hiciera falta otra.

## 7. Pendiente / próximos pasos

1. Usuario: validar a oído la voz y el ritmo de **El Sombrerón**; comprobar que `@susurrosdelpueblo` está libre, subir la foto de perfil y publicar La Llorona v6, El Mohán, La Patasola y El Sombrerón.
2. Preparar bio, descripción tipo y hashtags del canal (se ofreció, falta hacerlo).
3. **Episodio 5**: el usuario trae el guion base (como en el ep. 4) o lo escribo yo. Ideas sin elegir: Madremonte, Hombre Caimán, El Dorado, La Mohana… La serie mantiene el formato (gancho de texto, bloques con imagen literal, **minihistoria final**, cierre con pregunta + tarjeta de marca) con **duración ≈ 98 s**, y debe mejorar algo en cada episodio. Pedir «haz un video de …» activa la skill sola.
4. Decidido por el usuario (2026-12-14): **El Mohán se queda como está** (53,6 s, sin minihistoria).
5. Opcional: mejorar la voz con pausas y énfasis por escena si el usuario la siente plana; sumar un sello de marca (logo pequeño) en el cierre de los videos; el aviso `GSAP target  not found` (2 objetivos vacíos, inofensivo) del `check` del ep. 4 sin localizar.
