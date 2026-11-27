# Lo que pregunta México · Huellas de tendencia

Interfaz de visualización de datos que representa las tendencias de búsqueda de Google en México (últimas 24 horas) como un desierto de dunas de arena neón. Cada duna es una búsqueda: crece con la atención colectiva, el tiempo la empuja hacia la oscuridad y, cuando deja de ser tendencia, el viento la erosiona hasta dejar solo su huella.

Proyecto de Manú González · 2026.

## Páginas

- `index.html`: introducción y cómo leer el paisaje.
- `interfaz.html`: el desierto 3D interactivo.
- `reflexion.html`: conclusión del proyecto.

## Cómo se mantiene en vivo

- `actualizar_tendencias.py` lee el canal RSS de Google Trends México y guarda las tendencias en `datos.json`.
- `.github/workflows/tendencias.yml` ejecuta ese programa cada hora en GitHub Actions y guarda los cambios.
- `interfaz.html` lee `datos.json` al abrirse y lo vuelve a revisar cada 5 minutos.

Si Google no responde, `datos.json` no se modifica y la interfaz muestra la última lectura buena.

## Datos

Fuente: Google Trends México. Google publica rangos aproximados de búsquedas (por ejemplo 200K+), no cifras exactas. Las tendencias muestran lo que buscan quienes usan Google, no lo que piensa todo México.
