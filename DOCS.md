# CLI commands

The CLI is a separate uv project in the `cli/` directory with its own lockfile and is not included in the built library package. Run commands from the repository root using `uv run --project cli <command>`.

## `convert`

**Usage**:

```console
$ uv run --project cli convert [OPTIONS] COMMAND [ARGS]...
```

**Options**:

* `--help`: Show this message and exit.

**Commands**:

* `find_encoding`
* `hardcoded_to_csv`
* `objects_to_csv`

### `convert find_encoding`

Compare encodings before exporting a UTF-8 PO file with `hardcoded_to_csv`.

```console
$ uv run --project cli convert find_encoding hardcoded_steam.po cp437 cp1251
```

Omit the encoding names to compare `cp437`, `cp850`, `cp852`, `cp857`, `cp866`,
`cp1251` and `latin3`. The command checks both the original and the cleaned
translation in each row that would be exported. It does not write a CSV.

The encoding with the fewest unencodable characters comes first. Repeated
characters count each time, and ties keep the input order. A zero means the
sample needs no replacements, not that the game or font supports the encoding.

### `convert hardcoded_to_csv`

Convert a po file into a csv file in a specified encoding

**Usage**:

```console
$ uv run --project cli convert hardcoded_to_csv [OPTIONS] PO_FILE CSV_FILE ENCODING
```

**Arguments**:

* `PO_FILE`: [required]
* `CSV_FILE`: [required]
* `ENCODING`: [required]

**Options**:

* `--preserve-spaces` skips leading and trailing space corrections and warns about spacing differences after Unicode cleanup. Unicode cleanup still runs, including conversion of non-breaking and ideographic spaces to ordinary spaces.
* `--errors-file-path PATH` writes the diagnostics collected during conversion to a UTF-8 file.
* `--help`: Show this message and exit.

## `create_pot`

**Usage**:

```console
$ uv run --project cli create_pot [OPTIONS] COMMAND [ARGS]...
```

**Options**:

* `--help`: Show this message and exit.

**Commands**:

* `from_steam_text`
* `from_string_dump`
* `from_lua`
* `from_raw_objects`
* `from_speech`

### `create_pot from_steam_text`

**Usage**:

```console
$ uv run --project cli create_pot from_steam_text [OPTIONS] VANILLA_PATH DESTINATION_PATH
```

**Arguments**:

* `VANILLA_PATH`: [required]
* `DESTINATION_PATH`: [required]

**Options**:

* `--source-encoding TEXT`: [default: cp437]
* `--help`: Show this message and exit.

### `create_pot from_string_dump`

**Usage**:

```console
$ uv run --project cli create_pot from_string_dump [OPTIONS] SOURCE_FILE DESTINATION_FILE
```

**Arguments**:

* `SOURCE_FILE`: [required]
* `DESTINATION_FILE`: [required]

**Options**:

* `--no-ignore / --no-no-ignore`: [default: no-no-ignore]
* `--help`: Show this message and exit.

## Other command group

* `translate`: `plain_text` and `raws`

Run `uv run --project cli translate --help` for command options.
