#!/usr/bin/env python3
"""CPlay build patches applied on top of the WizeStream clone."""
import sys
import pathlib

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
tabs = root / "app/src/main/java/org/schabi/newpipe/settings/tabs/Tab.java"
helper = root / "app/src/main/java/org/schabi/newpipe/settings/tabs/TabsJsonHelper.java"
main = root / "app/src/main/java/org/schabi/newpipe/MainActivity.java"


def patch(path, old, new, label):
    text = path.read_text()
    if new.strip() and new in text and old not in text:
        print("ya aplicado:", label)
        return
    if old not in text:
        raise SystemExit("NO SE ENCONTRO: " + label)
    path.write_text(text.replace(old, new, 1))
    print("aplicado:", label)


patch(
    tabs,
    "        TAGS(new TagsTab());",
    "        TAGS(new TagsTab()),\n"
    "        HOME(new HomeTab()),\n"
    "        SEARCH(new SearchTab()),\n"
    "        LIBRARY(new LibraryTab());",
    "enum Type con HOME/SEARCH/LIBRARY",
)

patch(
    helper,
    "            Tab.Type.FEED.getTab(),\n"
    "            Tab.Type.SUBSCRIPTIONS.getTab(),\n"
    "            Tab.Type.DEFAULT_KIOSK.getTab(),\n"
    "            Tab.Type.BOOKMARKS.getTab(),\n"
    "            Tab.Type.HISTORY.getTab());",
    "            Tab.Type.HOME.getTab(),\n"
    "            Tab.Type.SEARCH.getTab(),\n"
    "            Tab.Type.LIBRARY.getTab());",
    "tres destinos por defecto",
)

anchor = (
    "        pluginUpdatePromptController =\n"
    "                new org.schabi.newpipe.plugin.PluginUpdatePromptController(this);\n"
)
patch(
    main,
    anchor,
    anchor
    + "        if (incomingState == null) {\n"
    + "            org.schabi.newpipe.player.recovery.CPlayResume.maybeRestore(this);\n"
    + "        }\n",
    "restaurar ultima cancion al abrir",
)

checks = {
    tabs: ["SEARCH(new SearchTab())", "LIBRARY(new LibraryTab())", "HOME(new HomeTab())"],
    helper: ["Tab.Type.HOME.getTab()", "Tab.Type.SEARCH.getTab()", "Tab.Type.LIBRARY.getTab()"],
    main: ["CPlayResume.maybeRestore(this)"],
}
for path, needles in checks.items():
    text = path.read_text()
    for needle in needles:
        if needle not in text:
            raise SystemExit("VERIFICACION FALLIDA: %s en %s" % (needle, path))
print("verificacion OK")
