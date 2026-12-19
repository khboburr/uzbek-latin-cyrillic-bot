import importlib.util
import os
import sys
import types
from pathlib import Path


def load_bot(tmp_path):
    os.environ["DB_PATH"] = str(tmp_path / "test.db")
    spec = importlib.util.spec_from_file_location("bot", Path(__file__).resolve().parent / "bot.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_convert(tmp_path):
    fake = types.ModuleType("transliterate")  # stand-in for transliterate.py
    fake.to_cyrillic = lambda word: f"C[{word}]"
    fake.to_latin = lambda word: f"L[{word}]"
    sys.modules["transliterate"] = fake
    bot = load_bot(tmp_path)
    assert bot.convert_text("salom дунё @user t.me/x") == "C[salom] L[дунё] @user t.me/x"
    assert bot.convert_word("mail@gmail.com") == "mail@gmail.com"
