import json
import os

from ideasglow_subtitle import cli, jobs


def test_stalled_job_is_not_active(tmp_path):
    job = {
        "schema": 1,
        "job_id": "test",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "video": {"path": "/tmp/video.mp4", "size": 1, "mtime_ns": 1},
        "options": {},
        "run_signature": "x",
        "stage": "transcribing",
        "progress": 0.1,
        "message": "transcribing",
        "error": None,
        "worker_pid": None,
        "paths": {},
    }
    (tmp_path / "job.json").write_text(json.dumps(job), encoding="utf-8")
    status = jobs.status_for(tmp_path)
    assert status["stalled"] is True
    assert status["active"] is False
    assert status["worker_alive"] is False


def test_busy_lock_does_not_mark_export_job_failed(tmp_path, capsys):
    job = {
        "schema": 1,
        "job_id": "busy",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "video": {"path": "/tmp/video.mp4", "size": 1, "mtime_ns": 1},
        "options": {},
        "run_signature": "x",
        "stage": "review_ready",
        "progress": 1.0,
        "message": "ready",
        "error": None,
        "worker_pid": None,
        "paths": {},
    }
    (tmp_path / "job.json").write_text(json.dumps(job), encoding="utf-8")
    (tmp_path / "job.lock").write_text(f"{os.getpid()}\n", encoding="utf-8")
    code = cli.main(["export", str(tmp_path)])
    captured = capsys.readouterr()
    assert code == 2
    assert "still running" in captured.err
    status = jobs.status_for(tmp_path)
    assert status["stage"] == "review_ready"
    assert status.get("error") is None
    assert status["locked"] is True
    assert status["active"] is True


def test_export_preflight_refusal_does_not_mark_job_failed(tmp_path, capsys):
    transcript = tmp_path / "transcript.json"
    transcript.write_text(json.dumps({"language": "en", "segments": []}), encoding="utf-8")
    srt = tmp_path / "video.srt"
    srt.write_text("1\n00:00:00,000 --> 00:00:01,000\nhi\n", encoding="utf-8")
    job = {
        "schema": 1,
        "job_id": "refuse",
        "created_at": "2026-01-01T00:00:00Z",
        "updated_at": "2026-01-01T00:00:00Z",
        "video": {"path": str(tmp_path / "video.mp4"), "size": 1, "mtime_ns": 1},
        "options": {"format": ["srt", "vtt"], "max_lines": 2},
        "run_signature": "x",
        "stage": "review_ready",
        "progress": 1.0,
        "message": "ready",
        "error": None,
        "worker_pid": None,
        "paths": {
            "video": str(tmp_path / "video.mp4"),
            "work_dir": str(tmp_path),
            "output_dir": str(tmp_path),
            "transcript": str(transcript),
            "srt": str(srt),
            "vtt": str(tmp_path / "video.vtt"),
            "burned": str(tmp_path / "video.subtitled.mp4"),
        },
    }
    (tmp_path / "job.json").write_text(json.dumps(job), encoding="utf-8")
    code = cli.main(["export", str(tmp_path)])
    captured = capsys.readouterr()
    assert code == 2
    assert "Refusing to overwrite" in captured.err
    status = jobs.status_for(tmp_path)
    assert status["stage"] == "review_ready"
    assert status.get("error") is None
