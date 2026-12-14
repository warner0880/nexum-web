# Auditoría de conectores y herramientas (voz, personajes, video)

Estado a 2026-12-14, desde un contenedor cloud de Claude Code con red restringida. "Verificado" = lo probé; "no verificado" = lo leí en la descripción del conector y no lo ejecuté.

## Ya conectados en la cuenta (no hay que instalar nada)

| Conector | Para qué podría servir | Resultado |
|---|---|---|
| Adobe `media_enhance_speech` | Separa voz limpia / fondo / reverb de un audio | **Bloqueado**: pide subir el archivo a `at.adobe.com` y la red del contenedor lo rechaza (403). Para una voz sintética ya limpia la ganancia esperada es pequeña. Si el dueño del entorno permite ese host (y el de descarga que devuelva), se puede probar con un segmento. No verificado el costo/plan. |
| Figma `generate_vector_illustration` / `generate_image` | Ilustraciones o personajes generados | **De pago** (consumen créditos de IA de Figma) y requieren archivo + `create_session`. No se usó. Si se usa, avisar al usuario. |
| Canva `generate-image`, `remove-background`, `create-video` | Imágenes generadas, recortes | Trabajos asíncronos; resultados se descargan de dominios de Canva que no están en la lista de la red. No verificado. |
| Gamma `generate_image` | Imágenes | No verificado; orientado a presentaciones. |
| HyperFrames by HeyGen (`compose`) | Componer video hospedado | **Deshabilitado para agentes locales** (Claude Code). Se usa la CLI local + skills. |
| OpusClip | Cortes/subtítulos de video existente | No aplica a video generado desde cero. |

## Candidatos del registro de conectores (requieren que el usuario los conecte en claude.ai → Conectores)

Precio y plan gratuito **no verificados** en todos.

- **Speko** — "llamadas, transcribir audio y narrar texto": candidato para voz *y* para tiempos por palabra reales.
- **ElevenLabs** — la descripción habla de gestionar agentes de voz (ElevenAgents); puede no exponer TTS simple. Comprobar sus herramientas tras conectar.
- **Stewdio** — motion graphics por descripción con editor visual (arte/animación).
- **Picsart Media Studio** — efectos, looks, presets de movimiento, animación de texto.
- **VideoDB**, **Cardboard**, **Tella**, **Riverside** — edición de video y subtítulos; sirven para postproducción, no para generar escenas.

## Alternativas locales/gratis (GitHub, PyPI, npm sí están permitidos)

- Voces Piper adicionales del release `tts-models` de sherpa-onnx: `es_MX-ald-medium`, `es_ES-davefx-medium`, `es_ES-sharvard-medium`, `es_AR-daniela-high`. Comparar a oído.
- Alineación forzada real (en vez de `align.py`): necesita un modelo ASR/CTC en español con timestamps por token. Whisper-tiny de sherpa-onnx se probó: el export de GitHub **no trae salidas de atención** (sin timestamps) y su transcripción en español es mala. Alternativa viable: exportar Whisper con atención o usar un modelo de transductor español con timestamps (no encontrado en los releases consultados).
- Piper expone duraciones por fonema internamente (`w_ceil`): se podría exponer como salida del grafo ONNX y mapear fonemas→palabras con espeak para tener alineación exacta; no implementado.

## Siguiente paso recomendado para subir calidad

1. Conectar Speko o un motor TTS neuronal y regenerar la voz con `voice.py --from-dir`.
2. Ampliar `art.py`: animales (vacas, caballos, perros), vestuario variado, texturas de suelo, copas de acacia detalladas; es lo que más separa el resultado de la referencia.
3. Si hay presupuesto de créditos: generar fondos/personajes vectoriales con Figma y vectorizarlos/rig en SVG propio.
