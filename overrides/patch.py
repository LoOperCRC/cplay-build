#!/usr/bin/env python3
"""CPlay build patches applied on top of the WizeStream clone."""
import sys
import pathlib

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
tabs = root / "app/src/main/java/org/schabi/newpipe/settings/tabs/Tab.java"
helper = root / "app/src/main/java/org/schabi/newpipe/settings/tabs/TabsJsonHelper.java"
main = root / "app/src/main/java/org/schabi/newpipe/MainActivity.java"

# El archivo de ordenamiento vive en overrides/ raiz: copiarlo a la ruta real de la app.
ordering = root / "app/src/main/java/org/schabi/newpipe/fragments/list/search/SearchResultOrdering.kt"
legacy = root / "SearchResultOrdering.kt"
if legacy.exists():
    ordering.write_text(legacy.read_text())
    print("copiado: SearchResultOrdering.kt a la ruta de la app")
if "groupVersions" not in ordering.read_text():
    raise SystemExit("VERIFICACION FALLIDA: SearchResultOrdering sin groupVersions")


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

patch(
    ordering,
    "    @JvmStatic\n    fun arrange(items: List<InfoItem>, order: Int, minimum: Long, maximum: Long): List<InfoItem> {",
    "    @Volatile\n"
    "    private var showAllVersions = false\n"
    "\n"
    "    @JvmStatic\n"
    "    fun isShowAllVersions(): Boolean = showAllVersions\n"
    "\n"
    "    @JvmStatic\n"
    "    fun setShowAllVersions(value: Boolean) {\n"
    "        showAllVersions = value\n"
    "    }\n"
    "\n"
    "    @JvmStatic\n"
    "    @JvmOverloads\n"
    "    fun arrange(\n"
    "        items: List<InfoItem>,\n"
    "        order: Int,\n"
    "        minimum: Long,\n"
    "        maximum: Long,\n"
    "        group: Boolean = true\n"
    "    ): List<InfoItem> {",
    "arrange con interruptor de versiones",
)
patch(
    ordering,
    "        val onePerSong = groupVersions(unique)",
    "        val onePerSong = if (group) groupVersions(unique) else unique",
    "agrupar solo si el chip esta apagado",
)
patch(
    ordering,
    "        val uploader = normalize(stream.uploaderName ?: \"\")\n",
    "",
    "una fila por cancion sin importar el canal",
)
patch(
    ordering,
    "        return \"${stream.serviceId}|$uploader|$title|$bucket\"",
    "        return \"${stream.serviceId}|$title|$bucket\"",
    "clave de agrupacion por cancion",
)

search = root / "app/src/main/java/org/schabi/newpipe/fragments/list/search/SearchFragment.java"
patch(
    search,
    "        DownloadedAvailabilityIndex.INSTANCE.getUpdates().observe(getViewLifecycleOwner(),",
    "        org.schabi.newpipe.fragments.list.search.CPlayVersionsChip.install(\n"
    "                searchBinding.searchDownloadedOnly, this::renderSearchItems);\n"
    "        DownloadedAvailabilityIndex.INSTANCE.getUpdates().observe(getViewLifecycleOwner(),",
    "chip de versiones en la busqueda",
)
patch(
    search,
    "        final List<InfoItem> unique = SearchResultOrdering.arrange(\n"
    "                collectedSearchItems, 0, 0, 0);",
    "        final List<InfoItem> unique = SearchResultOrdering.arrange(\n"
    "                collectedSearchItems, 0, 0, 0, false);",
    "guardar todas las versiones en la lista",
)
patch(
    search,
    "        final List<InfoItem> ordered = SearchResultOrdering.arrange(collectedSearchItems,\n"
    "                durationOrder, minimumDuration, maximumDuration);",
    "        final List<InfoItem> ordered = SearchResultOrdering.arrange(collectedSearchItems,\n"
    "                durationOrder, minimumDuration, maximumDuration,\n"
    "                !SearchResultOrdering.isShowAllVersions());",
    "agrupar o no segun el chip",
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
    search: ["CPlayVersionsChip.install", "!SearchResultOrdering.isShowAllVersions()"],
    ordering: ["fun isShowAllVersions", "if (group) groupVersions(unique)"],
}
for path, needles in checks.items():
    text = path.read_text()
    for needle in needles:
        if needle not in text:
            raise SystemExit("VERIFICACION FALLIDA: %s en %s" % (needle, path))
print("verificacion OK")
