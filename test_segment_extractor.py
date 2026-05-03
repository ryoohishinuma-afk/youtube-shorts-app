import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dotenv import load_dotenv
load_dotenv(Path(__file__).parent / ".env", override=True)

from segment_extractor import _parse_json_response, extract_segments, ShortSegment
from transcriber import Segment


# --- _parse_json_response のユニットテスト ---

def test_parse_plain_json():
    raw = '[{"title":"test","start":0,"end":30,"reason":"r"}]'
    result = _parse_json_response(raw)
    assert result[0]["title"] == "test"
    print("PASS: plain JSON")

def test_parse_json_with_code_block():
    raw = '```json\n[{"title":"test","start":0,"end":30,"reason":"r"}]\n```'
    result = _parse_json_response(raw)
    assert result[0]["title"] == "test"
    print("PASS: ```json code block")

def test_parse_json_with_plain_code_block():
    raw = '```\n[{"title":"test","start":0,"end":30,"reason":"r"}]\n```'
    result = _parse_json_response(raw)
    assert result[0]["title"] == "test"
    print("PASS: ``` plain code block")

def test_parse_empty_raises():
    try:
        _parse_json_response("")
        print("FAIL: should have raised")
    except ValueError:
        print("PASS: empty string raises ValueError")


# --- extract_segments の統合テスト（実API呼び出し） ---

def test_extract_segments_integration():
    dummy_segments = [
        Segment(start=0.0,  end=15.0, text="こんにちは。今日はPythonを解説します。"),
        Segment(start=15.0, end=40.0, text="まず変数の定義方法から始めます。x = 10 のように書きます。"),
        Segment(start=40.0, end=70.0, text="次に関数です。def を使って定義します。非常に重要な概念です。"),
        Segment(start=70.0, end=100.0, text="クラスとオブジェクト指向について説明します。"),
        Segment(start=100.0, end=120.0, text="今日のまとめです。変数・関数・クラスを学びました。"),
    ]

    results = extract_segments(dummy_segments, "Pythonチュートリアル", max_segments=3)

    assert len(results) > 0, "セグメントが0件"
    assert len(results) <= 3, f"セグメントが多すぎる: {len(results)}"

    for seg in results:
        assert isinstance(seg, ShortSegment), f"型が違う: {type(seg)}"
        assert seg.title, "titleが空"
        assert isinstance(seg.start, float), "startがfloatでない"
        assert isinstance(seg.end, float), "endがfloatでない"
        assert seg.end > seg.start, f"end({seg.end}) <= start({seg.start})"
        assert seg.reason, "reasonが空"
        duration = seg.end - seg.start
        print(f"  - [{seg.start:.0f}s-{seg.end:.0f}s] {seg.title} ({duration:.0f}秒) : {seg.reason}")

    print(f"PASS: extract_segments ({len(results)}件取得)")


if __name__ == "__main__":
    print("=== ユニットテスト ===")
    test_parse_plain_json()
    test_parse_json_with_code_block()
    test_parse_json_with_plain_code_block()
    test_parse_empty_raises()

    print()
    print("=== 統合テスト (実API) ===")
    test_extract_segments_integration()

    print()
    print("全テスト完了")
