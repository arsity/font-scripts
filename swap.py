#!/usr/bin/env python3
"""
swap_glyphs.py - Swap glyph mappings between Unicode codepoints in an OTF/TTF font.

Usage:
    uv run --with fonttools swap_glyphs.py <input_font> <output_font>
"""

from fontTools.ttLib import TTFont


def swap_glyphs(font_path: str, output_path: str, swaps: list[tuple[int, int]]) -> None:
    font = TTFont(font_path)

    for cp_a, cp_b in swaps:
        char_a = chr(cp_a)
        char_b = chr(cp_b)
        print(f"Swapping '{char_a}' (U+{cp_a:04X}) <-> '{char_b}' (U+{cp_b:04X})")

        seen_cmap_ids: set[int] = set()

        for table in font["cmap"].tables:
            cmap_id = id(table.cmap)
            if cmap_id in seen_cmap_ids:
                continue
            seen_cmap_ids.add(cmap_id)

            a_glyph = table.cmap.get(cp_a)
            b_glyph = table.cmap.get(cp_b)

            if a_glyph is None and b_glyph is None:
                continue

            print(
                f"  subtable fmt={table.format} "
                f"platform={table.platformID}: "
                f"'{char_a}'→{a_glyph}  <->  '{char_b}'→{b_glyph}"
            )

            if a_glyph is not None:
                table.cmap[cp_b] = a_glyph
            elif cp_b in table.cmap:
                del table.cmap[cp_b]

            if b_glyph is not None:
                table.cmap[cp_a] = b_glyph
            elif cp_a in table.cmap:
                del table.cmap[cp_a]

    font.save(output_path)
    print(f"\nSaved → {output_path}")


def verify(font_path: str, codepoints: list[int]) -> None:
    font = TTFont(font_path)
    cmap = font.getBestCmap()
    print(f"\nVerification: {font_path}")
    for cp in codepoints:
        print(f"  U+{cp:04X} '{chr(cp)}' -> {cmap.get(cp, '[not found]')}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print(f"Usage: python {sys.argv[0]} <input_font> <output_font>")
        sys.exit(1)

    SWAPS = [
        (ord("/"), ord("\\")),  # '/' <-> '\'
        (ord("*"), ord("#")),  # '*' <-> '#'
    ]

    swap_glyphs(sys.argv[1], sys.argv[2], SWAPS)

    verify(
        sys.argv[2], [ord(c) for pair in SWAPS for c in (chr(pair[0]), chr(pair[1]))]
    )
