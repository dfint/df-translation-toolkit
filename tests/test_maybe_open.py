from pathlib import Path

from df_translation_toolkit.utils.maybe_open import maybe_open


def test_maybe_open_returns_none_when_path_is_none() -> None:
    with maybe_open(None) as handle:
        assert handle is None


def test_maybe_open_opens_and_closes_file(tmp_path: Path) -> None:
    target = tmp_path / "sample.txt"
    target.write_text("hello", encoding="utf-8")

    with maybe_open(target, encoding="utf-8") as handle:
        assert handle is not None
        assert handle.read() == "hello"

    assert handle.closed
