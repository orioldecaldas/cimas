# Cimas

**Tus cumbres y las montañas del mundo en 3D.** Una app web instalable (PWA) para llevar el registro de las cimas que he hecho, explorar las siguientes y verlas en relieve 3D sobre imagen de satélite, también sin cobertura.

**Demo:** <https://orioldecaldas.github.io/cimas/>

<p>
  <img src="docs/mapa.jpg" alt="Mapa con las cimas sobre imagen de satélite" width="300">
  &nbsp;
  <img src="docs/pico-3d.jpg" alt="Vista 3D del Puigmal con el diario de la ruta" width="300">
</p>

## Qué hace

- **Mapa y globo** con más de 170 cimas: Pirineos, el resto de España, Canarias y montañas emblemáticas del mundo (ochomiles incluidos).
- **Vista 3D de cada pico** con relieve real e imagen de satélite. Se puede girar, cambiar la exageración del relieve, mover la luz del sol y elegir calidad HD o 4K.
- **Mis cimas:** las que he hecho, mi "techo" (la más alta), el próximo reto y logros.
- **Diario:** fecha, ruta, acompañantes y fotos de cada subida, enlazado con mis rutas de Wikiloc.
- **Ficha de cada pico:** desnivel, ranking por altitud, coordenadas y foto de portada con su autor y licencia.
- **Funciona sin cobertura:** un *service worker* guarda la app y las teselas ya vistas, algo útil justo cuando estás en la montaña.

## Cómo está hecho

| Parte | Tecnología |
|---|---|
| App | HTML, CSS y JavaScript sin frameworks, en un solo `index.html` |
| 3D | [Three.js](https://threejs.org) con mallas de relieve generadas a partir de teselas de elevación |
| Offline | Service worker con caché de la app y de hasta 3.000 teselas |
| Datos | Scripts de Python que cruzan **Wikidata**, **OpenStreetMap**, **Wikimedia Commons** y **Wikiloc** |
| Imágenes | Pillow para miniaturas, hojas de sprites e iconos |

### Flujo de datos

1. `peaks.py` y `world_peaks.py`: lista de cimas, con altitud oficial, coordenadas y si ya está hecha.
2. `osm*.py`: ajusta las coordenadas a la cumbre real de OpenStreetMap.
3. `photos*.py` y `world_photos.py`: buscan fotos libres en Wikimedia Commons y guardan autor y licencia.
4. `build_*.py`: generan las teselas de relieve, el globo, las miniaturas y los datos de la app.
5. `assemble3.py`: lo une todo en la app y `build_web.py` crea la versión final en `web/`.

## Estructura

```
web/      ← la app publicada (lo que se sirve)
fuente/   ← scripts de Python y datos intermedios
docs/     ← capturas para este README
```

## Probarla en local

```bash
python -m http.server 8765 --directory web
```

Después abre <http://localhost:8765>.

> Nota: algunos scripts de `fuente/` todavía apuntan a rutas de mi PC y regeneran desde cachés que no están en el repositorio. La app de `web/` funciona tal cual.

## Créditos

- Relieve: AWS Terrain Tiles (SRTM y otras fuentes).
- Imagen: Sentinel-2 cloudless de EOX IT Services GmbH (datos modificados de Copernicus Sentinel 2020) y Esri World Imagery (© Esri, Maxar, Earthstar Geographics).
- Coordenadas: © colaboradores de OpenStreetMap y Wikidata.
- Fotos: Wikimedia Commons. El autor y la licencia de cada foto aparecen al abrir el pico.
