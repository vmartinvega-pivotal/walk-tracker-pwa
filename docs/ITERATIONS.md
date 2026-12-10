# Registro de Iteraciones y Decisiones de Diseño (Walk Tracker PWA)

---

## Iteración 1 — Versión inicial completa (`v1`)
- **Qué se hizo:**
  1. **Arquitectura idéntica a Golf Caddy PWA:** Backend `FastAPI` + `SQLite` (`./data/routes.db`), frontend móvil one-handed en Tailwind + Vanilla JS + Leaflet (OpenStreetMap), Service Worker (`sw.js`) y `manifest.json` para instalar como app en iPhone.
  2. **Grabación GPS en tiempo real:** Seguimiento continuo mediante `navigator.geolocation.watchPosition`, filtrado de rebotes (`accuracy > 35m` y desplazamientos `< 3.5m`), acumulación Haversine de metros, cronómetro con **Pausa / Reanudar**, ritmo (`min/km`), **Screen Wake Lock API** para mantener la pantalla activa durante la marcha, hitos manuales (`label`) y cola offline en `localStorage`.
  3. **Modo Guía ("Repetir / Seguir ruta"):** Permite seleccionar cualquier caminata completada para superponer su trazado azul sobre el recorrido verde actual, calculando distancia restante hasta el destino y desvío respecto al trazado original.
  4. **Google Maps y GPX:** Botón **«Ver en Google Maps»** que muestrea hasta 12 puntos clave del recorrido y abre la ruta peatonal directamente en Google Maps, más endpoint `/api/routes/{id}/gpx` para descargar el track GPX estándar con waypoints.
  5. **Despliegue aislado:** `docker-compose.yml` (`name: walk-tracker`, puerto `8096`) con servicio dedicado `cloudflared` (`profiles: [public]`), `.env.example`, `deploy.sh` con limpieza de contenedores heredados y comprobación contra `BIND_IP`, y `scripts/sync_from_zip.sh`.

---

## Iteración 2 — Sincronización de versión con WalkTracker iOS (`v2`)
- **Qué se hizo:**
  1. Sin cambios funcionales en el backend ni en el frontend PWA; se mantiene intacta la compatibilidad total con los endpoints `/api/health`, `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v3`).

---

## Iteración 3 — Sincronización de versión con WalkTracker iOS (`v3`)
- **Qué se hizo:**
  1. Sin cambios funcionales en el backend ni en el frontend PWA; se mantiene intacta la compatibilidad total con los endpoints `/api/health`, `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v4`).


---

## Iteración 4 — Sincronización de versión con WalkTracker iOS (`v4`)
- **Qué se hizo:**
  1. Sin cambios funcionales en el backend ni en el frontend PWA; se mantiene intacta la compatibilidad total con los endpoints `/api/health`, `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v5`).


---

## Iteración 5 — Sincronización de versión con WalkTracker iOS (`v5`)
- **Qué se hizo:**
  1. Sin cambios funcionales en el backend ni en el frontend PWA; se mantiene intacta la compatibilidad total con los endpoints `/api/health`, `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v6`).
  2. Actualizada la referencia del dominio público de ejemplo en `README.md` a `https://tracker.vicentemartinvega.com`.

---

## Iteración 6 — Sincronización de versión con WalkTracker iOS (`v6`)
- **Qué se hizo:**
  1. Sin cambios funcionales en el backend ni en el frontend PWA; se mantiene intacta la compatibilidad total con los endpoints `/api/health`, `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v7`).
  2. Actualizada la referencia del paquete ZIP en `README.md` a `walk-tracker-pwa-v6.zip`.


---

## Iteración 7 — Sincronización de versión con WalkTracker iOS (`v7`)
- **Qué se hizo:**
  1. Expuesto el campo opcional `"version": "v7"` en `/api/health` (manteniendo `"status": "ok"` y total retrocompatibilidad) para que la app iOS pueda consultar y mostrar en **Ajustes** la versión desplegada del backend PWA junto con la versión de iOS.
  2. Mantenida intacta la compatibilidad total con `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary` consumidos por `walk-tracker-ios` (`v8`).


---

## Iteración 8 — Sincronización de versión con WalkTracker iOS (`v8`)
- **Qué se hizo:**
  1. Actualizado `PWA_VERSION = "v8"` en `/api/health` (`backend/main.py`) para que coincida con la versión desplegada mostrada en **WalkTracker iOS (`v9`) → Ajustes → Versiones Desplegadas**.
  2. Añadida etiqueta visual `v8` en la cabecera de la interfaz web (`frontend/index.html`) y actualizada la versión de caché del Service Worker (`walk-tracker-shell-v8`).
  3. Mantenida intacta la compatibilidad total con `/api/routes`, `/api/routes/{id}`, `/api/routes/{id}/points`, `/api/routes/{id}/finish`, `/api/routes/{id}/gpx` y `/api/stats/summary`.

---

## Iteración 10 — Tiempo activo y reproducción por tramos (PWA v10 / iOS v10)

- **Objetivos.** Corregir el tiempo y los metros atribuidos a pausas o cortes de GPS y reproducir el recorrido guardado sin convertir huecos en tramos caminados.
- **Contrato compartido.** Los puntos aceptan `segment_id` opcional y el detalle devuelve `break_before` en la ruta y sus puntos guía. Se ordena por secuencia y captura, con el ID como último criterio en SQLite. El servidor omite enlaces entre tramos o entre números de secuencia no consecutivos al recalcular metros. El GPX usa un `trkseg` por tramo. Los reintentos conservan el UUID y un lote atrasado no reduce el tiempo acumulado ni sobrescribe la duración de una ruta cerrada.
- **Criterio de medición.** Se acumula tiempo entre lecturas válidas dentro de un bloque de grabación. Se excluyen pausas explícitas, tiempo sin proceso activo al recuperar y separaciones de más de 30 s entre lecturas válidas. Este umbral admite demoras cortas y evita colgar metros o tiempo de un intervalo largo sin evidencia. No es detección automática de reposo. Se usa Haversine con radio de 6.371 km y el filtrado de deriva se mantiene antes de registrar cada punto.
- **Compatibilidad.** Migración aditiva de SQLite con `segment_id` nullable. El detalle y GPX pueden señalar huecos históricos sin editar las métricas completadas. Sin metadatos, se considera indicio un salto de 30 m o más tras 60 s o más. Este criterio solo afecta a la visualización y el GPX. Los puntos sin capturar no son recuperables.
- **Versiones.** Los dos ZIP de entrada llevaban v9 en el nombre. El de PWA todavía devolvía v8 en la API, mostraba v8 en la web y usaba caché v8. Esta entrega alinea todo en v10. Ambos scripts de empaquetado toman la versión del código o de `project.yml` y rechazan una versión explícita distinta. El de PWA comprueba cabecera y caché. Los empaquetadores excluyen el `.env` local. El prompt permanente se conserva byte a byte.
- **PWA.** Se guarda una copia local de la grabación para recuperarla al recargar la web. Ocultar la página corta el tramo y el cronómetro solo vuelve a avanzar con nuevas lecturas válidas. La vista en vivo, el detalle y la guía usan polilíneas separadas, indicación gris y un reproductor por puntos. El envío guarda cada lote y el cierre en la cola antes de intentar la red.
- **Decisión sustituida.** La suma de saltos entre posiciones consecutivas y el temporizador por ticks de la versión inicial se sustituyen por medición dentro de cada tramo. La distancia restante de la guía suma el trazado registrado desde el punto guía más cercano.
- **Validación.** Pruebas HTTP con FastAPI y SQLite sobre migración de v9, trazados por tramos, guías, cálculo de distancia y velocidad, reintentos, lotes fuera de orden, recuperación de secuencias, estadísticas y GPX. Prueba de la lógica web en Node con GPS, DOM y Leaflet simulados y un servidor FastAPI real, incluyendo pausa, recarga, página oculta, corte del GPS, cierre offline y reproducción.
- **Pendientes.** Falta validar en Safari/iPhone con GPS real y compilar y ejecutar iOS con Xcode/MapKit. El servidor de producción y la distribución de iOS se actualizan después de aplicar los ZIP.

---

## Iteración 11 — Diseño compartido con Golf Caddy (PWA v11 / iOS v11)

- Se adapta Golf Caddy v32, referencia visual facilitada por el usuario en «IOS - GOLF». PWA clara, iOS oscura, acentos de verde bosque, superficies neutras y colores reservados para estados. Tipografía y estadísticas con cifras más visibles.
- Ajustes iOS abre con «Versiones», «iOS instalada», «PWA desplegada (servidor)» y «Actualizar versiones». La verificación usa solo `/api/health`, sin caché local. Se distingue «Sin verificar» de «No informada». Los controles de servidor, Cloudflare y Siri se mantienen disponibles.
- PWA añade una pestaña Ajustes con las mismas filas de Golf Caddy web. `/api/health` añade `ios_release` para identificar la versión iOS de la entrega. El valor real instalado sigue leyéndose de `CFBundleVersion` en la app nativa.
- Los flujos de grabación, reproducción, GPX y estadísticas conservan el contrato de v10. El prompt fijo se conserva sin cambios.
- Validación local con FastAPI, SQLite y JavaScript simulado para el flujo de grabación, el visor y la consulta de versiones en PWA. Pendiente comprobar la apariencia en Safari y compilar iOS con Xcode.
