"""Tesseract output is decoded as UTF-8 with replacement, not the Windows code page."""

import subprocess

import pdf_engine


class _FakeCompleted:
    def __init__(self, stdout: str = "", returncode: int = 0):
        self.stdout = stdout
        self.stderr = ""
        self.returncode = returncode


def test_ocr_via_tesseract_passes_utf8_encoding(monkeypatch):
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append((cmd, kwargs))
        if "--list-langs" in cmd:
            return _FakeCompleted("eng\nchi_sim\n")
        # One word row (level 5) in Tesseract's TSV format.
        return _FakeCompleted(
            "level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
            "5\t1\t1\t1\t1\t1\t10\t10\t20\t10\t95\thello\n"
        )

    monkeypatch.setattr(pdf_engine, "_find_tesseract_bin", lambda: "tesseract")
    monkeypatch.setattr(subprocess, "run", fake_run)

    items = pdf_engine._ocr_via_tesseract(b"png", 100, 100, 100.0, 100.0)

    assert len(calls) == 2
    for cmd, kwargs in calls:
        assert kwargs.get("text") is True
        assert kwargs.get("encoding") == "utf-8"
        assert kwargs.get("errors") == "replace"
    assert items and items[0]["text"] == "hello"
