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
