---
name: "comfyui"
description: "ComfyUI (Comfy-Org/ComfyUI + comfy-cli, локальный CUDA GPU): узловые (node-based) пайплайны генерации картинок, видео, ControlNet, IPAdapter, Inpainting, апскейла и анимации через JSON API воркфлоу. Триггеры: «comfyui», «комфи», «ноды comfy», «запусти workflow_api.json в comfy»"
recommended_model: "claude-opus-5-5"
---


# ComfyUI (`comfyui`, локальный CUDA GPU)

Программный запуск и управление пайплайнами ComfyUI через HTTP/WebSocket API (`127.0.0.1:8188`) и `comfy-cli`.

## Инфраструктура
- Репозиторий: `<COMFYUI_DIR>` (`main.py`, `nodes.py`, `comfy_api_nodes`)
- Модели: `<COMFYUI_DIR>/models/` (checkpoints, loras, controlnet, vae, upscale_models)
- CLI: `comfy` CLI (`comfy-cli` в PATH / виртуальном окружении Python) (`comfy-cli`)

## Быстрый старт через скрипт навыка

```powershell
# 1. Проверить статус установки ComfyUI, локального GPU и запущенного сервера :8188
python "~/.gemini/config/skills\comfyui\scripts\comfy_api.py" status

# 2. Отправить JSON-воркфлоу (API format) в очередь ComfyUI и дождаться результата
python "~/.gemini/config/skills\comfyui\scripts\comfy_api.py" submit --workflow "<COMFYUI_DIR>/workflow_api.json"
```
