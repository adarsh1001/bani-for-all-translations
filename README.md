# Bani For All: translations

Teekas and translations of gurbani as add-on files for
[Bani For All](https://github.com/adarsh1001/bani-for-all), the offline,
open-source gurbani app.

The app ships with gurbani only, to stay small. People who want a teeka or a
translation download its file here and open it in the app, one file per
translation (support in the app is coming in a future version). The app
itself never goes online.

## Available

| File | Text | Language | Covers | Size |
|---|---|---|---|---|
| `faridkot-teeka.sqlite` | Faridkot Wala Teeka (ਫਰੀਦਕੋਟ ਵਾਲਾ ਟੀਕਾ), Giani Badan Singh and the Nirmala scholars | Punjabi (Gurmukhi) | Sri Guru Granth Sahib Ji, Angs 1-1429 (55,369 lines) | 15.6 MB (3.5 MB zipped) |

Download from [Releases](../../releases/latest). Each release lists the files'
SHA-256 checksums. The `.zip` holds the same `.sqlite` file, smaller to
download.

Credits, sources and the copyright status of each text are in
[NOTICE.md](NOTICE.md). **Every text here is public domain.** The text is
exactly as in the [Shabad OS](https://github.com/shabados/shabados) database:
nothing added, removed or changed.

## File format

Each file is a SQLite database:

```sql
CREATE TABLE meta  (key TEXT PRIMARY KEY NOT NULL, value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE lines (line_id TEXT PRIMARY KEY NOT NULL, text TEXT NOT NULL) WITHOUT ROWID;
```

- `lines`: one row per line of gurbani that has this translation, keyed by
  Shabad OS's line ID (the same IDs as the app's gurbani database).
- `meta`: `format` (`bani-for-all-translation`), `format_version` (`1`, also
  in `PRAGMA user_version`), `id` (Shabad OS's ID for the source, e.g.
  `NKFT`), `name_en`, `name_pa`, `language`, `scripture`, `line_count`,
  `credit`, `license`, `shabados_commit`, `shabados_date`.

In the Faridkot Teeka, `☬` marks where the teeka moves from explaining a line
to introducing what follows (as in Shabad OS's data). 39 private-use
characters (U+F02B, U+F02C, U+F02E), left over from the digital edition's
typing font, sit inside a few quoted words; like everything else, they are
kept as Shabad OS has them.

## Building

```sh
python3 tools/build.py --checkout path/to/shabados
```

The checkout must be of [shabados/shabados](https://github.com/shabados/shabados)
at the commit in `shabados.lock.json`, the same pin as the app's data. A
sparse checkout of `database/collections` is enough. Python 3.11+, no other
dependencies. Builds are deterministic: the same commit gives the same bytes.
Output goes to `build/`, with `SHA256SUMS`.

## License

The build script is under the [MIT License](LICENSE). The texts are public
domain; see [NOTICE.md](NOTICE.md).
