# Academia Piedralberche

Web de Academia Piedralberche, evento de rol en vivo de Imago Larp: <https://www.piedralberche.es>

## Cómo se edita

Cada página es un archivo de la carpeta `content/`. Edita el texto en GitHub (botón del lápiz) y guarda los cambios: la web se vuelve a generar y publicar sola en uno o dos minutos (pestaña *Actions*).

- La cabecera de cada archivo, entre las líneas `---`, indica la dirección de la página (`ruta`), el nombre en el índice (`menu`), el título (`titulo`) y el orden.
- El texto usa Markdown sencillo: `## Título`, `**negrita**`, `*cursiva*`, `[enlace](/ruta/)` y listas con `- `.
- Las imágenes están en `img/`. Se insertan con `![descripción de la imagen](/img/012.webp)`.
- Bloques especiales: `::: aviso`, `::: tarjetas`, `::: galeria` y `::: lado` (se cierran con `:::`), `::: boton [Texto](enlace)` y `::: video IDENTIFICADOR`. Hay ejemplos en las propias páginas y una explicación al principio de `build.py`.

Para una página nueva, copia un archivo de `content/`, cambia su cabecera y su texto.

Para ver la web en tu ordenador: `python3 build.py` y abre `_site/index.html` con un servidor local (`python3 -m http.server -d _site`).
