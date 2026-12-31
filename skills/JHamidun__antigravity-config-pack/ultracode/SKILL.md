---
name: "ultracode"
description: "UltraCode v7.5: спавн-оркестратор роя по всем подпискам — DAG, replan, лимит слотов, verify_cmd, retry, MCP, Swarm UI. Триггеры: «ультракод», «/uc»"
full_description: "UltraCode v7.5 — событийный спавн-оркестратор роя по всем подпискам ($0): один DAG на 15 провайдеров (Fable 5.2/Opus 5.6/Sonnet 5.6/Haiku, Astra 6.3/Sol 6.2, Perplexity/Grok, Gemini 4 с Helium и Neon, Jev, MCP-узлы), цикл start → wait-event --swarm-summary → replan/release/retry/cancel, лимит узлов на слот Claude, внешняя проверка verify_cmd с одним self-heal, карантин мёртвых слотов Claude и Codex, salvage, owned_files guard, worktree, Swarm-style UI. Триггеры: «ultracode», «ультракод», «/ultracode», «/uc», задачи L2/L3"
---

# UltraCode v7.5 — Адаптивный Спавн-Оркестратор по Всем Подпискам и MCP

Единый событийно-управляемый DAG-оркестратор роя в Antigravity: объединяет нативный реактивный цикл `swarm` (фоновый демон, сон на **0 токенов**, правки плана на лету, единый Swarm-style UI `Overview / Board / Members / Graph`) и потоковый граф `ultracode` со **всеми подключёнными подписками** и **безопасным MCP**.

## 1. Все 15 провайдеров в одном DAG
- **Claude CLI (`$0` по подписке, тёплый кэш `--resume` 1 ч, карантин слота + авто-failover)**: `fable` (`claude-fable-5-2`), `opus` (`claude-opus-5-6`), `sonnet` (`claude-sonnet-5-6`), `haiku` (`claude-haiku-4-5-20251001`).
- **Codex CLI (`$0` по подписке)**: `astra` (`gpt-6.3-astra`), `sol` (`gpt-6.2-sol`). `effort: "persistent"` — только `astra`, таймаут по умолчанию 14400 с, минимум 3600 с. Слот с отозванным OAuth-токеном уходит в карантин на 6 ч; новый `codex login` снимает его сразу.
- **Поисковые провайдеры**: `pplx` (Perplexity CLI, режимы `auto`/`pro`/`reasoning`/`deep research`), `grok` (Grok + `--x-search`).
- **Gemini 4 (`GOOGLE_API_KEY`)**: `carbon` (`gemini-4-carbon`), `argon` (`gemini-4-argon`), `hydrogen` (`gemini-4-hydrogen`), `helium` (`gemini-4-helium`), `neon` (`gemini-4-neon`). Биллинг — API, не `$0`.
- **System One решение (`$0`)**: `jev` (`gemini-decision-1` → `jev-1.14`, режимы `ask`/`choose`/`score`, пишет `HANDOFF:`).
- **Детерминированный MCP-узел (`$0`, `mode="workspace-write"`)**: `mcp` (`mcp_call` или `mcp_code` поверх типизированных `stdio`-стабов, например `runway`).

## 2. Замкнутый адаптивный цикл координатора (0 токенов на ожидание)

```powershell
# 1) Неблокирующий старт фонового демона (< 0.35 с, переживает завершение run_command)
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode start --spec spec.json --conv-id <CONVERSATION_ID>

# 2) Ожидание ближайшего события (сон 0 токенов): checkpoint_reached / decision_needed / node_completed / node_failed / run_completed
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode wait-event --run <run_id> --since-event <cursor> --timeout 120

# 3) Атомарная корректировка плана на лету под RunLock (spawn + update + cancel + hold + release + relay)
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode replan --run <run_id> --patch-file patch.json --note "причина"

# Точечные команды координатора (retry: failed/cancelled -> queued; для завершённого прогона добавь --resume-run):
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode retry --run <run_id> --id <node_id> --append-prompt "..."
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode release --run <run_id> --id <node_id>
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode cancel --run <run_id> --id <node_id> --reason "замена"
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode update-node --run <run_id> --id <node_id> --append-prompt "..."
python "~/.gemini/antigravity-bridge/bin/agy-bridge.py" ultracode relay --run <run_id> --to <node_id|all> --text "..."
```

## 3. Директивы воркеров (Zero-Shell) и условные ветки `when`
Любой воркер (даже `mode="text"` или `mode="read-only"` без shell) управляет графом строками в финале ответа:
- `BOARD: @peer-id сообщение` — публикация в `board.jsonl` и доставка в `inboxes/<peer>.jsonl` (с реактивным пробуждением на `--resume`).
- `HANDOFF: {"verdict": "PASS", "cost": 150}` — структурный JSON (до 8 КБ) для потомков, координатора и условий `when`.
- `NEEDS_DECISION: вопрос координатору` — зажигает событие `decision_needed` для `wait-event`.
- `SPAWN_SPEC: {"id": "helper-1", "provider": "opus", "prompt": "..."}` — рождение дочернего воркера строго в пределах потолка привилегий родителя (`mode <= parent.mode`, `mcp_servers` ⊆ родителя, до 4 детей).
- **Условные рёбра (`when`)**: `{"node": "gate-astra", "field": "verdict", "equals": "FAIL"}` (или `"field": "$status"`). Ложная ветка автоматически переходит в `pruned` на **0 токенов** (не ошибка!).
- **Чекпойнты (`"hold": true`)**: узел встаёт на паузу `held` после завершения `depends_on` и шлёт `checkpoint_reached` (авто-релиз через `hold_timeout_sec`, по умолчанию `900s`).

## 4. Безопасный MCP внутри воркеров (`mcp_servers`)
- **Потолок привилегий**: `mcp_servers` (до 3 серверов) и `provider="mcp"` разрешены **только** при `mode="workspace-write"`. Политика узла сверяется с `dag.json` по криптотокену `AGY_ULTRACODE_NODE_TOKEN`.
- **Layer A (по умолчанию для Claude, Codex и `mcp`)**: `code-run-py --stubs runway --keys <минимальный список>` (список ключей подставляет движок, никогда `--all-keys`; `MCP_CODE_MODE_TRANSPORT=stdio`, 0 висящих процессов). Имя стаба: `mcp_stubs.<server>__<tool>(...)`.
- **Layer B (`mcp_native: true` для Claude)**: изолированный временный `--strict-mcp-config --mcp-config`.
- **Paid-Media Cost Gate**: платные генераторы (`runway_generate_*`, `runway_upscale_4k`, `studio_*_generate`) заблокированы (`COST_GATE_BLOCKED`), пока пользователь явно не разрешил `paid_media_approved: true`. Бесплатные `runway_can_start` / `runway_estimate_cost` / `runway_profile` работают всегда.
- **Семафор и синглтоны**: не более `3` MCP-узлов одновременно между процессами + эксклюзивный файловый лок для UI-серверов (`playwright-live1/2`, `chrome-devtools`, `figma-console`, `miro-live`).

## 5. Внешняя проверка `verify_cmd` и лимит слотов (v7.5)
```json
{"id": "impl", "provider": "opus", "mode": "workspace-write", "cwd": "C:/repo", "owned_files": ["bin/a.py"],
 "verify_cmd": [["py_compile", "bin/a.py"], ["pytest", "-q", "tests/test_a.py"]], "verify_timeout_sec": 120, "priority": 80}
```
- **Когда идёт**: после хода воркера, до публикации `BOARD` / `HANDOFF` / `SPAWN_SPEC` и до merge из worktree. Непроверенный результат соседей не будит.
- **Провал**: один self-heal (Claude — `--resume` с теми же слотом, моделью, mode и effort; Codex — новая сессия с текстом задачи), затем `failed` с `error_code: VERIFY_FAILED`, потомки `skipped`. `mcp` и `mock` не лечатся.
- **Что можно запустить** (без shell, до 4 шагов): `py_compile`, `pytest` (`-q -x -v -k -m --maxfail --tb --durations`), `node --check`, `json_valid`, `rules_size_lint`. Пути — только внутри `cwd` или папок `owned_files`.
- **Кто задаёт**: только координатор. Воркер не может передать `verify_cmd`, `verify_timeout_sec` и `priority` через `SPAWN_SPEC`. Это не песочница: `pytest` исполняет код проекта.
- **Лимит слотов Claude**: `meta.max_per_slot` (1–8) на прогон, по умолчанию 1 при одном живом слоте и 2 при нескольких; `meta.max_per_slot_global` — на все прогоны машины, по умолчанию 3. Очередь: `priority`, живая сессия, длина хвоста зависимостей. Ждущий узел виден по `queue_reason` и событию `slot_throttled`.
- **Планируй под это**: при одном живом слоте узлы Claude идут по очереди. Независимую работу раздавай `astra` / `sol`, иначе прогон упрётся в слот (`bottleneck: "slot"`).

## 6. Визуальная схема, надёжность и вызов
- **Повторы v7.5**: холодный retry не исключает последний живой слот, а ждёт его кулдаун; если живых нет — `CLAUDE_POOL_DOWN` / `CODEX_POOL_UNAVAILABLE` без повтора и без тихой подмены модели.
- **Метрики**: `dag.json`, `status` и `wait-event` отдают `critical_path_sec`, `bottleneck`, `slot_telemetry`, `verify_summary`; сводка для Swarm — `<run_dir>/swarm_bridge_summary.json`. В нативный `.system_generated/swarm/` движок не пишет.
- **Надёжность v7.0**: авто-salvage изменённых файлов на таймауте (`workspace-write`), проверка пересечений `owned_files`, опциональный `worktree: true`, 6ч карантин `CLAUDE_VERIFICATION_PORTAL` с авто-failover на здоровые слоты, `--swarm-summary` для зеркалирования в нативный Swarm.
- **Авто-включение**: роутер `skill_router_head.py` включает UltraCode автоматически на всех задачах `Level 2` и `Level 3` (без ключевого слова «ультракод»), а также по командам `/ultracode` и `/uc`.
- **Живая панель (Swarm-style)**: `[UltraCode Workflow](sidecar://claude-bridge/ultracode_board/)` (`Overview / Board / Members / Graph`, живой тикер `status.*.note.jsonl`, `/api/events`) и экспорт виджета `@bridge ultracode render-ui --run <run_id>`.

## Known Gotchas

- **Claude subscription slots can time out when heavily rate-limited or contending on a single slot while Codex slots (`astra`, `sol`) are idle** → **Fix:** Route independent Stage 2/3 code, documentation, and verification nodes across Codex providers (`sol`, `astra`) in parallel with healthy Claude slots to avoid single-slot rate-limit stalls.
- **Codex `sol`/`astra` nodes at default `effort=max` (`xhigh`) may finish writing target artifacts on disk but time out at 900–1200s running extra self-checks before emitting `HANDOFF`** → **Fix:** Set `effort='high'` and a generous timeout (1500–2400s) for documentation/JSON/UI builder nodes so workers emit `HANDOFF` promptly after external verification.
