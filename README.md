# My Private Studio

Página para buscar y escuchar música completa sin salir de ella. Es estática: no usa servidor, base de datos ni claves.
Publicada con GitHub Pages en https://ronaldmsk.github.io/ (rama `main`).

Este documento explica cómo funciona y cómo seguir, para cualquier persona o IA que continúe el proyecto.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `index.html` | Toda la página: diseño, búsqueda, reproductor y listas |
| `canciones.js` | Catálogo de canciones completas. Se genera solo, no se edita a mano |
| `catalogo/listas.json` | Playlists y perfiles de SoundCloud por género. **Aquí se agrega música** |
| `catalogo/cuentas.json` | Cuentas sueltas de donde salieron canciones (lo escribe la herramienta) |
| `catalogo/revisadas.json` | Cuentas ya revisadas, para no repetirlas (lo escribe la herramienta) |
| `catalogo/actualizar.py` | Herramienta que rehace o amplía el catálogo |
| `catalogo/leer.html` | La parte de la herramienta que lee SoundCloud en el navegador |

## Cómo funciona

- **Audio:** sale del reproductor oficial de SoundCloud (Widget API). Aquí solo se guardan datos y enlaces, nunca el audio.
- **Búsqueda:** primero en `canciones.js` (al instante) y luego en los perfiles de los artistas que coincidan. Si no está la canción exacta, muestra parecidas subidas por otras personas u otras del mismo artista.
- **Apple Music:** da el top por país y ayuda a reconocer canciones y artistas. Solo ofrece fragmentos de 30 segundos. Se consulta por JSONP con un nombre de función corto, porque rechaza los largos.
- **Datos de cada visitante** (me gusta, listas, nombre): se quedan en su navegador (`localStorage`).

Cada fila de `canciones.js` es:
`[título, quién la subió, segundos, [géneros], id, ruta en soundcloud.com, portada]`.
Los géneros son posiciones de la lista `generos` del mismo archivo.

## Cómo buscar más canciones

Hace falta Python 3 y un navegador normal (el reproductor de SoundCloud no carga en navegadores sin ventana).

**1. Ampliar con cuentas que ya dieron buenas canciones.** Es lo más rápido: quien subió una canción completa suele tener más.

```
cd catalogo
python actualizar.py --ampliar 150
```

**2. Agregar playlists nuevas.** Buscar en la web, por ejemplo, `soundcloud sets playlist cumbia clasicos`, y agregar en `listas.json`, dentro de su género, lo que va después de `soundcloud.com/`:

```
"cumbia": ["usuario/sets/nombre-de-la-playlist", "perfil-de-un-artista"]
```

Después, leer solo lo nuevo:

```
cd catalogo
python actualizar.py --nuevas
```

Una vez al mes conviene rehacer todo para quitar lo que ya no existe:

```
python actualizar.py
```

**3. Probar y publicar.** Abrir `index.html`, buscar algo, reproducirlo y subir los cambios a `main`.

Para un género nuevo hay que agregarlo al final de `listas.json` y también en `NOMBRES`, dentro de `index.html`.

### Qué canciones entran

- Completas: se descartan las de `policy` `SNIP` (30 segundos) y `BLOCK` (no disponibles), y aquellas donde `full_duration` supera a `duration`.
- Con **1.000 visitas o más** (`playback_count`). Se cambia en `VISITAS_MINIMAS`, en `leer.html`.
- De 1 a 15 minutos. En las cuentas sueltas, hasta 8 minutos y sin karaokes, pistas, mezclas ni programas.
- Hasta 100 por cuenta suelta, las más escuchadas (`TOPE_POR_CUENTA`), para que ninguna llene el catálogo.

### Cuidado con el límite de SoundCloud

Si se lee muy rápido, SoundCloud deja de responder a esa red por un rato: las cuentas salen vacías y tampoco suenan las canciones. Pasó leyendo 14 a la vez, después de unas 580 lecturas. Por eso la herramienta lee 4 a la vez, con pausas, y se detiene sola si detecta el límite. Si ocurre, hay que esperar; no subir la velocidad ni intentar saltárselo.

## Lo que no se puede

- **Tener todas las canciones.** Muchas famosas y recientes solo están en 30 segundos. De esas suele haber remixes, versiones en vivo o nada.
- **Buscar en todo SoundCloud desde la página.** Su buscador oficial pide una cuenta de pago (Artist Pro) y un servidor.
- **Garantizar que una canción siga.** Si la borran, la página avisa y pasa a la siguiente.
- Las condiciones de uso de SoundCloud sobre guardar sus datos no se han revisado.

## Decisiones ya tomadas

- SoundCloud para escuchar; YouTube no, por los anuncios.
- Nadie tiene que pegar enlaces: se busca y suena.
- Diseño de vidrio líquido, fondo verde claro en movimiento que cambia con la portada, y sin emojis.
- Debe cargar rápido: por eso el catálogo va ya preparado y no se arma al entrar.
- No poner claves ni datos personales en este repositorio: es público.

## Pendiente

- Seguir ampliando con `--ampliar` si hace falta. Por encima de unas 15.000 canciones, revisar que la página siga abriendo rápido en el celular.
- Reforzar pasillos, corridos, cristiana y pop, que son los géneros con menos música.
- Idea: que los visitantes puedan pedir canciones (necesitaría una base de datos, por ejemplo Supabase).
