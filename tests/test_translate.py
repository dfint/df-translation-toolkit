from pathlib import Path

from babel.messages.catalog import Catalog
from babel.messages.pofile import write_po

from df_translation_toolkit.parse.parse_plain_text import parse_plain_text_file, skip_tags
from df_translation_toolkit.translate import translate_plain_text, translate_raws


def _write_po(path: Path, catalog: Catalog) -> None:
    with path.open("wb") as handle:
        write_po(handle, catalog)


def test_parse_plain_text_file_and_skip_tags() -> None:
    assert "".join(skip_tags("hello [TAG] world")) == "hello  world"

    tokens = list(
        parse_plain_text_file(
            [
                "file_header\n",
                "First line\n",
                "[TAG] inline\n",
                "[ONLY_TAG]\n",
                "[B]standalone[E]\n",
                "Final line\n",
            ],
            join_paragraphs=True,
        ),
    )
    assert tokens[0].text == "file_header\n"
    assert not tokens[0].is_translatable
    assert any(token.is_translatable and "First line" in token.text for token in tokens)
    assert any(not token.is_translatable and token.text == "[ONLY_TAG]\n" for token in tokens)
    assert any(token.is_translatable and token.text == "[B]standalone[E]\n" for token in tokens)


def test_translate_plain_text_main_joined_and_split(tmp_path: Path) -> None:
    po_path = tmp_path / "speech.po"
    catalog = Catalog()
    catalog.add("Hello world", string="Привет мир")
    catalog.add("Empty translation", string="")
    _write_po(po_path, catalog)

    text_dir = tmp_path / "speech"
    text_dir.mkdir()
    sample = text_dir / "greet.txt"
    sample.write_text("greet\nHello world\n\nEmpty translation\n\nUntranslated\n", encoding="utf-8")

    translate_plain_text.main(po_path, text_dir, encoding="utf-8", split=False)

    assert sample.read_text(encoding="utf-8").splitlines() == [
        "greet",
        "Привет мир",
        "",
        "Empty translation",
        "",
        "Untranslated",
    ]

    split_dir = tmp_path / "split"
    split_dir.mkdir()
    split_file = split_dir / "lines.txt"
    split_file.write_text("Hello world\nEmpty translation\nUntranslated\n", encoding="utf-8")

    translate_plain_text.main(po_path, split_dir, encoding="utf-8", split=True)

    assert split_file.read_text(encoding="utf-8").splitlines() == [
        "Привет мир",
        "Empty translation",
        "Untranslated",
    ]


def test_translate_raws_translates_objects_and_handles_unencodable_chars(tmp_path: Path) -> None:
    po_path = tmp_path / "objects.po"
    catalog = Catalog()
    catalog.add("[NAME:dwarf:dwarves:dwarven]", string="[NAME:дварф:дварфы:дварфийский]")
    _write_po(po_path, catalog)

    raws_dir = tmp_path / "raws"
    raws_dir.mkdir()
    creature = raws_dir / "creature_standard.txt"
    creature.write_text(
        "creature_standard\n[OBJECT:CREATURE]\n[CREATURE:DWARF]\n[NAME:dwarf:dwarves:dwarven]\n",
        encoding="cp437",
    )
    language = raws_dir / "language_words.txt"
    language.write_text("language_words\n[OBJECT:LANGUAGE]\n", encoding="cp437")

    translate_raws.main(po_path, raws_dir, encoding="utf-8")

    assert "[NAME:дварф:дварфы:дварфийский]" in creature.read_text(encoding="utf-8")
    assert language.read_text(encoding="cp437") == "language_words\n[OBJECT:LANGUAGE]\n"

    # Exercise UnicodeEncodeError fallback (backslashreplace) when target encoding cannot encode Cyrillic.
    ascii_dir = tmp_path / "ascii_raws"
    ascii_dir.mkdir()
    ascii_creature = ascii_dir / "creature_standard.txt"
    ascii_creature.write_text(
        "creature_standard\n[OBJECT:CREATURE]\n[CREATURE:DWARF]\n[NAME:dwarf:dwarves:dwarven]\n",
        encoding="cp437",
    )

    translate_raws.main(po_path, ascii_dir, encoding="ascii")

    content = ascii_creature.read_text(encoding="ascii")
    assert "\\u0434" in content
