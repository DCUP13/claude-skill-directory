---
name: "zoom"
description: "Zoom по API: создать/изменить встречу, скачать облачные записи. Триггеры: «создай встречу в зуме», «записи зума». НЕ Meet→/gmeet; Телемост→yandex"
full_description: "Zoom по API: создать/изменить встречу, скачать облачные записи. Триггеры: «создай встречу в зуме», «записи зума». НЕ Meet→/gmeet; Телемост→yandex"
---


# Zoom API Skill

## Когда применять

- «создай встречу в зуме»
- «записи зума»

## Authentication

Server-to-Server OAuth (no user consent needed).

### Credentials (from `~/.gemini/vault/.credentials.master.env`)

```
ZOOM_ACCOUNT_ID=<see ZOOM_S2S_ACCOUNT_ID>
ZOOM_CLIENT_ID=<see ZOOM_S2S_CLIENT_ID>
ZOOM_CLIENT_SECRET=<see ZOOM_S2S_CLIENT_SECRET>
```

### Get Access Token

```bash
curl -s -X POST "https://zoom.us/oauth/token?grant_type=account_credentials&account_id=$ZOOM_ACCOUNT_ID" \
  -u "$ZOOM_CLIENT_ID:$ZOOM_CLIENT_SECRET" \
  -H "Content-Type: application/x-www-form-urlencoded" | python3 -c "import sys,json; print(json.load(sys.stdin)['access_token'])"
```

Token is valid for **1 hour**. Cache it and refresh when expired.

### Python Helper

```python
import os, requests, time

_token_cache = {"token": None, "expires": 0}

def get_zoom_token():
    if _token_cache["token"] and time.time() < _token_cache["expires"]:
        return _token_cache["token"]

    resp = requests.post(
        f"https://zoom.us/oauth/token?grant_type=account_credentials&account_id={os.getenv('ZOOM_ACCOUNT_ID')}",
        auth=(os.getenv('ZOOM_CLIENT_ID'), os.getenv('ZOOM_CLIENT_SECRET')),
        headers={"Content-Type": "application/x-www-form-urlencoded"}
    )
    data = resp.json()
    _token_cache["token"] = data["access_token"]
    _token_cache["expires"] = time.time() + data.get("expires_in", 3600) - 60
    return _token_cache["token"]

def zoom_api(method, endpoint, **kwargs):
    token = get_zoom_token()
    resp = requests.request(
        method,
        f"https://api.zoom.us/v2{endpoint}",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        **kwargs
    )
    return resp.json() if resp.content else {"status": resp.status_code}
```

## API Reference

### Meetings

#### Create Meeting

```python
zoom_api("POST", "/users/me/meetings", json={
    "topic": "Team Standup",
    "type": 2,  # 1=instant, 2=scheduled, 3=recurring_no_fixed, 8=recurring_fixed
    "start_time": "2026-03-10T10:00:00Z",
    "duration": 30,  # minutes
    "timezone": "UTC",
    "agenda": "Daily sync",
    "settings": {
        "host_video": True,
        "participant_video": True,
        "join_before_host": True,
        "mute_upon_entry": True,
        "auto_recording": "cloud",  # none, local, cloud
        "waiting_room": False,
        "meeting_authentication": False
    }
})
# Returns: { "id": 123456789, "join_url": "https://us06web.zoom.us/j/...", "start_url": "...", "password": "..." }
```

#### List Meetings

```python
zoom_api("GET", "/users/me/meetings", params={"type": "upcoming", "page_size": 30})
# type: scheduled, live, upcoming, upcoming_meetings, previous_meetings
```

#### Get Meeting

```python
zoom_api("GET", f"/meetings/{meeting_id}")
```

#### Update Meeting

```python
zoom_api("PATCH", f"/meetings/{meeting_id}", json={
    "topic": "Updated Topic",
    "start_time": "2026-03-10T11:00:00Z"
})
```

#### Delete Meeting

```python
zoom_api("DELETE", f"/meetings/{meeting_id}")
```

#### Get Meeting Invitation

```python
zoom_api("GET", f"/meetings/{meeting_id}/invitation")
# Returns text invitation with join link, dial-in numbers
```

### Recordings

#### List Recordings

```python
zoom_api("GET", f"/users/me/recordings", params={
    "from": "2026-03-01",
    "to": "2026-03-08",
    "page_size": 30
})
```

#### Get Meeting Recordings

```python
zoom_api("GET", f"/meetings/{meeting_id}/recordings")
# Returns download URLs for video, audio, transcript
```

#### Download a SHARE recording (чужая запись по ссылке + passcode)

API выше работает только для записей **твоего** аккаунта. Если есть только **share-ссылка + passcode** (чужая запись, прислали в чат) — API не поможет, а **yt-dlp НЕ умеет Zoom share-формат** (`Unable to extract data`). Качай через headless Playwright (перехват сетевого .mp4):

```python
# 1) page.goto(share_url) → page.wait_for_selector('#passcode') → fill(passcode) → click('#passcode_btn')
# 2) page.on('response'): копить url, где есть 'ssrweb.zoom.us' + '.mp4' (сам файл),
#    и 'rec/play/vtt?type=cc' (авто-субтитры VTT). Реальный mp4 — на ssrweb.zoom.us (4K ~1.5 ГБ / 3 ч).
# 3) ctx.cookies() → requests.get(mp4_url, cookies=..., headers={'Referer':'https://us06web.zoom.us/'}, stream=True)
# Селекторы Vue-страницы пароля: поле #passcode, кнопка #passcode_btn (дождись рендера wait_for_selector).
```
Дальше — транскрипт через skill `deepgram` (REST), пакет по спикерам — skill `webinar-to-pdf`.

#### Delete Recording

```python
zoom_api("DELETE", f"/meetings/{meeting_id}/recordings")
```

### Users

#### Get Current User

```python
zoom_api("GET", "/users/me")
# Returns: email, first_name, last_name, pmi, timezone, etc.
```

#### List Users

```python
zoom_api("GET", "/users", params={"status": "active", "page_size": 30})
```

### Reports

#### Meeting Report

```python
zoom_api("GET", f"/report/meetings/{meeting_id}")
# Participants, duration, etc.
```

#### Meeting Participants Report

```python
zoom_api("GET", f"/report/meetings/{meeting_id}/participants", params={"page_size": 30})
```

### Dashboard

#### Meeting Live Status

```python
zoom_api("GET", "/metrics/meetings", params={"type": "live"})
```

## Meeting Types

| Type | Description |
|------|-------------|
| 1 | Instant meeting |
| 2 | Scheduled meeting |
| 3 | Recurring meeting (no fixed time) |
| 8 | Recurring meeting (fixed time) |

## Recurrence

```python
"recurrence": {
    "type": 2,       # 1=daily, 2=weekly, 3=monthly
    "repeat_interval": 1,
    "weekly_days": "2,4",  # 1=Sun..7=Sat (Mon+Wed)
    "end_times": 10   # end after N occurrences
}
```

## Timezones

Use IANA format: `UTC`, `America/New_York`, `Europe/Berlin`, etc.

## Common Patterns

### Quick Meeting (instant)

```bash
# One-liner to create and get join URL
source ~/.gemini/vault/.credentials.master.env
TOKEN=$(curl -s -X POST "https://zoom.us/oauth/token?grant_type=account_credentials&account_id=$ZOOM_ACCOUNT_ID" \
  -u "$ZOOM_CLIENT_ID:$ZOOM_CLIENT_SECRET" | python3 -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -s -X POST "https://api.zoom.us/v2/users/me/meetings" \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d '{"topic":"Quick Meeting","type":1}' | python3 -c "import sys,json;d=json.load(sys.stdin);print(f'Join: {d[\"join_url\"]}')"
```

### Schedule Weekly Standup

```python
zoom_api("POST", "/users/me/meetings", json={
    "topic": "Weekly Standup",
    "type": 8,
    "start_time": "2026-03-10T10:00:00",
    "duration": 30,
    "timezone": "UTC",
    "recurrence": {
        "type": 2,
        "repeat_interval": 1,
        "weekly_days": "2,3,4,5,6",  # Mon-Fri
        "end_times": 52
    },
    "settings": {
        "join_before_host": True,
        "auto_recording": "cloud"
    }
})
```

## Rate Limits

- Light: 30 req/sec (GET list)
- Medium: 20 req/sec (GET single)
- Heavy: 10 req/sec (POST/PATCH/DELETE)
- Resource-intensive: 5 req/sec (reports)

## App Setup & Scopes

- Configure a Server-to-Server OAuth app at `https://marketplace.zoom.us/develop/apps/` and store `ZOOM_ACCOUNT_ID`, `ZOOM_CLIENT_ID`, and `ZOOM_CLIENT_SECRET` in your env vault.
- **PMI:** check via `zoom_api("GET", "/users/me")`.
- **Granular Scopes:** grant only the scopes you need, e.g. `meeting:write:meeting:admin`, `meeting:read:meeting:admin`, `meeting:delete:meeting:admin`, `meeting:read:list_meetings:admin`, `meeting:read:invitation:admin`, `cloud_recording:read:list_recording_files:admin`, `cloud_recording:read:list_user_recordings:admin`, `user:read:user:admin`. If the API returns `4711 does not contain scopes`, add the missing scope under Marketplace → App → Scopes → Add Scopes.

## Known Gotchas

- **Zoom Cloud API `/users/me/recordings` may omit recordings when cloud storage is full** → **Fix:** Check local fallback folders (`~/Documents/Zoom` or `./recordings`) when a Zoom recording is missing from Cloud API.
