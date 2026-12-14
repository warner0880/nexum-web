#!/usr/bin/env python3
"""Hook UserPromptSubmit: cuando el usuario pide hacer un video, obliga a
invocar primero la skill `leyenda-tiktok-hyperframes`.

Lee el JSON del hook por stdin ({"prompt": "...", ...}). Si el mensaje parece
una peticion de crear/hacer/generar un video (leyenda, mito, cuento, historia,
TikTok, Reel, Short...), imprime un JSON con `additionalContext` que se inyecta
en el contexto del modelo. Si no, no imprime nada (no molesta).

Solo biblioteca estandar, determinista, nunca falla el turno (siempre exit 0).
"""
import json
import re
import sys
import unicodedata

SKILL = "leyenda-tiktok-hyperframes"

CONTEXT = (
    "REGLA DEL PROYECTO (hook automatico): el usuario esta pidiendo hacer un video. "
    f"ANTES de planear, escribir codigo o llamar a cualquier otra herramienta, invoca la skill "
    f"`{SKILL}` con la herramienta Skill y sigue su flujo completo (guion -> voz ElevenLabs "
    "'Lazaro' -> escenas SVG 2D planas -> subtitulos con palabra resaltada -> audio -> "
    "check/snapshot -> render). Usa el estilo y la voz aprobados (v6, La Llorona) salvo que el "
    "usuario pida otra cosa. FORMATO FIJO DE LA SERIE (desde el episodio 3): duracion ~98 s "
    "(igual que La Llorona) y una minihistoria al final, antes del cierre (ver seccion 7 de la skill). "
    "Si el pedido no es un video narrado/animado de una historia "
    "(por ejemplo, analizar o editar un video que ya existe), dilo en una linea y adapta el "
    "flujo en vez de forzarlo. Responde en espanol."
)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", text)


VIDEO = r"(?:videos?|vids?|reels?|shorts?|tiktoks?|clips?|cortos?)"
STORY = r"(?:leyendas?|mitos?|cuentos?|historias?|relatos?|fabulas?|misterios?)"
# Verbos de "crear/hacer" (formas imperativas, infinitivas y de deseo).
MAKE = (
    r"(?:haz|hazme|hacer|hagamos|hacemos|crea|creame|crear|creemos|genera|generame|generar|"
    r"produce|producir|arma|armame|armar|monta|montar|prepara|preparame|preparar|"
    r"elabora|elaborar|realiza|realizar|animar|anima|"
    r"make|create|generate|build|produce|render)"
)
DETERMINER = r"(?:un|una|otro|otra|el|la|mas|nuevo|nueva|siguiente|proximo|proxima|este|esta|ese|esa)"

PATTERNS = [
    # "haz/crea/genera ... video" (hasta 8 palabras entre verbo y sustantivo)
    re.compile(rf"\b{MAKE}\b(?:\s+\S+){{0,8}}?\s+{VIDEO}\b"),
    # "quiero / necesito / dame / otro video"
    re.compile(
        rf"\b(?:quiero|necesito|quisiera|dame|dime|pideme|me das|me haces|me creas)\s+"
        rf"{DETERMINER}\s+(?:\S+\s+){{0,2}}?{VIDEO}\b"
    ),
    # "otro video", "nuevo video", "siguiente video"
    re.compile(rf"\b(?:otro|otra|nuevo|nueva|siguiente|proximo|proxima)\s+(?:\S+\s+)?{VIDEO}\b"),
    # "video de/sobre <historia>" o "<historia> en video / para tiktok"
    re.compile(rf"\b{VIDEO}\s+(?:de|del|sobre|con|acerca de)\s+(?:la\s+|el\s+|una\s+|un\s+)?{STORY}\b"),
    re.compile(rf"\b{STORY}\b(?:\s+\S+){{0,6}}?\s+(?:en|para)\s+{VIDEO}\b"),
]


def wants_video(prompt: str) -> bool:
    text = normalize(prompt)
    if SKILL in text:  # ya invoco la skill a mano (/leyenda-tiktok-hyperframes)
        return False
    return any(p.search(text) for p in PATTERNS)


def main() -> int:
    try:
        data = json.load(sys.stdin)
        prompt = data.get("prompt") or ""
    except Exception:
        return 0
    if not isinstance(prompt, str) or not wants_video(prompt):
        return 0
    json.dump(
        {
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": CONTEXT,
            }
        },
        sys.stdout,
        ensure_ascii=False,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
