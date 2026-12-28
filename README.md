# Capa de inundación del río Paraguay (Asunción), actualización diaria

Simulación **aproximada y no oficial** de la inundación según el nivel del río en el Puerto de Asunción.
No sirve para decidir por sí sola una evacuación ni para saber si una casa se inunda: confirmar con la DMH y la ANNP.

## Rutina diaria (07:00 a 08:00, sugerido 07:30)
1. Tomar el nivel del Puerto de Asunción publicado por la ANNP o la DMH.
2. En GitHub: pestaña **Actions** -> **Actualizar nivel y publicar capa** -> **Run workflow**.
3. Completar `nivel` (ej. 9.23), `fuente` (ANNP o DMH) y, si el dato no es de hoy, `fecha`. Presionar **Run workflow**.
4. En 1 minuto se actualiza `data/publicar/inundacion_actual.kml` (y `.geojson`).

## Dirección que lee el visor ArcGIS (se agrega una sola vez)
`https://USUARIO.github.io/REPOSITORIO/data/publicar/inundacion_actual.kml`
(reemplazar USUARIO y REPOSITORIO). En el visor: Añadir -> Añadir capa desde la web -> tipo KML.
ArcGIS refresca la capa solo, con hasta 30 minutos de demora.

## Cómo funciona
- `data/inundacion/`: 57 capas precalculadas, de 0 a 14 m cada 0,25 m (relieve SRTM corregido con imágenes Sentinel-2/Landsat de la crecida de nov-dic 2026).
- `tools/publicar.py` elige la capa más cercana al nivel cargado. Fuera del rango 0-14 m muestra el extremo y lo avisa.
- `data/historial.csv`: niveles cargados. Los de noviembre y diciembre de 2026 vienen de notas de prensa; reemplazar por los oficiales.
- El nivel de referencia (cero de escala) es 54,1073 m s. n. m.; ver `config.json`.

## Importante
- Este repositorio debe ser **público** para que ArcGIS pueda leer el archivo desde GitHub Pages gratuito.
- No subir aquí la ubicación de los albergues ni datos sensibles.
