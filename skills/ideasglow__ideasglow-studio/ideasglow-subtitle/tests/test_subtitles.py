from ideasglow_subtitle import review, subtitles


def test_cues_from_words_wrap_and_split():
    transcript = {
        "language": "en",
        "segments": [
            {
                "start": 0.0,
                "end": 4.0,
                "text": "hello world this is a long subtitle line that needs wrapping please",
                "words": [
                    {"word": " hello", "start": 0.0, "end": 0.4, "probability": 0.9},
                    {"word": " world", "start": 0.4, "end": 0.8, "probability": 0.9},
                    {"word": " this", "start": 0.8, "end": 1.2, "probability": 0.9},
                    {"word": " is", "start": 1.2, "end": 1.6, "probability": 0.9},
                    {"word": " a", "start": 1.6, "end": 2.0, "probability": 0.9},
                    {"word": " long", "start": 2.0, "end": 2.4, "probability": 0.9},
                    {"word": " subtitle", "start": 2.4, "end": 2.8, "probability": 0.9},
                    {"word": " line", "start": 2.8, "end": 3.2, "probability": 0.9},
                ],
            }
        ],
    }
    cues = subtitles.build_cues(transcript, max_line_chars=20, max_lines=2)
    assert cues
    assert all(len(cue["text"].splitlines()) <= 2 for cue in cues)
    assert all(len(line) <= 20 for cue in cues for line in cue["text"].splitlines())


def test_cues_fallback_when_edited():
    transcript = {
        "language": "en",
        "segments": [
            {
                "start": 1.0,
                "end": 5.0,
                "text": "Claude is a tool used by many people every day",
                "edited": True,
                "words": [
                    {"word": " wrong", "start": 1.0, "end": 1.5, "probability": 0.9}
                ],
            }
        ],
    }
    cues = subtitles.build_cues(transcript, max_line_chars=24, max_lines=2)
    assert cues
    assert "Claude" in " ".join(cue["text"] for cue in cues)
    assert all("wrong" not in cue["text"] for cue in cues)


def test_srt_and_vtt_timestamps():
    cues = [{"start": 1.0, "end": 2.345, "text": "hello\nworld"}]
    srt = subtitles.cues_to_srt(cues)
    vtt = subtitles.cues_to_vtt(cues)
    assert "00:00:01,000 --> 00:00:02,345" in srt
    assert "1\n00:00:01,000" in srt
    assert "hello\nworld" in srt
    assert vtt.startswith("WEBVTT")
    assert "00:00:01.000 --> 00:00:02.345" in vtt


def test_glossary_and_candidates():
    transcript = {
        "language": "en",
        "segments": [
            {
                "start": 0.0,
                "end": 2.0,
                "text": "we use Grok 46 with Claude Core and GPT55",
                "words": [
                    {"word": " we", "start": 0.0, "end": 0.3, "probability": 0.9},
                    {"word": " use", "start": 0.3, "end": 0.6, "probability": 0.9},
                    {"word": " Grok", "start": 0.6, "end": 0.9, "probability": 0.9},
                    {"word": " 46", "start": 0.9, "end": 1.2, "probability": 0.9},
                    {"word": " with", "start": 1.2, "end": 1.5, "probability": 0.9},
                    {"word": " Claude", "start": 1.5, "end": 1.8, "probability": 0.9},
                    {"word": " Core", "start": 1.8, "end": 2.0, "probability": 0.9},
                ],
            }
        ],
    }
    updated, changed = review.apply_glossary(
        transcript,
        [
            {"wrong": "Grok 46", "correct": "Grok 4.6"},
            {"wrong": "Claude Core", "correct": "Claude Code"},
        ],
    )
    assert changed == 1
    assert "Grok 4.6" in updated["segments"][0]["text"]
    assert "Claude Code" in updated["segments"][0]["text"]
    report = review.build_review(updated)
    texts = [item["original"] for item in report["candidates"]]
    assert "GPT55" in texts
    assert "4.6" in texts


def test_apply_decisions_and_rejections():
    transcript = {
        "language": "en",
        "segments": [
            {"start": 0.0, "end": 1.0, "text": "hello cloud and cloud", "words": [], "edited": False},
            {"start": 1.0, "end": 2.0, "text": "use Claude Code", "words": [], "edited": False},
        ],
    }
    report = review.build_review(transcript)
    r, summary = transcript, None
    updated, updated_report, summary = review.apply_decisions(
        transcript,
        report,
        {
            "decisions": [
                {"segment_id": 0, "original": "cloud", "suggested": "Claude"},
                {"segment_id": 1, "original": "Claude Code", "suggested": "Claude Code"},
                {"segment_id": 1, "original": "Claude", "suggested": "Claude"},
            ]
        },
    )
    assert summary["rejected"]
    assert summary["applied"] == []
    assert updated["segments"][1]["text"] == "use Claude Code"
    assert updated["segments"][0]["text"] == "hello cloud and cloud"


def test_apply_clean_unique_replacement():
    transcript = {
        "language": "en",
        "segments": [{"start": 0.0, "end": 1.0, "text": "hello cloud", "words": [], "edited": False}],
    }
    report = review.build_review(transcript)
    updated, updated_report, summary = review.apply_decisions(
        transcript,
        report,
        {"decisions": [{"segment_id": 0, "original": "cloud", "suggested": "Claude"}]},
    )
    assert summary["applied"]
    assert updated["segments"][0]["text"] == "hello Claude"
    assert updated["segments"][0]["edited"] is True


def test_cjk_words_are_not_split_inside_line_breaks():
    text = "内容累计播放量超过了一千万"
    words = [
        {"word": char, "start": index * 0.2, "end": (index + 1) * 0.2, "probability": 0.9}
        for index, char in enumerate(text)
    ]
    merged = subtitles.merge_cjk_words(words, text)
    assert merged
    assert "".join(item["word"] for item in merged) == text
    transcript = {
        "language": "zh",
        "segments": [
            {"start": 0.0, "end": 2.6, "text": text, "words": words},
        ],
    }
    cues = subtitles.build_cues(transcript, max_line_chars=8, max_lines=2)
    lines = [line for cue in cues for line in cue["text"].splitlines()]
    assert "内容累计播放量" in lines
    assert "超过了一千万" in lines
    assert not any(line.endswith("超") for line in lines)


def test_cjk_word_merge_preserves_spaces():
    text = "旅游 摄影 美食"
    words = [
        {"word": char, "start": index * 0.2, "end": (index + 1) * 0.2, "probability": 0.9}
        for index, char in enumerate(text)
    ]
    merged = subtitles.merge_cjk_words(words, text)
    assert merged
    assert "".join(item["word"] for item in merged) == text


def test_edited_cjk_text_uses_word_aware_wrapping_and_no_inner_spaces():
    transcript = {
        "language": "zh",
        "segments": [
            {
                "start": 0.0,
                "end": 4.0,
                "text": "旅游 摄影 美食或者说是对某一个领域特别有研究",
                "edited": True,
                "words": [],
            }
        ],
    }
    cues = subtitles.build_cues(transcript, max_line_chars=9, max_lines=2)
    text = "\n".join(cue["text"] for cue in cues)
    assert "旅游摄影美食" in text
    lines = [line for cue in cues for line in cue["text"].splitlines()]
    assert all("旅游" in line or "旅游" not in line for line in lines)
    assert not any(line.endswith("摄") for line in lines)


def test_two_line_cue_balances_orphan_line():
    transcript = {
        "language": "en",
        "segments": [
            {
                "start": 0.0,
                "end": 4.0,
                "text": "aaaa bbbb cccc dd",
                "words": [
                    {"word": " aaaa", "start": 0.0, "end": 0.8, "probability": 0.9},
                    {"word": " bbbb", "start": 0.8, "end": 1.6, "probability": 0.9},
                    {"word": " cccc", "start": 1.6, "end": 2.4, "probability": 0.9},
                    {"word": " dd", "start": 2.4, "end": 3.0, "probability": 0.9},
                ],
            }
        ],
    }
    cues = subtitles.build_cues(transcript, max_line_chars=16, max_lines=2)
    lines = [line for cue in cues for line in cue["text"].splitlines()]
    assert "dd" not in lines
    assert max(len(line) for line in lines) <= 16


def test_cjk_number_and_unit_stay_together():
    text = "我一共是发布了25条AI相关的内容"
    words = [
        {"word": char, "start": index * 0.1, "end": (index + 1) * 0.1, "probability": 0.9}
        for index, char in enumerate(text)
    ]
    merged = subtitles.merge_cjk_words(words, text)
    assert merged
    assert "25条" in [item["word"] for item in merged]
