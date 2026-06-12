# TFT Dashboard

Dashboard para una pantalla TFT en Raspberry Pi, con una API FastAPI y una web espejo para navegar las mismas vistas desde navegador, tablet o mobile.

## Vistas

| Home | Network |
| --- | --- |
| ![Home](images/WelcomeView.png) | ![Network](images/NetworkView.png) |

| System | Weather |
| --- | --- |
| ![System](images/SystemView.png) | ![Weather](images/WeatherView.png) |

### Modo claro

| Home | Network |
| --- | --- |
| ![Home light](images/WelcomeViewLight.png) | ![Network light](images/NetworkViewLight.png) |

| System | Weather |
| --- | --- |
| ![System light](images/SystemViewLight.png) | ![Weather light](images/WeatherViewLight.png) |

## Caracteristicas

- Render para pantalla TFT `128x128`.
- Web responsive en `/`.
- Navegacion por API: home, network, system y weather.
- Refresco configurable, por defecto cada `3s`.
- Datos de CPU, RAM, disco, uptime, red, Tailscale y clima.
- Iconos de clima desde `wttr.in`, procesados para quitar fondo.
- Fallbacks si no hay internet, Tailscale o display fisico.
- Seguridad opcional con token Bearer.
- Modo oscuro/claro persistente.

## Estructura

```text
dashboard/
  app/
    main.py              # FastAPI app
    state.py             # Estado, navegacion y render
    display.py           # Driver TFT
    snapshot.py          # Snapshot de datos del sistema
    probes/              # Probes de system/network/weather/tailscale
    screens/             # Render de vistas TFT
    web/                 # UI web
  images/                # Capturas de las vistas
  dashboard.py           # Entrypoint uvicorn
  requirements.txt
```

## Instalacion

Desde la carpeta `dashboard`:

```bash
python -m pip install -r requirements.txt
```

Ejecutar manualmente:

```bash
python dashboard.py
```

La web queda disponible en:

```text
http://<ip-raspberry>:8000/
```

## systemd

Ejemplo de service:

```ini
[Unit]
Description=TFT Dashboard API
After=network-online.target
Wants=network-online.target

[Service]
User=tomy
WorkingDirectory=/home/tomy/raspi-service/dashboard
ExecStart=/home/tomy/.pyenv/versions/touchscreen/bin/python /home/tomy/raspi-service/dashboard/dashboard.py
Restart=always
RestartSec=5
Environment=DASHBOARD_REFRESH_SECONDS=3
Environment=DASHBOARD_LOG_LEVEL=INFO

[Install]
WantedBy=multi-user.target
```

Aplicar cambios:

```bash
sudo systemctl daemon-reload
sudo systemctl restart dashboard
journalctl -u dashboard -f
```

## Configuracion

Variables disponibles:

```bash
DASHBOARD_HOST=0.0.0.0
DASHBOARD_PORT=8000
DASHBOARD_REFRESH_SECONDS=3
DASHBOARD_LOG_LEVEL=INFO
DASHBOARD_API_TOKEN=
DASHBOARD_STATE_PATH=dashboard_state.json

DASHBOARD_DISPLAY_WIDTH=128
DASHBOARD_DISPLAY_HEIGHT=128
DASHBOARD_LOGO_PATH=images/rasp-logo2-transparent.png

DASHBOARD_WEATHER_LOCATION=Concepcion,Tucuman,Argentina
DASHBOARD_WEATHER_DISPLAY_NAME=Concepcion

DASHBOARD_INTERNET_HOST=1.1.1.1
DASHBOARD_INTERNET_PORT=53
```

## Seguridad opcional

Si `DASHBOARD_API_TOKEN` esta vacio, la API funciona abierta.

Si se configura un token, se protegen los endpoints de control y debug:

```ini
Environment=DASHBOARD_API_TOKEN=mi-token-secreto
```

Probar:

```bash
curl -i -X POST http://localhost:8000/refresh
curl -i -X POST http://localhost:8000/refresh \
  -H "Authorization: Bearer mi-token-secreto"
```

Para usar la web con token, guardar el token en el navegador:

```js
localStorage.setItem("dashboard_api_token", "mi-token-secreto")
```

## Endpoints principales

```text
GET  /                  Web UI
GET  /health            Estado simple
GET  /state             Estado de pantalla actual
GET  /system            Snapshot del sistema
GET  /config            Config publica para la web
GET  /preview.png       Preview TFT
GET  /preview-large.png Preview TFT escalado
GET  /weather/icon.png  Icono de clima procesado

POST /screen/{name}     Cambiar pantalla
POST /nav/next          Siguiente pantalla
POST /nav/prev          Pantalla anterior
POST /refresh           Refresco manual
POST /theme/{theme}     Cambiar tema: dark o light
```

## Desarrollo web

La UI web esta separada en modulos:

```text
app/web/app.js
app/web/js/api.js
app/web/js/formatters.js
app/web/js/renderer.js
app/web/js/weather-icon.js
app/web/js/screens/
app/web/styles/
```

No requiere build step: FastAPI sirve los archivos estaticos directamente.
