# Episodio 24 — El Relámpago del Catatumbo (duodécimo y último de Venezuela) · PENDIENTE DE APROBACIÓN

**Registro de narración: NO TERROR** (asombro y ternura). Abre con `[curious]`, sin susurro ni suspenso; `[warmly]` en los cocuyos y en la minihistoria, `[softly]` en las almas y en «se estaban apagando», `[warmly]` en la pregunta final. Sin capa «sting».

**Voz:** Lázaro (v4), sin cambios. **Formato:** FHD 1080×1920, ≈ 95–98 s, 18 líneas, **1348 car.** (sin etiquetas), 249 palabras.
**Costo estimado:** ≈ 730–750 créditos por toma (ritmo de los ep. 22 y 23) → **≈ 1 480 con 2 tomas**. `account_get_usage` (2026-12-23): 31 111 usados de 35 736 → quedan 4 625; tras la voz ≈ 3 150. Reinicio ≈ 2027-01-14.

## Guion

1. Hay un relámpago que vuelve siempre al mismo lugar. Y una vez… no volvió.
2. Es el relámpago del Catatumbo, al sur del lago de Maracaibo, en Venezuela. Ningún otro lugar del planeta tiene tantos.
3. De lejos se ve, pero no se oye. El cielo parpadea… en silencio.
4. Mucho antes de que alguien lo midiera, los pueblos de esa tierra ya sabían contarlo.
5. Dicen que, para los barí, no es una tormenta. Son cocuyos.
6. Millones de cocuyos que se juntan cada noche para honrar a los padres de la creación.
7. Uno solo apenas alumbra una hoja. Todos juntos encienden el cielo.
8. Los wayuu y los yukpa lo cuentan de otra manera: son las almas de los muertos, que siguen brillando.
9. Unos ven gratitud. Otros, a quienes ya se fueron.
10. Y los navegantes, perdidos en la noche, veían un camino. Lo llamaron el Faro de Maracaibo.
11. Pero en 2010, en plena sequía, el faro dejó de verse. Pasaron semanas.
12. Cuentan que en un pueblo de casas sobre el agua, una niña guardaba cocuyos en un frasco, para no dormir a oscuras.
13. Cuando el cielo se apagó, su frasco era la única luz. Todos querían verlo, y ella lo abrazaba: «Son míos».
14. Hasta que una noche notó que ellos también se estaban apagando.
15. Salió al borde de su casa… y abrió el frasco. Los cocuyos subieron, uno por uno, hacia el monte.
16. Y allá lejos, sin hacer ruido, el cielo… parpadeó.
17. Y tú… ¿qué luz tienes guardada?
18. Sígueme para la próxima leyenda.

Tramos: gancho (L1) · leyenda (L2–L11) · **minihistoria** (L12–L16, ficción mía, espejo de la versión de los cocuyos) · cierre (L17–L18). El gancho deja una pregunta abierta («no volvió») que se responde en L11 y se resuelve en L16; «sin hacer ruido» (L16) recoge el «en silencio» de L3.

## Textos en pantalla previstos

«UNA VEZ… NO VOLVIÓ» (gancho) · «CATATUMBO» · «EN SILENCIO» · «COCUYOS» · «TODOS JUNTOS» · «LAS ALMAS» · «FARO DE MARACAIBO» · «2010» · «SON MÍOS» · cierre «¿QUÉ LUZ GUARDAS?» + tarjeta de marca (insignia + un frasco abierto del que sale un cocuyo y, al fondo, un destello).

## Qué es fuente y qué es mío

- **Aparece en varias fuentes:** los cocuyos que se reúnen cada noche para rendir homenaje a los padres de la creación; los yukpa y los wayuu, que ven los espíritus de los muertos; el nombre «Faro de Maracaibo» y su uso como guía de navegantes; que de lejos se ve sin oírse; que el lago de Maracaibo encabeza las mediciones de rayos por satélite.
- **Atribución dudosa:** muchas páginas atribuyen lo de los cocuyos a «la etnia wari», otras a los barí, y casi todas repiten la misma frase. No encontré una fuente etnográfica directa. El guion dice «Dicen que, para los barí…».
- **2010:** el Guardian (reproducido en otros sitios) contó que el relámpago faltó unas seis semanas por la sequía de El Niño, y un pescador de Congo Mirador dijo que los guiaba de noche como un faro y que lo extrañaban. Un centro de la Universidad del Zulia sostuvo que no desapareció, solo se veía menos. Por eso el guion dice «dejó de verse».
- **Omitido a propósito:** que el relámpago delató a Francis Drake en 1595 (muy repetido, pero desmentido: Drake no atacó Maracaibo y el resplandor del poema de Lope eran barcos ardiendo en San Juan); que no produce truenos (sí los produce, no llegan lejos); los «400 km»; las cifras de noches al año (van de 140 a 297 según la fuente); la versión del dios Maleiwa enfurecido; los nombres «Catatumbari» y «Casa del trueno» (las traducciones no coinciden); Cínera y la princesa Zulia (otra leyenda).
- **Mío (narrativo):** «uno solo apenas alumbra una hoja», «unos ven gratitud; otros, a quienes ya se fueron» y **toda la minihistoria**.
- Las páginas completas están bloqueadas en la red del contenedor: todo sale de resúmenes de búsqueda.

## Imagen y cuidados

- **Destellos seguros:** el episodio está lleno de relámpagos, y los parpadeos rápidos a pantalla completa pueden afectar a personas con epilepsia fotosensible. Destellos suaves, de menos de 3 por segundo, dentro de las nubes y sin fundir la pantalla a blanco.
- Los barí, los wayuu y los yukpa se dibujan como pueblos vivos, con ropa sobria y sin adornos inventados; las almas, como luces cálidas sobre el agua, nunca como fantasmas.
- Se reutilizan `AGUA` y `curiara` (ep. 22) y las luciérnagas; nuevos: pueblo de palafitos, tormenta con relámpago dentro de la nube, cocuyo, frasco con cocuyos, niña, faro de luz sobre el lago.

## Mejoras previstas sobre lo que falló en el ep. 23

- **Texto que vive muy poco en pantalla** (s40, «NO ERA POR ÉL», 1,09 s): solo lo detectó el `check` completo, que tarda ≈ 4 min y hubo que repetir. Se añade al lint (que corre en segundos) la cuenta de palabras contra tiempo visible.
- **Render:** el video entero usó 1 solo proceso de captura. Se mide un tramo corto con 2 antes del render final.

## Fuentes consultadas (resúmenes de búsqueda)

- Wikipedia, «Relámpago del Catatumbo»: https://es.wikipedia.org/wiki/Rel%C3%A1mpago_del_Catatumbo y https://en.wikipedia.org/wiki/Catatumbo_lightning
- Crónicas de Cúcuta, n.º 876: https://cronicasdecucuta.blogspot.com/2016/01/876-relampagos-del-catatumbo.html
- Universidad de Carabobo (FACYT), «El Relámpago del Catatumbo»: https://www.facyt.uc.edu.ve/portal/relampago/6.Divulgacion/capituloV.doc
- Yahoo Noticias (cosmogonía barí): https://es-us.noticias.yahoo.com/relampago-del-catatumbo-el-espectacular-fenomeno-atmosferico-120415401.html
- The Guardian, 2010, reproducido en Sott.net: https://www.sott.net/article/204275-Drought-extinguishes-Venezuelas-lightning-phenomenon
- Tiempo.com (BBC, 2010): https://www.tiempo.com/ram/9303/desaparece-el-relmpago-del-catatumbo/
- Barinas.net.ve (postura de la Universidad del Zulia y récord Guinness): https://www.barinas.net.ve/noticias/relampago-del-catatumbo-libro-guinness-records
- Mental Floss (Drake, desmentido): https://www.mentalfloss.com/science/weather/catatumbo-lightning-storm-facts
- Osprey Expeditions (el trueno a distancia): https://ospreyexpeditions.com/catatumbo-lightning-interesting-facts/
