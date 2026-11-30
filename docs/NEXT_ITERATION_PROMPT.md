# Prompt Maestro para Continuar Iteraciones (Walk Tracker PWA)

Copia y pega el siguiente prompt en una nueva conversación adjuntando el último archivo ZIP del proyecto (`walk-tracker-pwa-vX.zip`) para continuar el desarrollo de forma 100 % autocontenida:

---

```markdown
Vamos a continuar con el desarrollo iterativo de **Walk Tracker PWA**, una aplicación web progresiva (PWA) autoalojada en Docker (FastAPI + SQLite + HTML/Tailwind/Vanilla JS + Leaflet) diseñada para registrar rutas a pie desde iPhone/Safari con una sola mano, medir metros y tiempo, repetir rutas guardadas con guía visual y abrir o exportar recorridos en Google Maps y GPX.

### Contexto y reglas de trabajo obligatorias
1. **Fuente de verdad del proyecto:** Lee toda la arquitectura, esquema de base de datos e historial de decisiones directamente desde el archivo ZIP adjunto (`walk-tracker-pwa-vX.zip`), revisando especialmente:
   - `README.md`, `docs/ITERATIONS.md` y `docs/NEXT_ITERATION_PROMPT.md` (estado actual y reglas acumuladas).
   - `backend/main.py` y `backend/seed_demo.py` (API, cálculo Haversine, exportación GPX, estadísticas acumuladas).
   - `frontend/index.html`, `frontend/manifest.json` y `frontend/sw.js` (interfaz móvil one-handed, `watchPosition` con filtro de precisión y micro-movimientos, Screen Wake Lock, modo guía de repetición de ruta, apertura directa en Google Maps y cola offline en `localStorage`).
   - `deploy.sh`, `docker-compose.yml`, `.env.example` y `scripts/sync_from_zip.sh` (despliegue aislado con contenedor dedicado `cloudflared` bajo perfil `public` y sincronización con Git).
2. **Reglas funcionales y de despliegue vigentes (no romper):**
   - **Aislamiento Docker:** Mantener `name: walk-tracker`, puerto por defecto `8096`, red privada `frontend` y servicio `cloudflared` bajo `profiles: [public]` apuntando a `walk-tracker:8000`.
   - **Migraciones SQLite:** Mantener compatibilidad hacia atrás (`ALTER TABLE` seguro en `init_db()`) para no perder rutas existentes al actualizar.
   - **Sin API Keys de pago en mapas:** Mantener Leaflet + OpenStreetMap para visualización integrada y enlaces directos de direcciones (`https://www.google.com/maps/dir/...`) + descarga `.gpx` para Google Maps.
3. **Entregables obligatorios en tu respuesta:**
   - Generar y entregar siempre el **archivo ZIP autocontenido** con el proyecto completo actualizado incrementando la versión (`walk-tracker-pwa-v2.zip`, etc.), actualizando `README.md`, `docs/ITERATIONS.md` y manteniendo `docs/NEXT_ITERATION_PROMPT.md`.
   - Devolver al final el **comando exacto** usando `./scripts/sync_from_zip.sh` con su `--commit` descriptivo, `--push` y `--deploy` (o `--clean` si hay cambios estructurales que requieran reiniciar BD).

### Objetivo de esta nueva iteración:
[ESCRIBE AQUÍ LO QUE QUIERES AÑADIR O MODIFICAR EN ESTA ITERACIÓN]
```
