
set shell := ['powershell']

start-model:
    llama-server -m C:\models\Qwen2.5-3B-Instruct-Q4_K_M.gguf -c 8192 --port 8080

serve:
    uv run fastapi dev src
