# CV Reader

API en FastAPI que recibe un currículum en PDF, lo convierte a Markdown, lo analiza con un modelo de lenguaje compatible con la API de OpenAI y envía el resultado por WebSocket al canal indicado.

## Requisitos

- Python `>= 3.14` (ver `.python-version`)
- [`uv`](https://docs.astral.sh/uv/)
- Un servidor de modelo compatible con OpenAI. El `justfile` usa `llama-server` de llama.cpp en `http://localhost:8080`.

## Configuración

Crea un archivo `.env` en la raíz del proyecto:

```env
MODEL_BASE_URL=http://localhost:8080/v1
MODEL_NAME=qwen2.5-3b-instruct
```

> `MODEL_BASE_URL` debe incluir la ruta `/v1` del servidor compatible con OpenAI. Las variables se leen al importar la aplicación, por lo que cualquier cambio requiere reiniciar el proceso.

## Instalación

Sincroniza las dependencias y crea el entorno virtual:

```bash
uv sync
```

Para una instalación reproducible usando el lockfile:

```bash
uv sync --locked
```

## Construcción

Genera los artefactos distribuibles (wheel y sdist) en `dist/`:

```bash
uv build
```

## Ejecución en desarrollo

Primero inicia el servidor del modelo (opcional si ya tienes uno disponible):

```bash
just start-model
```

Luego levanta la API con recarga automática:

```bash
just serve
# equivalente a:
uv run fastapi dev src
```

La API queda disponible en `http://127.0.0.1:8000`.

## Pruebas

```bash
uv run pytest
```

## Despliegue

Ejecuta la aplicación en modo producción (sin recarga automática):

```bash
uv run fastapi run src --host 0.0.0.0 --port 8000
```

Antes de desplegar verifica que:

- El archivo `.env` esté presente y apunte a un servidor de modelo accesible desde el host de despliegue.
- La carpeta `./media/` exista o el proceso tenga permisos para crearla (se genera automáticamente en la primera subida).
- El puerto elegido esté expuesto y permitido por el firewall.

Si instalaste el paquete construido en otro entorno, puedes arrancarlo con el mismo comando apuntando al módulo `src`.

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| `POST` | `/cv/check` | Sube un PDF (`file`) y un `channel_id` (UUID). El análisis se ejecuta en segundo plano. |
| `WS` | `/ws/{channel}` | Recibe el resultado del análisis. Usa el mismo `channel_id` del upload. |
| `GET` | `/{file_name}` | Devuelve un PDF guardado previamente en `./media/`. |

Ejemplo de subida:

```bash
curl -X POST http://127.0.0.1:8000/cv/check \
  -F "file=@cv.pdf;type=application/pdf" \
  -F "channel_id=3fa85f64-5717-4562-b3fc-2c963f66afa6"
```

Conéctate al WebSocket con el mismo `channel_id` para recibir el JSON con la información extraída del currículum.
