#!/usr/bin/env python3
"""
rename_font.py - Rename font family and related name entries.
"""

from fontTools.ttLib import TTFont

# name 表里常用的 nameID
NAME_IDS = {
    1: "Family name",  # 字体家族名（菜单里显示的）
    2: "Subfamily name",  # 字重/样式（Regular, Bold, Italic...）
    4: "Full name",  # 完整名称
    6: "PostScript name",  # PostScript 名（不能有空格）
    16: "Typographic family",  # 优先级更高的家族名（现代 app 会读这个）
    17: "Typographic subfamily",
}


def rename_font(font_path: str, output_path: str, new_names: dict[int, str]) -> None:
    """
    Rename font name table entries.

    Args:
        font_path: Input font path
        output_path: Output font path
        new_names: Dict of {nameID: new_string}
    """
    font = TTFont(font_path)
    name_table = font["name"]

    for name_id, new_value in new_names.items():
        records = name_table.names
        updated = False
        for record in records:
            if record.nameID == name_id:
                print(
                    f"  nameID {name_id} ({NAME_IDS.get(name_id, '?')}): "
                    f"'{record.toUnicode()}' -> '{new_value}'"
                )
                record.string = new_value.encode(
                    "utf-16-be" if record.platformID == 3 else "latin-1",
                    errors="replace",
                )
                updated = True

        if not updated:
            print(
                f"  nameID {name_id} ({NAME_IDS.get(name_id, '?')}): "
                f"[NEW] -> '{new_value}'"
            )
            name_table.setName(new_value, name_id, 3, 1, 0x0409)

    font.save(output_path)
    print(f"\nSaved to: {output_path}")


def inspect_names(font_path: str) -> None:
    font = TTFont(font_path)
    print(f"Font name records in: {font_path}\n")
    for record in sorted(font["name"].names, key=lambda r: r.nameID):
        try:
            value = record.toUnicode()
        except Exception:
            value = repr(record.string)
        print(f"  nameID {record.nameID:3d} | platform {record.platformID} | {value}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print(f"Usage:")
        print(f"  python {sys.argv[0]} inspect <font>")
        print(f"  python {sys.argv[0]} rename <input_font> <output_font>")
        sys.exit(1)

    if sys.argv[1] == "inspect":
        inspect_names(sys.argv[2])

    elif sys.argv[1] == "rename":
        new_names = {
            1: "My Font",  # Family name
            4: "My Font Regular",  # Full name
            6: "MyFont-Regular",  # PostScript name
            # 16: "MyFont",  # Typographic family
        }
        rename_font(sys.argv[2], sys.argv[3], new_names)
