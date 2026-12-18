# Guessback

Juego de fiesta tipo PhotoRoulette con las **historias archivadas de Instagram**. El grupo adivina de quién es cada historia, de qué año es o si era de mejores amigos.

Autor: Fabián. Responde en español y con explicaciones claras.

## Estado actual (v1, diciembre 2026)

- Web estática en un solo archivo: `index.html`, con HTML, CSS y JS sin dependencias ni build. Solo usa Google Fonts.
- Funciona en **un solo móvil** que se pasa por la mesa.
- `manifest.json` e `icon-*.png` permiten instalarla en la pantalla de inicio cuando se sirve por HTTPS.
- Prueba automática: `tests/prueba_partida.py` (Playwright). Crea ZIP falsos, juega una partida completa en tamaño móvil y guarda capturas en `tests/tmp/`. ffmpeg es opcional: sin él la prueba no incluye el vídeo `.webm`.

### Cómo funciona `index.html`
- **Lector de ZIP propio** (`readZip` / `unzip`): lee el directorio central, admite ZIP64 y descomprime cada archivo solo cuando hace falta con `DecompressionStream('deflate-raw')`. Así no carga en memoria exportaciones de varios GB.
- **Detección de historias** (`storiesFrom`) admite dos formatos:
  - **ZIP por audiencia (el formato que usaremos, confirmado con un ZIP real en diciembre de 2026):** `historias/mejores-amigos/AAAA/` y `historias/todos-los-seguidores/AAAA/`, con archivos `AAAA-MM-DD_HHMMSS_<media_id>.jpg|mp4`. Trae `metadata.json` (lista con `ruta`, `timestamp`, `es_mejores_amigos`, `post_type`), `metadata.csv`, `indice.html`, `README.txt` y `posters/` (miniaturas de vídeo, **no** son historias). La carpeta marca "mejores amigos" sola; la fecha sale del JSON o, si falta, del nombre del archivo.
  - Exportación oficial: medios en `stories/` y JSON `*stories*.json` (`uri`, `creation_timestamp`). Ahí "mejores amigos" se intenta deducir (`isClose`) y se puede marcar a mano.
- **Privacidad**: nada se sube. Los blobs se liberan con `URL.revokeObjectURL` (`drop`). Cada jugador revisa 24 historias al azar y solo entran las que ha visto y aceptado.
- **Partida**: `build()` reparte rondas entre jugadores. Hay tres tipos de pregunta (`who` necesita al menos 3 jugadores, `year` necesita fecha y `close` necesita alguna marcada). Puntuación: acertar da 2 puntos y el dueño gana 1 por cada fallo.
- Ejemplos inventados en SVG (`SC`, `EX`) para el botón "Probar con ejemplos".
- Prompt para la IA de Meta en `#prompt`. **Todavía no se ha probado.**

## Pendiente de comprobar con datos reales
1. ~~Cargar un ZIP real~~ Hecho con el ZIP por audiencia: detecta 251/251 historias, 80 vídeos, 92 de mejores amigos y todas con fecha. Falta jugar una partida con él en el iPhone.
2. Probarla en iPhone (Safari): `DecompressionStream`, vídeos `.mp4` y `.heic`.
3. Probar el prompt con **Muse** (la IA de Meta, dentro de los mensajes directos de Instagram desde noviembre de 2026) y medir el tiempo real de la exportación. No está confirmado que Muse pueda pedir la exportación. Si funciona, renombrar "IA de Meta" a "Muse" en la guía; si no, poner primero el enlace directo `https://accountscenter.instagram.com/info_and_permissions/dyi/`.

**El juego es para iPhone**: el flujo de "No tengo el ZIP" y "Usar fotos sueltas" debe pensarse para iOS (el ZIP acaba en Archivos → Descargas; las fotos sueltas salen de la Fototeca, útil si tienen activado guardar historias en el carrete).

## Siguientes pasos posibles (por orden)
1. Corregir lo que salga de las pruebas reales.
2. Publicarla por HTTPS (GitHub Pages, Netlify o Vercel) para instalarla como PWA y añadir un service worker para que funcione sin conexión.
3. Modo multijugador, cada uno con su móvil: sala con código y votos en tiempo real (por ejemplo Supabase Realtime o Firebase). Las historias siguen saliendo solo del móvil de su dueño, que las retransmite a la sala.
4. Más adelante, si se quiere publicar en tiendas: React Native + Expo + TypeScript reutilizando la lógica.

## Reglas al tocar el código
- Mantener la privacidad: no subir historias a ningún servidor sin que el usuario lo acepte explícitamente.
- Todo texto que venga de fuera (nombres, JSON) se escapa con `esc()` o se pone con `textContent`.
- Después de cambiar algo, ejecutar `python tests/prueba_partida.py` y revisar las capturas.
