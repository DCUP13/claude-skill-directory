import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from ideasglow_subtitle import asr


def _write_wav(path):
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(16000)
        handle.writeframes(b"\x00\x00" * 16000)


def _serve(handler_cls):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def test_openai_transcription_parses_segments(tmp_path):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            requests.append((self.path, dict(self.headers), body))
            payload = {
                "language": "en",
                "duration": 1.0,
                "text": "Hello Claude",
                "segments": [
                    {
                        "start": 0.0,
                        "end": 1.0,
                        "text": "Hello Claude",
                        "words": [
                            {"word": " Hello", "start": 0.0, "end": 0.5},
                            {"word": " Claude", "start": 0.5, "end": 1.0},
                        ],
                    }
                ],
            }
            data = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            return

    server = _serve(Handler)
    try:
        wav = tmp_path / "input.wav"
        _write_wav(wav)
        result = asr.transcribe_openai(
            wav,
            tmp_path / "work",
            language="en",
            model="test-model",
            api_base=f"http://127.0.0.1:{server.server_port}/v1",
            api_key="sk-test",
            chunk_seconds=600,
            hotwords=["Claude"],
            progress=lambda fraction, message: None,
        )
    finally:
        server.shutdown()
        server.server_close()
    assert result["language"] == "en"
    assert result["segments"][0]["text"] == "Hello Claude"
    assert result["segments"][0]["words"][1]["word"] == " Claude"
    assert len(requests) == 1
    path, headers, body = requests[0]
    assert path == "/v1/audio/transcriptions"
    assert headers.get("Authorization") == "Bearer sk-test"
    assert b"timestamp_granularities[]" in body
    assert b"Claude" in body


def test_openai_transcription_retries_without_word_timestamps(tmp_path):
    attempts = {"count": 0}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            self.rfile.read(length)
            attempts["count"] += 1
            if attempts["count"] == 1:
                data = b'{"error":{"message":"unsupported field"}}'
                self.send_response(400)
            else:
                data = json.dumps(
                    {
                        "language": "en",
                        "segments": [{"start": 0.0, "end": 1.0, "text": "hello"}],
                    }
                ).encode("utf-8")
                self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            return

    server = _serve(Handler)
    try:
        wav = tmp_path / "input.wav"
        _write_wav(wav)
        result = asr.transcribe_openai(
            wav,
            tmp_path / "work",
            language="en",
            model="test-model",
            api_base=f"http://127.0.0.1:{server.server_port}/v1",
            api_key="sk-test",
            chunk_seconds=600,
            hotwords=None,
            progress=lambda fraction, message: None,
        )
    finally:
        server.shutdown()
        server.server_close()
    assert attempts["count"] == 2
    assert result["segments"][0]["text"] == "hello"
