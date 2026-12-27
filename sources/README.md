# sources

Original documents for document intake (see `CONTRIBUTING.md` section 11).
Maintainers only.

- `official/`: official Apollo documentation in an editable format, such as
  ODT. The original is leading: knowledge base files generated from it carry
  `generated_from: sources/official/<file>` and are never edited by hand.
  Each original has a converter in `tools/intake/`.

| Original | Converter | Generated files |
|---|---|---|
| `official/AC68080PRM.odt` (68080 Programmer's Reference Manual) | none: it describes several older cores at once. The pages use it as a source below the decoder sheet | |
| `official/coding-guidelines/coding.txt` (Gunnar's Simply 68080 coding guidelines, watched nightly) | `tools/intake/codingguide.py` | `core/cpu-68080/coding-guidelines.md` |
| `official/cpu-decoder/decoder_cpu.ods` (Gunnar's 68080 decoder sheet, watched nightly) | `tools/intake/cpudecoder.py` | `core/cpu-68080/decoder/`; then `tools/intake/prm68080.py` for the instruction pages in `core/cpu-68080/prm/` |

`official/watch.json` lists the originals that `tools/watch/gunnar_docs.py`
checks every night for a newer published version (CONTRIBUTING.md section 11).

This folder is not knowledge base content. AI agents read the generated
files, not these originals.
