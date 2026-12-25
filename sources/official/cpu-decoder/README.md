# 68080 decoder sheet: read the rules first

`decoder_cpu.ods` is Gunnar's decoder sheet. It leads for encodings, but it
does not show everything needed to read it. For example, every AMMX row
shows bit 6 = 0, while the 128-bit forms need word 2 bit 6 = 1.

Before you encode or test anything from this sheet, read
[core/cpu-68080/decoder-reading-rules.md](../../../core/cpu-68080/decoder-reading-rules.md).
It holds the core developer's rules that go with the sheet, the colour legend
and the known errors. Check that page again with every new sheet release.
