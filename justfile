
set shell := ['powershell']


set dotenv-load

model_path := env("MODEL_PATH")
ctx_size   := env("CTX_SIZE", "8192")
port       := env("PORT", "8080")

start-model:
    llama-server -m "{{model_path}}" -c {{ctx_size}} --port {{port}}

serve:
    uv run fastapi dev src
