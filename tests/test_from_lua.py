from pathlib import Path

from df_translation_toolkit.create_pot.from_lua import extract_translatables_batch


def test_extract_translatables_batch_skips_ignored_files(tmp_path: Path) -> None:
    """Ensure files in SKIP_FILES (language.lua, generators.lua) are skipped."""
    init_dir = tmp_path / "data" / "init"
    init_dir.mkdir(parents=True)

    generators_file = init_dir / "generators.lua"
    generators_file.write_text('local m_type = "metal"\n', encoding="utf-8")

    language_file = init_dir / "language.lua"
    language_file.write_text('local word = "hello"\n', encoding="utf-8")

    other_file = init_dir / "other.lua"
    other_file.write_text('local greeting = "Hello world"\n', encoding="utf-8")

    items = list(
        extract_translatables_batch(
            tmp_path,
            [generators_file, language_file, other_file],
            "utf-8",
        ),
    )

    assert len(items) == 1
    assert items[0].text == "Hello world"
    assert items[0].source_file == "data/init/other.lua"
