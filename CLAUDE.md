# Reglas del proyecto

## Videos

- **Cada vez que el usuario pida hacer, crear o generar un video** (leyenda, mito, cuento, historia, TikTok, Reel, Short, "otro video"…), lo PRIMERO es invocar la skill `leyenda-tiktok-hyperframes` con la herramienta Skill y seguir su flujo completo, antes de planear, escribir código o llamar a otras herramientas.
- Un hook `UserPromptSubmit` (`.claude/hooks/video-skill.py`, registrado en `.claude/settings.json`) recuerda esta regla automáticamente; si el hook no aparece, aplicar la regla igual.
- Estilo y voz aprobados: versión v6 de `videos/llorona` (2D plano vectorial 9:16, narrador ElevenLabs "Lázaro – Deep Suspense Narrator", subtítulos con palabra resaltada). No cambiarlos salvo que el usuario lo pida.
- Responder siempre en español.
