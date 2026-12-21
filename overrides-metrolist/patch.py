#!/usr/bin/env python3
"""Marca CPlay sobre Metrolist: nombre, id, version, paleta teal, icono y textos."""
import re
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


# ---------- 1. identidad de la app ----------
gradle_props = root / "gradle.properties"
patch(gradle_props, "appVersion=14.2.0", "appVersion=2.0.0", "versionName 2.0.0")

app_gradle = root / "androidApp/build.gradle.kts"
patch(app_gradle, 'applicationId = "com.metrolist.music"', 'applicationId = "cr.cplay"', "paquete cr.cplay")
patch(app_gradle, "versionCode = 157", "versionCode = 2000000", "versionCode 2000000")

# ---------- 2. tema oscuro por defecto ----------
settings = root / "shared/src/commonMain/kotlin/com/metrolist/shared/settings/Settings.kt"
patch(settings, "var themeMode by preference(ThemeMode.AUTO)", "var themeMode by preference(ThemeMode.DARK)", "tema oscuro por defecto")

theme = root / "shared/src/commonMain/kotlin/com/metrolist/shared/ui/theme/Theme.kt"
patch(theme, "primary = Color(0xFF1B5E20)", "primary = Color(0xFF008080)", "primario teal")
patch(theme, "secondary = Color(0xFF388E3C)", "secondary = Color(0xFF26A69A)", "secundario teal")
patch(theme, "primary = Color(0xFF81C784)", "primary = Color(0xFF4DB6AC)", "primario teal oscuro")
patch(theme, "secondary = Color(0xFFA5D6A7)", "secondary = Color(0xFF80CBC4)", "secundario teal oscuro")

# ---------- 3. textos visibles: Metrolist -> CPlay ----------
KEEP_KEYS = {"account_menu_license"}  # atribución GPL: se queda
SKIP_PREFIX = ("credits_",)

STR_ENTRY = re.compile(r'(<string\s+name="([^"]+)"[^>]*>)(.*?)(</string>)', re.S)

for path in sorted((root / "shared/src/commonMain/composeResources").glob("values*/strings.xml")):
    text = path.read_text(encoding="utf-8")
    if "Metrolist" not in text:
        continue

    def repl(m):
        key = m.group(2)
        if key in KEEP_KEYS or key.startswith(SKIP_PREFIX):
            return m.group(0)
        return m.group(1) + m.group(3).replace("Metrolist", "CPlay") + m.group(4)

    new_text = STR_ENTRY.sub(repl, text)
    if new_text != text:
        path.write_text(new_text, encoding="utf-8")

strings = root / "shared/src/commonMain/composeResources/values/strings.xml"
patch(strings,
      '<string name="app_name" translatable="false">Metrolist</string>',
      '<string name="app_name" translatable="false">CPlay</string>',
      "nombre CPlay")
patch(strings,
      '<string name="app_name_debug" translatable="false">Metrolist Debug</string>',
      '<string name="app_name_debug" translatable="false">CPlay Debug</string>',
      "nombre debug CPlay")
patch(strings,
      '<string name="account_menu_license" translatable="false">GPL-3.0 MetrolistGroup</string>',
      '<string name="account_menu_license" translatable="false">GPL-3.0 MetrolistGroup / CPlay</string>',
      "licencia GPL-3")
patch(strings,
      '<string name="credits_license_desc">Metrolist is licensed under GPL-3.0</string>',
      '<string name="credits_license_desc">CPlay is a modified fork of Metrolist (MetrolistGroup), licensed under GPL-3.0</string>',
      "credito GPL-3 en About")

# ---------- 4. icono: la C con el play adentro ----------
FG = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#00000000"
        android:pathData="M74.5,38 A26,26 0 1 0 74.5,70"
        android:strokeColor="#FFFFFF"
        android:strokeLineCap="round"
        android:strokeWidth="12" />
    <path
        android:fillColor="#FFFFFF"
        android:pathData="M48,45 L63,54 L48,63 Z" />
</vector>
'''

BG = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#008080"
        android:pathData="M0,0h108v108h-108z" />
</vector>
'''

MONO = '''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#00000000"
        android:pathData="M74.5,38 A26,26 0 1 0 74.5,70"
        android:strokeColor="#000000"
        android:strokeLineCap="round"
        android:strokeWidth="12" />
    <path
        android:fillColor="#000000"
        android:pathData="M48,45 L63,54 L48,63 Z" />
</vector>
'''

res = root / "androidApp/src/main/res/drawable"
(res / "ic_launcher_foreground.xml").write_text(FG, encoding="utf-8")
(res / "app_icon_original_background.xml").write_text(BG, encoding="utf-8")
(res / "ic_launcher_monochrome.xml").write_text(MONO, encoding="utf-8")
print("aplicado: icono CPlay (C + play)")

# ---------- 5. verificacion ----------
checks = {
    app_gradle: ['applicationId = "cr.cplay"', "versionCode = 2000000"],
    gradle_props: ["appVersion=2.0.0"],
    settings: ["ThemeMode.DARK)"],
    theme: ["0xFF008080", "0xFF4DB6AC"],
    strings: ['<string name="app_name" translatable="false">CPlay</string>', "GPL-3.0 MetrolistGroup"],
    res / "ic_launcher_foreground.xml": ["M74.5,38 A26,26", "M48,45 L63,54"],
}
for path, needles in checks.items():
    text = path.read_text(encoding="utf-8")
    for needle in needles:
        if needle not in text:
            raise SystemExit("VERIFICACION FALLIDA: %s en %s" % (needle, path))

leftover = 0
for path in (root / "shared/src/commonMain/composeResources").glob("values*/strings.xml"):
    for line in path.read_text(encoding="utf-8").splitlines():
        if "Metrolist" in line and "<string" in line:
            key = re.search(r'name="([^"]+)"', line)
            k = key.group(1) if key else "?"
            if k in KEEP_KEYS or k.startswith(SKIP_PREFIX):
                continue
            leftover += 1
print("textos con Metrolist visibles restantes:", leftover)
if leftover:
    raise SystemExit("QUEDAN TEXTOS CON MARCA ORIGINAL")
print("verificacion OK")
