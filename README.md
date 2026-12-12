# Academia Piedralberche

Web de Academia Piedralberche, evento de rol en vivo de Imago Larp: <https://www.piedralberche.es>

## Cómo se edita

La forma más cómoda es **Pages CMS** (<https://app.pagescms.org>): inicias sesión con GitHub, eliges este repositorio y editas cada página con formularios. Cada página es una lista de bloques que puedes añadir, mover y borrar: texto, recuadro destacado, botón, vídeo, tarjetas, galería e imagen con texto al lado. Al guardar, la web se vuelve a publicar sola en uno o dos minutos.

También puedes editar los archivos de `content/` desde GitHub (botón del lápiz). Cada archivo tiene una cabecera entre líneas `---` con la dirección de la página (`ruta`), el nombre en el índice (`menu`), el título (`titulo`), la posición (`orden`), el nivel (`nivel`), la imagen de cabecera (`cabecera`) y la lista `bloques`. Las imágenes están en `img/` y se publican con la dirección `/img/NNN.webp`.

Para una página nueva, copia un archivo de `content/`, cambia su cabecera y sus bloques.

Para ver la web en tu ordenador: `python3 build.py` y abre `_site/index.html` con un servidor local (`python3 -m http.server -d _site`).
