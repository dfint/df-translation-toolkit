import io
from pathlib import Path

import pytest
from babel.messages.pofile import read_po

from df_translation_toolkit.create_pot import from_raw_objects, from_speech, from_steam_text, from_string_dump
from df_translation_toolkit.parse.parse_text_set import extract_from_vanilla_text, skip_text_set_header


def test_from_raw_objects_creates_pot_and_skips_language_files(tmp_path: Path) -> None:
    (tmp_path / "creature_standard.txt").write_text(
        "creature_standard\n[OBJECT:CREATURE]\n[CREATURE:DWARF]\n[NAME:dwarf:dwarves:dwarven]\n",
        encoding="cp437",
    )
    (tmp_path / "language_SYM.txt").write_text(
        "language_SYM\n[OBJECT:LANGUAGE]\n[WORD:TEST]\n",
        encoding="cp437",
    )

    pot_stream = io.BytesIO()
    from_raw_objects.main(tmp_path, pot_stream)

    pot_stream.seek(0)
    catalog = read_po(pot_stream)
    ids = {str(message.id) for message in catalog if message.id}
    assert ids == {"[NAME:dwarf:dwarves:dwarven]"}


def test_from_speech_extracts_non_empty_lines(tmp_path: Path) -> None:
    (tmp_path / "greet.txt").write_text("Hello traveler\n\nSafe journeys\n", encoding="utf-8")
    (tmp_path / "subdir").mkdir()

    pot_stream = io.BytesIO()
    from_speech.main(tmp_path, pot_stream)

    pot_stream.seek(0)
    catalog = read_po(pot_stream)
    ids = {str(message.id) for message in catalog if message.id}
    assert ids == {"Hello traveler", "Safe journeys"}


def test_from_string_dump_respects_no_ignore_flag() -> None:
    raw = "A normal sentence\n<root>\n"

    filtered = io.BytesIO()
    from_string_dump.main(io.StringIO(raw), filtered, no_ignore=False)
    filtered.seek(0)
    filtered_ids = {str(message.id) for message in read_po(filtered) if message.id}
    assert filtered_ids == {"A normal sentence"}

    unfiltered = io.BytesIO()
    from_string_dump.main(io.StringIO(raw), unfiltered, no_ignore=True)
    unfiltered.seek(0)
    unfiltered_ids = {str(message.id) for message in read_po(unfiltered) if message.id}
    assert unfiltered_ids == {"A normal sentence", "<root>"}


def test_parse_text_set_header_and_extraction(tmp_path: Path) -> None:
    text_set = tmp_path / "text_book.txt"
    text_set.write_text(
        "text_book\n[OBJECT:TEXT_SET]\n[TEXT_SET:BOOK_TITLE]\nThe Book of Caves\n\nTales of Stone\n",
        encoding="cp437",
    )

    items = list(extract_from_vanilla_text(text_set, "cp437"))

    assert [(item.text, item.source_file) for item in items] == [
        ("The Book of Caves", "text_book.txt"),
        ("Tales of Stone", "text_book.txt"),
    ]

    with pytest.raises(ValueError, match="Unexpected tag: CREATURE"):
        skip_text_set_header(io.StringIO("[CREATURE:DWARF]\n"))


def test_from_steam_text_helpers_and_main(tmp_path: Path) -> None:
    vanilla = tmp_path / "vanilla"
    objects_dir = vanilla / "vanilla_creatures" / "objects"
    objects_dir.mkdir(parents=True)
    (vanilla / "vanilla_empty").mkdir()
    (vanilla / "not_a_dir").write_text("ignored", encoding="utf-8")

    creature_file = objects_dir / "creature_standard.txt"
    creature_file.write_text(
        "creature_standard\n[OBJECT:CREATURE]\n[CREATURE:DWARF]\n[NAME:dwarf:dwarves:dwarven]\n",
        encoding="cp437",
    )
    text_set_file = objects_dir / "text_book.txt"
    text_set_file.write_text(
        "text_book\n[OBJECT:TEXT_SET]\n[TEXT_SET:BOOK]\nA Tale of Iron\n",
        encoding="cp437",
    )
    language_file = objects_dir / "language_words.txt"
    language_file.write_text("language_words\n[OBJECT:LANGUAGE]\n", encoding="cp437")
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("no tags here\n", encoding="cp437")
    bad_file = tmp_path / "bad.txt"
    bad_file.write_text("[CREATURE:BAD]\n", encoding="cp437")

    assert from_steam_text.get_raw_object_type(empty_file, "cp437") is None
    with pytest.raises(ValueError, match="Unexpected tag: CREATURE"):
        from_steam_text.get_raw_object_type(bad_file, "cp437")

    assert from_steam_text.iterable_is_empty([])
    assert not from_steam_text.iterable_is_empty([1])
    assert from_steam_text.file_is_translatable(creature_file, "cp437")
    assert from_steam_text.file_is_translatable(text_set_file, "cp437")
    assert not from_steam_text.file_is_translatable(language_file, "cp437")

    dest = tmp_path / "out"
    dest.mkdir()
    from_steam_text.main(vanilla, dest)

    with (dest / "objects.pot").open("rb") as handle:
        object_ids = {str(message.id) for message in read_po(handle) if message.id}
    with (dest / "text_set.pot").open("rb") as handle:
        text_ids = {str(message.id) for message in read_po(handle) if message.id}

    assert object_ids == {"[NAME:dwarf:dwarves:dwarven]"}
    assert text_ids == {"A Tale of Iron"}


def test_from_steam_text_validates_paths(tmp_path: Path) -> None:
    missing = tmp_path / "missing"
    existing = tmp_path / "existing"
    existing.mkdir()

    with pytest.raises(ValueError, match="Source path doesn't exist"):
        from_steam_text.main(missing, existing)

    with pytest.raises(ValueError, match="Destination path doesn't exist"):
        from_steam_text.main(existing, missing)
