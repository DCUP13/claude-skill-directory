from ideasglow_subtitle import asr, review


def test_segments_from_words_merge_across_boundaries():
    words = [
        {"word": " Hello", "start": 59.5, "end": 59.9, "probability": 0.9},
        {"word": " world.", "start": 59.9, "end": 60.3, "probability": 0.9},
        {"word": " Next", "start": 60.4, "end": 60.8, "probability": 0.9},
    ]
    segments = asr.build_segments_from_words(words)
    assert len(segments) == 2
    assert segments[0]["text"] == "Hello world."
    assert segments[1]["text"] == "Next"


def test_finish_chunks_multi_uses_word_midpoints():
    payloads = [
        {
            "index": 0,
            "core_start": 0.0,
            "core_end": 10.0,
            "language": "en",
            "segments": [
                {
                    "start": 9.5,
                    "end": 11.0,
                    "text": "boundary word",
                    "words": [
                        {"word": " boundary", "start": 9.5, "end": 10.5, "probability": 0.9},
                        {"word": " word", "start": 10.5, "end": 11.0, "probability": 0.9},
                    ],
                }
            ],
        },
        {
            "index": 1,
            "core_start": 10.0,
            "core_end": 20.0,
            "language": "en",
            "segments": [
                {
                    "start": 9.5,
                    "end": 11.0,
                    "text": "boundary word",
                    "words": [
                        {"word": " boundary", "start": 9.5, "end": 10.5, "probability": 0.9},
                        {"word": " word", "start": 10.5, "end": 11.0, "probability": 0.9},
                    ],
                }
            ],
        },
    ]
    result = asr._finish_chunks(
        payloads,
        audio_wav=None,  # type: ignore[arg-type]
        language="en",
        duration=20.0,
        provider="local",
        model="test",
    )
    texts = " ".join(segment["text"] for segment in result["segments"])
    assert texts.count("boundary") == 1
    assert texts.count("word") == 1


def test_report_pagination():
    candidates = [{"id": f"c{i:04d}", "status": "pending"} for i in range(1, 8)]
    candidates[2]["status"] = "verified"
    report = {"candidates": candidates}
    page = review.report_page(report, offset=1, limit=3)
    assert page["total"] == 7
    assert [item["id"] for item in page["candidates"]] == ["c0002", "c0003", "c0004"]
    pending = review.report_page(report, unresolved_only=True)
    assert pending["total"] == 6


def test_merge_ascii_fragments_keeps_real_word_boundaries():
    words = [
        {"word": "的", "start": 0.0, "end": 0.1, "probability": 0.9},
        {"word": "sk", "start": 0.1, "end": 0.2, "probability": 0.8},
        {"word": "ill", "start": 0.2, "end": 0.3, "probability": 0.8},
        {"word": " new", "start": 0.3, "end": 0.4, "probability": 0.9},
        {"word": " 4.", "start": 0.4, "end": 0.5, "probability": 0.9},
        {"word": "6", "start": 0.5, "end": 0.6, "probability": 0.9},
    ]
    merged = asr.merge_ascii_fragments(words)
    assert [item["word"] for item in merged] == ["的", "skill", " new", " 4.6"]
    assert merged[1]["start"] == 0.1 and merged[1]["end"] == 0.3
