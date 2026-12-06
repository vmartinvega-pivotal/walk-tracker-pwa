# Walk Tracker PWA

Aplicación web progresiva (PWA) autoalojada en Docker (FastAPI + SQLite + HTML/Tailwind/Vanilla JS + Leaflet) diseñada para registrar rutas a pie desde el iPhone con una sola mano, medir metros y tiempo real, repetir rutas guardadas con guía visual en mapa y abrir o exportar recorridos en **Google Maps** y **GPX**.

---

## Arquitectura Docker y Red (`docker-compose.yml` + `.env`)

- **Servicio `walk-tracker` (`walk-tracker-app`):** API FastAPI + frontend estático + base de datos SQLite persistente en `./data/routes.db`. Enlazado por defecto a `127.0.0.1:8096`.
- **Servicio `cloudflared` (`walk-tracker-tunnel`):** Contenedor exclusivo del túnel bajo el perfil `public`, conectado únicamente a la red privada `frontend` del proyecto.
- **Archivo `.env`:** Excluido de Git (`.gitignore`), donde configuras `BIND_IP`, `APP_PORT` (por defecto `8096`) y `CLOUDFLARE_TUNNEL_TOKEN`.

---

## 1. Instalación en tu nuevo repositorio (`walk-tracker-pwa`)

1. Crea el repositorio vacío (ej. `walk-tracker-pwa`) y clónalo en tu servidor (`~/walk-tracker-pwa`).
2. Descomprime o sincroniza este ZIP usando `sync_from_zip.sh` (o `unzip` la primera vez):
   ```bash
   unzip ~/Downloads/walk-tracker-pwa-v8.zip -d /tmp/wt
   rsync -av /tmp/wt/walk-tracker-pwa/ ~/walk-tracker-pwa/
   cd ~/walk-tracker-pwa
   chmod +x deploy.sh scripts/sync_from_zip.sh
   git add -A && git commit -m "feat(v1): initial walk-tracker-pwa release" && git push
   ```
3. Crea un túnel exclusivo en **Cloudflare Zero Trust → Networks → Tunnels** y en **Public Hostname** (ej. `tracker.vicentemartinvega.com`) apunta:
   - **Service Type:** `HTTP`
   - **URL:** `walk-tracker:8000` *(nombre del servicio Docker y puerto interno `8000`)*.
4. Configura `.env` y despliega:
   ```bash
   cp .env.example .env
   nano .env   # Pega CLOUDFLARE_TUNNEL_TOKEN=...
   ./deploy.sh
   ```
   *(Opcional: `./deploy.sh --deploy-demo` para precargar 2 caminatas de ejemplo).*

---

## 2. Instalación como App en el iPhone (Safari)

1. Abre **Safari** en tu iPhone y entra en `https://tracker.vicentemartinvega.com` (autentícate en Cloudflare Access si está activo).
2. Toca el botón de menú **`≡`** a la izquierda de la barra de direcciones → **Compartir** → **«Añadir a pantalla de inicio»** → **Añadir**.
3. Abre la app desde el icono **WalkTracker** en tu pantalla de inicio. Al iniciar la primera caminata, concede permiso de ubicación **«Permitir al usar la app»** con **Ubicación exacta** activada.

---

## Continuar con nuevas iteraciones

El prompt maestro autocontenido para abrir futuras iteraciones con el ZIP está guardado en `docs/NEXT_ITERATION_PROMPT.md`.
