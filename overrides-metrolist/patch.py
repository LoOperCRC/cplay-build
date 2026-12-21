#!/usr/bin/env python3
"""Marca CPlay sobre Metrolist: nombre, id y paleta teal."""
import sys
import pathlib

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def patch(path, old, new, label):
    text = path.read_text(encoding="utf-8")
    if old not in text:
        if new in text:
            print("ya aplicado:", label)
            return
        raise SystemExit("NO SE ENCONTRO: " + label)
    path.write_text(text.replace(old, new, 1), encoding="utf-8")
    print("aplicado:", label)


strings = root / "shared/src/commonMain/composeResources/values/strings.xml"
patch(strings,
      '<string name="app_name" translatable="false">Metrolist</string>',
      '<string name="app_name" translatable="false">CPlay</string>',
      "nombre CPlay")
patch(strings,
      '<string name="app_name_debug" translatable="false">Metrolist Debug</string>',
      '<string name="app_name_debug" translatable="false">CPlay Debug</string>',
      "nombre debug CPlay")

settings = root / "shared/src/commonMain/kotlin/com/metrolist/shared/settings/Settings.kt"
patch(settings,
      "var themeMode by preference(ThemeMode.AUTO)",
      "var themeMode by preference(ThemeMode.DARK)",
      "tema oscuro por defecto")

theme = root / "shared/src/commonMain/kotlin/com/metrolist/shared/ui/theme/Theme.kt"
patch(theme, "primary = Color(0xFF1B5E20)", "primary = Color(0xFF008080)", "primario teal")
patch(theme, "secondary = Color(0xFF388E3C)", "secondary = Color(0xFF26A69A)", "secundario teal")
patch(theme, "primary = Color(0xFF81C784)", "primary = Color(0xFF4DB6AC)", "primario teal oscuro")
patch(theme, "secondary = Color(0xFFA5D6A7)", "secondary = Color(0xFF80CBC4)", "secundario teal oscuro")

for path, needles in {
    strings: ["CPlay"],
    settings: ["ThemeMode.DARK)"],
    theme: ["0xFF008080", "0xFF4DB6AC"],
}.items():
    text = path.read_text(encoding="utf-8")
    for needle in needles:
        if needle not in text:
            raise SystemExit("VERIFICACION FALLIDA: %s en %s" % (needle, path))
print("verificacion OK")
