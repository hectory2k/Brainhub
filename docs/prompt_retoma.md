# BrainHub — Prompt de Retoma

## Bloque pegable (inicio de chat nuevo)

> 🚨 PROTOCOLO DE INICIO (obligatorio ANTES de diagnosticar o tocar):
>   1. Correr `git log --oneline -15` y `git status`.
>   2. Leer docs/prompt_retoma.md COMPLETO (no solo el bloque pegable).
>   3. Leer BITACORA.md (últimas 100 líneas).
>   4. Contrastar el "próximo" del retoma con los commits recientes.
>   5. Si hay divergencia → PARAR, sincronizar retoma, después trabajar.
>
> Lección: "El retoma es deuda. Verificar contra git log al iniciar."
> Incidentes registrados: Bug #4 (duplicado), Bug #5 (fantasma),
> Bug #8 (chunker ya integrado, creímos huérfano).
>
> Soy Héctor, traumatólogo y desarrollador. Trabajo en BrainHub, un
> ecosistema de NLP local-first que corre en Termux/Android (Moto G56,
> Python 3.14, DuckDB CLI 1.5.5, bm25s). Procesa YouTube, PDFs, GitHub y webs,
> y genera análisis estructurados + RAG sobre Ollama local.
>
> Reglas: KISS, local-first, frugal. Sin Docker, sin cloud, sin APIs externas.
> No agregar features que no resuelvan un bug. Diagnóstico con evidencia
> antes de tocar. Documentar en BITACORA.md y docs/aprendizaje.md.
>
> Estado: v7.2.5, 103 analysis, 137 tests, RAG con chunks + BM25 + timestamps (puente minuto→chunks validado).

> ✅ Hecho reciente (2026-12-28): Fix bug duplicación "Transcript_" en búsqueda VTT.
>    - `analisis_completo_v6.5.py` línea 1060: usaba `video_id` (nombre completo) en lugar de `_video_id_citas` (ID 11 chars).
>    - Fix: extraer `youtube_id_vtt = _video_id_citas` antes de construir nombre VTT.
>    - Validación: alineador ejecutado en `Ruws8tPdrC4`, 5/5 chunks anclados con timestamps.
>    - Anomalías detectadas (deuda técnica): `posicion = NULL` en chunks, `t_inicio = t_fin` (alineador no calcula rango).
>    - Backup: `analisis_completo_v6.5.py.PRE_VTT_FIX_20261228`.

> Modelo LLM: qwen2.5:1.5b (~97s/prompt en batch, CPU ARM).
> Backup: scripts/brainhub_backup.sh.
>
> ✅ Hecho reciente (2026-12-28 09:45): Fix Bug #11 aplicado y validado.
>    - `analisis_completo_v6.5.py`: `_texto_para_chunker` movido FUERA de los try (scope garantizado) +
>      `texto_limpio=_texto_para_chunker` en `extractor_citas.extraer()`. Commit: `125f0c0`.
>    - Validación `sn7-6nkFgms`: `n_chunks` 20 → 20 (sin cambio), `n_citas` **1 → 10**,
>      `len` de cita 54,938 (texto entero) → 824/821/853 (chunks de ~2-3 oraciones),
>      score promedio 79.67 → 51.0 (ranking real, 10 citas con scores variados).
>    - Backup: `analisis_completo_v6.5.py.PRE_BUG11_20261215_1423`.
>    - Diagnóstico y docs: commit `b8dae1b` (BITACORA + aprendizaje + retoma).

> ✅ Hecho reciente (2026-12-15 14:19): Diagnóstico Bug #11 — ExtractorCitas no recibe texto punteado en ASR.
>    - Análisis de `sn7-6nkFgms` (Napoleon Hill, 54,939 chars, 1,521 líneas, 0 puntos) post-fix `2b2cd74`
>      (Dec 15 08:38 vs commit Dec 13 23:56) dio 20 chunks de análisis (correcto, `max_oraciones=10`)
>      pero 1 cita de 54,938 chars (texto entero).
>    - Causa raíz: `ExtractorCitas.extraer(texto_limpio=texto_limpio)` (línea ~950) recibe el texto sin puntear;
>      el fix de Bug #10 (`_texto_para_chunker = ". ".join(segmentos_texto)`) se aplicó al chunker de análisis
>      (línea ~930) pero NO al chunker de citas (interno de `ExtractorCitas`).
>    - Evidencia: `chunks` = 20 × ~2,800 chars (max_oraciones=10, 196 segmentos / 10 ≈ 20).
>      Cita única = 54,938 chars = texto entero (Chunker interno con max_oraciones=3 → 1 chunk).
>    - Fix propuesto (pendiente de aprobación): definir `_texto_para_chunker` fuera de los try + cambiar
>      `texto_limpio=texto_limpio,` → `texto_limpio=_texto_para_chunker,` en `extractor_citas.extraer()`.
>    - Deuda nueva: `AUTOAYUDA` ausente en `diccionario_nichos.json`; "maestra" = "mente maestra" (Master Mind).
>    - Relación con próximo único (B): patrón Bug #8 repetido → auditar TODOS los consumidores del `Chunker`.

> ✅ Hecho reciente (2026-12-13 23:30): Fix segmentador + chunker para ASR sin puntuación.
>    - Bug #9: `yA_SIzOsdeE` (reunión ATOBA, 63K chars) daba 1 segmento, 1 chunk, sentimiento 94.40.
>      Causa: `re.split(r'(?<=[.!?])\s+')` sin puntuación en transcripts ASR.
>    - Bug #9b: `3GymExBkKjE` (263K chars, 7 oraciones, 37K chars/oración) tampoco se segmentaba.
>      Fix: umbral doble `if len(oraciones) < 5 or promedio_chars > 500:` → segmentar por líneas.
>    - Bug #10: chunker recibía `texto_limpio` sin puntuar → 1 chunk. Fix: `". ".join(segmentos_texto)`.
>    - Validación: `yA_SIzOsdeE` 1→225 segmentos, `3GymExBkKjE` 7→948 segmentos.
>      `bgFehR2SAO8` sin regresión. Commit: `2b2cd74`.
>    - Lección: transcripts de YouTube Live (ASR) no tienen puntuación. Medir chars/oración.

> ✅ Hecho reciente (2026-12-13 22:00): Fix tokenizador numérico + sección patrones_tecnicos.
>    - 2026-12-13: Bug detectado procesando video PRP (`21a4ixMjLhQ`, UMEDLA).
>      - Causa raíz: `re.findall(r'\b[a-z]{3,}\b')` en `analisis_completo_v6.5.py:177`
>        descartaba dígitos y unidades (2200 rpm, 12 min, 21G, 6.6 ml).
>      - Fix B1: regex con alternancia preserva palabras Y tokens numéricos.
>      - Fix B3: nueva función `extraer_patrones_tecnicos()` (7 categorías con contexto
>        ±50 chars); sección `patrones_tecnicos` en JSON; tabla en reporte MD.
>      - Validación end-to-end: extrae 2200/2500/1200 rpm, 21G/22G/25G/30G, 6.6ml/2.5ml, 8-12min.
>      - Sin tocar Counter, most_common ni chunker. Commit: `2935c74`.
>    - Lección nueva: scripts de parcheo no idempotentes duplican si el ancla sigue presente.
>      Fix: check de idempotencia al inicio (`if "texto_unico" in src: abort`).

> ✅ Hecho reciente (2026-11-27): Fix `rm -f stopwords.csv` + verificación PDF + BM25 cerrado.
>    - 2026-11-27: Eliminado `rm -f /sdcard/Download/stopwords.csv` de `procesar_paper.sh`.
>      - Redundante: `reconstruir_db.sh` regenera vía `REGEN_STOPWORDS=1` (default).
>      - Riesgoso: si la regeneración fallaba, ofuscaba el diagnóstico. Fix de 1 línea (commit `33def20`).
>    - 2026-11-21: Verificación PDF `/sdcard/Download/` end-to-end con CV real.
>      - `pdftotext` + `descolumnar` + `v6.5` + `documento_8020` OK. Consolidación omitida (DB intacta).
>      - Aclarado: `procesar_paper.sh` está en la raíz del repo, no en `scripts/`.
>    - 2026-11-20: Diagnóstico BM25 cerrado (no aplica).
>      - `bm25s` construye índice en memoria (`buscar_chunks.py:111-115`); `rag_simple.py` reimplementa BM25 on-the-fly.
>      - Sin persistencia → sin desincronización posible.
>    - 2026-11-20: Ruta absoluta de huérfanos documentada (`/sdcard/Download/_evidencia_huerfanos_sin_fuente/`).
>    - 2026-11-25: Idea exploratoria de build remoto llama.cpp Android registrada en `docs/aprendizaje.md`.
>      - Criterio de activación explícito: solo con modelo/benchmark/bug concreto. No es pendiente activo.
>    - (Contexto histórico) 2026-11-12: Saneamiento total de deuda de ingesta y huérfanos.
>    - 2026-11-09: Cierre total de deuda de ingesta.
>      - 3 archivos recuperables inyectados con chunks (1184 chunks nuevos).
>      - 3 JSONs huérfanos archivados en `/sdcard/Download/_evidencia_huerfanos_sin_fuente/` (ruta absoluta, fuera del repo).
>      - DB verificada: 3938 chunks totales, 0 chunks > 2000 chars.
>      - **HITO**: Todos los pendientes del bloque original han sido marcados como [x].
>    - 2026-11-08: Centralización de versiones LLM en brainhub_config.
>      - `brainhub/llm/ollama_client.py` ahora lee `llm.modelo` desde `brainhub_config.json`.
>      - Elimina hardcodeos de `qwen2.5:1.5b` en `abstract_llm.py`, `preguntar.py` y `qa_interactivo.py`.
>      - Deuda residual: scripts Bash legacy aún hardcodean rutas de DB.
>    - 2026-11-08: Test de regresión Bug #8 implementado y validado.
>      - Script `scripts/test_bug8_chunker_pipeline.sh` verifica que el chunker no devuelva 1 chunk gigante.
>      - Previene que deudas de ingesta (como el chunk de 100k) pasen desapercibidas.
>    - 2026-11-08: Mitigación de chunks gigantes en DB e ingesta.
>      - Detectados 138 chunks >2000 chars; caso crítico `Transcript_-RDBMu7BreE_ES_0000_70342690` con 100883 chars.
>      - Ejecutado `scripts/saneador_chunks_grandes.py`; verificación final: 0 chunks >2000 chars.
>      - `scripts/persistir_chunks.py` ahora aplica `asegurar_tamano_chunks(...)` antes del INSERT.
>      - Validación: `python3 -m py_compile scripts/persistir_chunks.py` OK; grep confirma definición y llamada.
>      - Deuda residual: causa raíz del chunk `_0000_` gigante y duplicados `.srt` vs sin `.srt`. (Reindexado BM25: cerrado 2026-11-19, ver pendientes.)
>    - Blindado `reconstruir_db.sh`: ahora preserva la tabla `chunks` (y sus columnas `t_inicio`/`t_fin`) mediante exportación a CSV temporal antes del `rm -f`, y re-importación posterior.
>    - Pipeline de PDFs operativo: `procesar_paper.sh` con fallback inteligente de `descolumnar.py` (si falla, usa texto crudo sin romper el flujo).
>    - Auto-detección SRT/VTT implementada en `alinear_chunks_vtt.py` (convierte comas a puntos en memoria si falta el encabezado WEBVTT).
>    - Ingesta exitosa de paper académico desde Google Drive (bypass de error 400 con curl + user-agent). Sesión de robustez en ingesta y RAG.
>    - Blindado `scripts/procesar` contra trampa de compilación de openai-whisper en Termux.
>    - Versionado `scripts/procesar` (movido de ~/.local/bin al repo con symlink).
>    - `scripts/buscar_chunks.py` adaptado al schema real de DuckDB (chunk_id, video, t_inicio, texto).
>    - `buscar_chunks.py` migrado a subprocess + CLI de DuckDB (evita dependencia de librería Python).
>    - Corregida extracción de YouTube ID (evitar falso positivo con "Transcript_" de 11 chars).
>    - Puente minuto→chunks validado al 100%: video wvMNNDw2sN0 (81 min, 87/87 chunks anclados).
>    - Resuelto conflicto SRT vs VTT: comas→puntos en timestamps mediante micro-script de conversión.
>    - Ingestadas notas de Mg. Daniel Andrés Birchner (Inteligencia y Contrainteligencia).
>    - Q&A interactivo RAG funcional en Termux: `scripts/qa_interactivo.py`.
>      Resuelto timeout/OOM en Android mediante: truncamiento a 800 chars, 
>      `num_ctx: 2048` en Ollama, y streaming como keep-alive de E/S.
>      Test de regresión: `scripts/test_qa_interactivo.sh`.
>    - Hallazgo: Chunk de 100k caracteres en DB (deuda de ingesta sin chunkear).
>
> 📚 Aprendizaje nuevo (2026-12-28):
   - Bug de duplicación "Transcript_" en búsqueda VTT: cuando hay regex de extracción de ID,
     usarlo consistentemente en todo el flujo, no solo en citas semánticas. Patrón Bug #8 repetido:
     "productor y consumidor derivan nombres por separado".
   - Anomalías de chunker/alineador: `posicion = NULL` (chunker no asigna orden) y `t_inicio = t_fin`
     (alineador usa mismo timestamp para 6 palabras de la heurística). Deuda técnica documentada.
>    - Guardia de tamaño en persistencia: subdividir chunks >2000 chars evita OOM/timeout en Android/Ollama.
>      Pero si el chunk gigante es `_0000_`, la causa raíz probable está en el chunker original.
>    - SRT usa comas para milisegundos (`00:00:00,000`), VTT usa puntos (`00:00:00.000`).
>      El alineador falla silenciosamente (0/N chunks) si no se convierte antes.
>    - `yt-dlp` en Termux puede fallar con SSL EOF o Error 429. Fallback robusto:
>      NewPipe (Android) → descarga .srt → conversión a .vtt → pipeline normal.
>    - `--cookies-from-browser chrome` NO funciona en Termux sin root (sandboxing Android).
>      Alternativa: exportar cookies manualmente con extensión del navegador.
>    - `buscar_chunks.py` debe usar subprocess + `duckdb -json` (CLI), no `import duckdb`,
>      porque la librería Python no siempre está instalada pero el CLI sí.
>    - Regex de YouTube ID: priorizar `Transcript_([A-Za-z0-9_-]{11})` antes que
>      patrón genérico, porque "Transcript_" también tiene 11 chars y genera falsos positivos.
>    - LLMs en Android: chunks >10k caracteres causan OOM/timeout. Solución: 
>      truncar a ~800 chars + `"num_ctx": 2048` en Ollama API.
>    - Streaming (`stream: true`) actúa como keep-alive de E/S, evitando que 
>      Android suspenda procesos de Python por "inactividad" durante la generación.
>    - Pre-calentar modelo con curl dummy antes de tareas pesadas evita el pico 
>      de carga en RAM que dispara el OOM Killer.
>    - Patrón de preservación de tablas dinámicas en reconstrucción de DB:
>      1) `COPY (SELECT * FROM tabla) TO 'backup.csv'`
>      2) `rm -f` y recrear schema con `CREATE TABLE IF NOT EXISTS` (incluyendo todas las columnas)
>      3) `INSERT INTO tabla SELECT * FROM read_csv_auto('backup.csv')`
>      Evita pérdida de metadatos enriquecidos (timestamps, estados) que no viven en los JSONs fuente.
>    - `reconstruir_db.sh` ejecutaba `rm -f` de la DB, destruyendo `chunks` con sus timestamps.
>      Fix: exportar a CSV antes del borrado, recrear schema completo, re-importar.
>    - `procesar_paper.sh` tiene fallback inteligente: si `descolumnar.py` falla (PDF de 1 columna,
>      ancho no detectado, demasiadas líneas cortadas), usa el texto crudo de `pdftotext -layout`
>      sin interrumpir el flujo. Nunca rompe el análisis.
>
> 🛠️ Scripts nuevos/actualizados:
>    - scripts/persistir_chunks.py → JSONs a DuckDB (tabla chunks). Usa tempfile para evitar Errno 7.
>    - scripts/buscar_chunks.py → búsqueda BM25 sobre chunks con timestamps y links YouTube.
>    - scripts/alinear_chunks_vtt.py → puente minuto→chunks (heurística 6 palabras, O(N)).
>    - scripts/procesar → orquestador de ingesta (versionado en repo, symlink en ~/.local/bin).
>    - scripts/reconstruir_db.sh → blindado para preservar tabla chunks (t_inicio/t_fin) via CSV temporal.
>    - scripts/qa_interactivo.py → Q&A RAG interactivo con truncamiento defensivo y streaming.
>    - scripts/test_qa_interactivo.sh → test de regresión con guardia de git y timeout.
>
> ⚠️ ESTADO DE PENDIENTES (Única fuente de verdad):
>    - [x] Limpiar firma "Error 500" y blindar ingesta en v6.5.
>    - [x] Mantener 5 chunks contaminados en DB como profilaxis.
>    - [x] Decidir convención de nombres + filtro VigiSalud (migrado con UPDATE en afe13e6).
>    - [x] Integrar persistir_chunks.py al pipeline_db.sh como paso 6.
>    - [x] Migración mínima a brainhub_config.
>    - [x] Limpieza segura de 32 registros pendientes/huérfanos.
>    - [x] Puente minuto → chunks: validado al 100% (wvMNNDw2sN0: 87/87 anclados).
>    - [x] Auto-detección SRT/VTT en alinear_chunks_vtt.py (aplicada y commiteada 2026-11-01).
>    - [x] Test de regresión para Bug #8 (commit 62fab19, script `test_bug8_chunker_pipeline.sh` existe).
>    - [x] Centralizar versiones hardcodeadas en brainhub_config (commit 232676c, `ollama_client.py:24` lee de config).
>    - [x] Reprocesar 6 .txt rotos sin puntuación y 2 JSONs huérfanos (saneados y archivados).
>    - [x] Deuda de ingesta: chunk de 100k caracteres en DB (mitigado: saneamiento DB + guardia en persistir_chunks.py).
>    - [x] Bug #11: ExtractorCitas recibe `texto_limpio` sin puntear en ASR. Fix: `_texto_para_chunker` fuera de los try + `texto_limpio=_texto_para_chunker` en `extraer()`. Commit `125f0c0`. Validado `sn7-6nkFgms` (1→10 citas).
>    - [ ] AUTOAYUDA ausente en `diccionario_nichos.json` (deuda nueva, no bloquea próximo único).
    - [ ] Investigar anomalía `posicion = NULL` en chunks (chunker no asigna orden numérico).
    - [ ] Investigar anomalía `t_inicio = t_fin` en chunks (alineador no calcula rango temporal).
>    - [x] Posible reindexado BM25 (2026-11-20): **no aplica**. `bm25s` construye índice en memoria en cada ejecución (`buscar_chunks.py:111-115`); `rag_simple.py` reimplementa BM25 on-the-fly. Cero persistencia → cero desincronización posible. Diagnóstico con evidencia, no requiere acción.
>
> 🎯 PRÓXIMO ÚNICO: Investigar anomalías de chunker/alineador (posicion=NULL, t_inicio=t_fin) o definir nueva feature.
> **Contexto:** el chunk `Transcript_-RDBMu7BreE_ES_0000_70342690` de 100883 chars fue
> mitigado (saneamiento DB + guardia en `persistir_chunks.py`) pero la causa raíz en el
> chunker original NO fue diagnosticada. Si el chunker sigue vulnerable, puede reaparecer
> con otra fuente.
> **Criterio de done:**
>   - Entender por qué el chunker generó un `_0000_` de 100k chars (diagnóstico puro, sin tocar código).
>   - Si la causa raíz sigue viva → proponer fix con aprobación explícita, backup previo, assert de parcheo.
>   - Documentar en BITACORA.md y docs/aprendizaje.md.
> **🚨 GUARDIA EXPLÍCITA:** Diagnóstico con evidencia antes de tocar pipeline; backup previo si se modifica DB.
> **Plan de arranque (7 comandos de lectura pura):**
>   1. ¿El chunk `_0000_` histórico sigue en DB? ¿Cuál es el más grande hoy? Distribución de tamaños.
>   2. ¿Existe el JSON fuente `Transcript_-RDBMu7BreE_ES_analisis_completo.json`?
>   3. ¿El chunker original tiene guardia de tamaño propia o solo `persistir_chunks.py`?
>

> 🧰 MÉTODOS DE PARCHEO SEGURO (no romper código):
>
> 1. **Siempre hacer backup antes de tocar:**
>    `cp archivo.py archivo.py.PRE_CAMBIO`
>
> 2. **Usar Python con heredoc, no sed ni cat >**
>    - `sed` rompe con caracteres especiales (tildes, >, |, comillas).
>    - `cat >` sobrescribe sin validar.
>    - Python con `assert` valida que el bloque exista antes de reemplazar.
>
> 3.1 **Idempotencia obligatoria:**
>    - Si el parcheo **agrega contenido después de un ancla** (no reemplaza), correrlo dos veces duplica.
>    - `assert count == 1` sobre el ancla protege contra ancla ausente, **no contra doble ejecución**.
>    - Check al inicio del script:
>      ```python
>      if "texto_unico_del_bloque" in src:
>          print("ABORT: ya insertado")
>          sys.exit(1)
>      ```
>    - O usar ancla que desaparezca al parchear (reemplazar en vez de agregar).
>
> 3. **Patrón de reemplazo:**
>    - Definir `viejo` con el texto exacto (incluyendo prefijo `> ` si aplica).
>    - Definir `nuevo` con el texto nuevo.
>    - `assert src.count(viejo) == 1` antes de reemplazar.
>    - `src = src.replace(viejo, nuevo)`.
>    - `p.write_text(src, encoding="utf-8")`.
>
> 4. **Ojo con el prefijo `> ` en bloques Markdown citados.**
>    Las líneas dentro del bloque pegable empiezan con `> `.
>    Si el assert falla con count 0, revisar si falta el `>`.
>
> 5. **Siempre actualizar timestamp:**
>    - Al inicio del bloque: `> ✅ Hecho reciente (YYYY-MM-DD HH:MM):`
>    - Al final del archivo: `Última actualización: YYYY-MM-DD HH:MM`
>
> 6. **Symlink ya configurado:**
>    `~/.brainhub/prompt_actual.md -> ~/proyectos/nlp/docs/prompt_retoma.md`
>    Editar uno = editar el otro. No hace falta `cp`.
>    Después: `retoma` para verificar, `retoma-copy` para copiar al clipboard.
>
> 7. **No tocar el resto del archivo.**
>    El bloque pegable va entre `## Bloque pegable` y `## Fecha`.
>    El alias `retoma` extrae exactamente ese rango.
>
> 8. **Scripts temporales van en `~/temp/`, no en `/tmp/`.**
>    - `/tmp` en Termux/Android no es confiable.
>    - Crear: `cat > ~/temp/script_nombre.py << 'PYEOF'` ... `PYEOF`
>    - Ejecutar: `python ~/temp/script_nombre.py` desde el workdir correcto.

> 9. **Alias no funcionan en `bash -c` no-interactivo.**
>    - Los alias (`analizar`, `procesar`) solo existen en sesión interactiva.
>    - En `nohup bash -c '...'` → `command not found`.
>    - Usar path completo: `python3 ~/proyectos/nlp/analisis_completo_v6.5.py`.
>
> 10. **Procesos largos en Android: `setsid nohup` + notificación `--ongoing`.**
>    - Combo: `termux-wake-lock` + `termux-notification --id X --ongoing` + `setsid nohup bash -c '...'`.
>    - Sin esto: Android mata el proceso a los ~10-15 min.
>    - Con esto: sobrevive incluso cerrando Termux.
>    - Verificar: `pgrep -f nombre_proceso` antes de asumir que murió.
>
> 11. **Deduplicar por hash de contenido, no por nombre.**
>    - `md5sum ~/temp/*_salida_continuo.txt | sort | uniq -w32 -D`.
>    - PDFs de Anna's Archive vienen con `(1)`, `(2)` duplicados.
>    - Detectar antes de analizar, no después.
>
> 12. **Slugify al borde para prevenir "File name too long".**
>    - Límite 255 bytes por componente en ext4/F2FS.
>    - Sufijos `_analisis_completo.json` (23 chars) → stem máx ~80 chars.
>    - Función: `unicodedata.normalize("NFKD")` + `re.sub(r"[^a-z0-9_-]+", "_", s)`.
>
> 13. **`comm` es frágil con Unicode/espacios.**
>    - `comm -23 <(find ...) <(ls ... | sed ...)` falla con ñ, á, ¡.
>    - Alternativa robusta: `while IFS= read -r txt; do ... done < lista.txt`.
>    - Con check explícito: `[ ! -f "$json" ] && echo "$txt" >> pendientes.txt`.
>
> 14. **`Última actualización:` aparece 2 veces en prompt_retoma.md.**
>    - Una en la documentación del punto 5 (formato `YYYY-MM-DD HH:MM`).
>    - Otra en `## Fecha` (formato real `2026-10-11 01:04`).
>    - Editar SOLO la real: regex `Última actualización: \d{4}-\d{2}-\d{2} \d{2}:\d{2}`.
>    - **Test mínimo obligatorio:** `assert len(re.findall(r'Última actualización: \d{4}-\d{2}-\d{2} \d{2}:\d{2}', src)) == 1` antes de guardar.

### 📝 Hallazgos y Ajustes Recientes (2026-10-13)

**1. Incidente: Inyección de "Error 500" en fuentes .txt**
- **Causa**: Basura de Google ("Error 500 (Server Error)!!1500...") inyectada en archivos `.txt` fuente.
- **Impacto**: 5 chunks contaminados en DuckDB (4 en `_en`, 1 en `_es`).
- **Resolución**: Limpieza con regex + backup. Archivos `.txt` saneados.
- **Profilaxis**: Los 5 chunks se mantienen en DB como evidencia forense (no se borran).

**2. Blindaje de Ingesta**
- Guardia de ingesta en `analisis_completo_v6.5.py:694`: rechaza archivos con firma "Error 500 (Server Error)!!1" (transcripciones YouTube mal bajadas). Fuentes ya saneadas en sesión previa.
- Validación obligatoria antes de procesar cualquier `.txt` nuevo.

**3. Lección Aprendida**
- Deduplicar por hash de contenido, no por nombre de archivo (evitar inflado por variantes de idioma falsas).
- Mantener evidencia de errores como casos de prueba permanentes (profilaxis de aprendizaje).

---

### 🔎 Timestamps y nombres (2026-10-13)
- DB real: /sdcard/Download/analisis_consolidado.duckdb (brainhub.duckdb de la raíz era una base vacía).
- ~~`chunks` NO tiene minuto (solo start_char/end_char)~~ → **RESUELTO 2026-11-01**: ahora tiene `t_inicio`/`t_fin` vía `alinear_chunks_vtt.py`. Dos generaciones del pipeline: Transcript_<id>_ES.txt (sin tiempos, alimenta chunks) y yt_lib/yt_transcript.py (jsonl + timestamped en /sdcard/Download/corpus/<id>/), que nadie llama.
- Alineador de prueba (~/temp/probar_alineacion.py): 6 palabras normalizadas contra el VTT ancla 82/93 chunks de DyhkXT_dgdk (.en.vtt). Sin ancla -> NULL. Diseño previsto: tabla chunk_tiempo(chunk_id, t_inicio, metodo).
- 30 videos = 26 fuentes. ONrw_JAOHvo: traducciones reales. DyhkXT_dgdk: 3 variantes con hashes distintos y chunks en inglés (hipótesis sin probar: mismo texto). Un md5 exacto no las detecta.
- Lecciones: duckdb sin -readonly crea una base vacía; NOT IN con NULL da 0 filas falso; productor y consumidor derivan nombres por separado (patrón Bug #8).

### 🧭 Convención de nombres y controles (2026-10-14)
- DECISIÓN: no se borra lo auditado (25 huérfanos en terminos_raw/progreso, 5 chunks con firma). Es la evidencia para decidir la convención. Copia: analisis_consolidado.duckdb.PRE_REPROCESO_ONRW_20261013.
- 3 convenciones: nombre completo Transcript_<id>_ES (analysis, chunks, rebuild, archivos); recortado Transcript_<id> (v6.5 hasta l.918, l.867, consolidar.py:31); ID YouTube de 11 chars (yt_lib, .vtt).
- La convención rota apagó el control: guardia_contaminacion.sh hace JOIN por nombre exacto y no veía los 25 huérfanos.
- El rebuild filtra stopwords y v6.5 incremental no: al menos 25 términos extra de los huérfanos son stopwords. Falta contar los que no.
- Recomendado (abierto): clave = nombre completo; youtube_id por regex ^Transcript_(.{11})_; filtro en la escritura incremental.
- NO correr reprocesar_sanos.sh ni pipeline_db.sh hasta decidir. v6.5 l.918 ya usa el nombre completo (backup .PRE_VIDEOID).
- Detalle: BITACORA.md 2026-10-13/14 y docs/aprendizaje.md.



> RECORDATORIO: leer BITACORA.md y docs/aprendizaje.md
> para hallazgos del 2026-10-12 (Ollama persistente, qwen2.5:1.5b, citas semánticas).

## Fecha

Última actualización: 2026-12-28 09:45
