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

# --- Colores de marca fijos (sin tema dinamico de Material 3) ---
styles = root / "app/src/main/res/values/styles.xml"
patch(
    styles,
    "    <style name=\"ThemeOverlay_wizestream_ThemeColor_wizestream\">\n"
    "        <item name=\"colorPrimary\">#46674F</item>\n"
    "        <item name=\"colorPrimaryFixedDim\">#AED4AF</item>\n"
    "        <item name=\"colorOnPrimary\">#FFFFFF</item>\n"
    "        <item name=\"colorPrimaryDark\">#C9ECCB</item>\n"
    "        <item name=\"colorPrimaryContainer\">#C9ECCB</item>\n"
    "        <item name=\"colorOnPrimaryContainer\">#01210D</item>\n"
    "        <item name=\"colorSecondary\">#52634F</item>\n"
    "        <item name=\"colorOnSecondary\">#FFFFFF</item>\n"
    "        <item name=\"colorAccent\">#52634F</item>\n"
    "        <item name=\"colorControlActivated\">#46674F</item>\n"
    "        <item name=\"colorSecondaryContainer\">#D5E8CF</item>\n"
    "        <item name=\"colorOnSecondaryContainer\">#10200F</item>\n"
    "    </style>",
    "    <style name=\"ThemeOverlay_wizestream_ThemeColor_wizestream\">\n"
    "        <item name=\"colorPrimary\">#008080</item>\n"
    "        <item name=\"colorPrimaryFixedDim\">#80CBC4</item>\n"
    "        <item name=\"colorOnPrimary\">#FFFFFF</item>\n"
    "        <item name=\"colorPrimaryDark\">#4DB6AC</item>\n"
    "        <item name=\"colorPrimaryContainer\">#B2DFDB</item>\n"
    "        <item name=\"colorOnPrimaryContainer\">#00332E</item>\n"
    "        <item name=\"colorSecondary\">#00695C</item>\n"
    "        <item name=\"colorOnSecondary\">#FFFFFF</item>\n"
    "        <item name=\"colorAccent\">#00897B</item>\n"
    "        <item name=\"colorControlActivated\">#008080</item>\n"
    "        <item name=\"colorSecondaryContainer\">#B2DFDB</item>\n"
    "        <item name=\"colorOnSecondaryContainer\">#00251F</item>\n"
    "    </style>",
    "paleta teal de marca",
)

keys = root / "app/src/main/res/values/settings_keys.xml"
patch(
    keys,
    '<string name="default_theme_color_value">@string/theme_color_follow_system_value</string>',
    '<string name="default_theme_color_value">@string/theme_color_wizestream_value</string>',
    "color de tema por defecto = marca",
)
patch(
    keys,
    '<string name="custom_theme_color_default">#C62026</string>',
    '<string name="custom_theme_color_default">#008080</string>',
    "color personalizado por defecto = teal",
)

theme = root / "app/src/main/java/org/schabi/newpipe/util/ThemeHelper.java"
patch(
    theme,
    "    public static boolean shouldApplyDynamicColors(final Context context) {\n"
    "        return !isMonochromeSelected(context) && !isEyeComfortSelected(context)\n"
    "                && context instanceof Activity\n"
    "                && (isFollowSystemThemeColor(context) || getCustomThemeColor(context) != null);\n"
    "    }",
    "    public static boolean shouldApplyDynamicColors(final Context context) {\n"
    "        // CPlay: siempre color de marca, nunca el tema dinamico del sistema.\n"
    "        return false;\n"
    "    }",
    "sin tema dinamico",
)
patch(
    theme,
    "        if (packValue != null) {\n"
    "            return packValue;\n"
    "        }\n"
    "        return PreferenceManager.getDefaultSharedPreferences(context).getString(\n"
    "                context.getString(R.string.theme_color_key),\n"
    "                context.getString(R.string.default_theme_color_value));",
    "        if (packValue != null) {\n"
    "            return packValue;\n"
    "        }\n"
    "        final String stored = PreferenceManager.getDefaultSharedPreferences(context).getString(\n"
    "                context.getString(R.string.theme_color_key),\n"
    "                context.getString(R.string.default_theme_color_value));\n"
    "        // CPlay: 'seguir al sistema' se resuelve con la paleta de marca.\n"
    "        return \"follow_system\".equals(normalizeThemeColorValue(stored))\n"
    "                ? \"wizestream\" : stored;",
    "seguir al sistema usa la marca",
)

# --- La busqueda nunca debe quedar colgada sin mensaje ---
patch(
    search,
    "                getSelectedSortFilterIds())\n"
    "                .subscribeOn(Schedulers.io())\n"
    "                .observeOn(AndroidSchedulers.mainThread())\n"
    "                .doOnEvent((searchResult, throwable) -> isLoading.set(false))\n"
    "                .subscribe(this::handleResult, this::onItemError);",
    "                getSelectedSortFilterIds())\n"
    "                .timeout(45, TimeUnit.SECONDS)\n"
    "                .subscribeOn(Schedulers.io())\n"
    "                .observeOn(AndroidSchedulers.mainThread())\n"
    "                .doOnEvent((searchResult, throwable) -> isLoading.set(false))\n"
    "                .subscribe(this::handleResult, this::onItemError);",
    "limite de tiempo en la busqueda",
)

# --- La busqueda no debe caerse por un resultado con formato nuevo ---
collector = root / "app/src/main/java/org/schabi/newpipe/extractor/InfoItemsCollector.java"
patch(
    collector,
    "        } catch (final ParsingException e) {\n"
    "            addError(e);\n"
    "        }\n"
    "    }",
    "        } catch (final ParsingException e) {\n"
    "            addError(e);\n"
    "        } catch (final RuntimeException e) {\n"
    "            // CPlay: un item con formato inesperado no debe tirar toda la busqueda.\n"
    "            addError(new ParsingException(\"Item omitido\", e));\n"
    "        }\n"
    "    }",
    "un item roto no rompe la busqueda",
)

streamItem = root / "app/src/main/java/org/schabi/newpipe/extractor/services/youtube/extractors/YoutubeStreamInfoItemExtractor.java"
patch(
    streamItem,
    "    public StreamType getStreamType() {\n"
    "        if (cachedStreamType != null) {",
    "    public StreamType getStreamType() {\n"
    "        try {\n"
    "            return getStreamTypeInternal();\n"
    "        } catch (final RuntimeException e) {\n"
    "            return StreamType.VIDEO_STREAM;\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private StreamType getStreamTypeInternal() {\n"
    "        if (cachedStreamType != null) {",
    "tipo de resultado tolerante",
)

upcoming = root / "app/src/main/java/org/schabi/newpipe/extractor/services/youtube/extractors/YoutubeUpcomingMetadata.kt"
patch(
    upcoming,
    "    fun status(video: JsonObject, streamType: StreamType): Boolean? {",
    "    fun status(video: JsonObject, streamType: StreamType): Boolean? = try {\n"
    "        statusInternal(video, streamType)\n"
    "    } catch (ignored: Exception) {\n"
    "        null\n"
    "    }\n"
    "\n"
    "    private fun statusInternal(video: JsonObject, streamType: StreamType): Boolean? {",
    "estado de emision tolerante",
)
patch(
    upcoming,
    "    internal fun schedulingTexts(video: JsonObject): List<String> = buildList {",
    "    internal fun schedulingTexts(video: JsonObject): List<String> = try {\n"
    "        schedulingTextsInternal(video)\n"
    "    } catch (ignored: Exception) {\n"
    "        emptyList()\n"
    "    }\n"
    "\n"
    "    private fun schedulingTextsInternal(video: JsonObject): List<String> = buildList {",
    "textos de programacion tolerantes",
)
patch(
    upcoming,
    "    private fun thumbnailBadges(video: JsonObject): List<JsonObject> = video.getObject(\"contentImage\")",
    "    private fun thumbnailBadges(video: JsonObject): List<JsonObject> = try {\n"
    "        thumbnailBadgesInternal(video)\n"
    "    } catch (ignored: Exception) {\n"
    "        emptyList()\n"
    "    }\n"
    "\n"
    "    private fun thumbnailBadgesInternal(video: JsonObject): List<JsonObject> = video.getObject(\"contentImage\")",
    "insignias tolerantes",
)

# --- Arreglo del regex de corchetes (rompia la agrupacion y colgaba la busqueda) ---
_text = ordering.read_text()
_lines = _text.splitlines(True)
for _i, _line in enumerate(_lines):
    if _line.lstrip().startswith("private val BRACKETS = Regex("):
        _lines[_i] = r'    private val BRACKETS = Regex("""[\(\[]([^\)\]]*)[\)\]]""")' + "\n"
        break
else:
    raise SystemExit("NO SE ENCONTRO: linea BRACKETS")
ordering.write_text("".join(_lines))
print("aplicado: regex de corchetes")

# --- Tres cosas del pedido original: filas compactas, corazon y tocar para reproducir ---
adapter = root / "app/src/main/java/org/schabi/newpipe/info_list/InfoListAdapter.java"
patch(
    adapter,
    "    private boolean useMiniVariant = false;",
    "    private boolean useMiniVariant = true;",
    "filas compactas por defecto",
)

mini_layout = root / "app/src/main/res/layout/list_stream_mini_item.xml"
patch(
    mini_layout,
    "</RelativeLayout>",
    '    <ImageButton\n        android:id="@+id/cplay_favorite"\n        android:layout_width="44dp"\n        android:layout_height="44dp"\n        android:layout_alignParentEnd="true"\n        android:layout_centerVertical="true"\n        android:background="?attr/selectableItemBackgroundBorderless"\n        android:contentDescription="Favorito"\n        android:padding="10dp"\n        android:scaleType="fitCenter"\n        android:src="@drawable/ic_favorite_outline"\n        tools:ignore="RtlHardcoded" />\n\n</RelativeLayout>',
    "corazon en la fila",
)
patch(
    mini_layout,
    '        android:id="@+id/itemVideoTitleView"\n'
    '        app:mediaTextRole="videoTitle"\n'
    '        android:layout_width="match_parent"',
    '        android:id="@+id/itemVideoTitleView"\n'
    '        app:mediaTextRole="videoTitle"\n'
    '        android:layout_width="match_parent"\n'
    '        android:layout_toStartOf="@+id/cplay_favorite"',
    "titulo no pisa el corazon",
)
patch(
    mini_layout,
    '        android:id="@+id/itemUploaderView"\n'
    '        app:mediaTextRole="channelName"\n'
    '        android:layout_width="match_parent"',
    '        android:id="@+id/itemUploaderView"\n'
    '        app:mediaTextRole="channelName"\n'
    '        android:layout_width="match_parent"\n'
    '        android:layout_toStartOf="@+id/cplay_favorite"',
    "uploader no pisa el corazon",
)

holder = root / "app/src/main/java/org/schabi/newpipe/info_list/holder/StreamMiniInfoItemHolder.java"
patch(
    holder,
    "        itemUploaderView.setText(item.getUploaderName());",
    "        itemUploaderView.setText(item.getUploaderName());\n"
    "        org.schabi.newpipe.cplay.CPlayFavorites.bind(itemView, item.getUrl());",
    "corazon enlazado en cada fila",
)

base_list = root / "app/src/main/java/org/schabi/newpipe/fragments/list/BaseListFragment.java"
patch(
    base_list,
    "        NavigationHelper.openVideoDetailFragment(requireContext(), getFM(),\n"
    "                selectedItem.getServiceId(), selectedItem.getUrl(), selectedItem.getName(),\n"
    "                selectionQueue, false);",
    "        // CPlay: tocar una cancion la reproduce en la lista, sin abrir otra pantalla.\n"
    "        NavigationHelper.playOnMainPlayer(\n"
    "                (androidx.appcompat.app.AppCompatActivity) requireActivity(),\n"
    "                selectionQueue == null ? new SinglePlayQueue(selectedItem) : selectionQueue);",
    "tocar reproduce en la lista",
)

checks = {
    tabs: ["SEARCH(new SearchTab())", "LIBRARY(new LibraryTab())", "HOME(new HomeTab())"],
    helper: ["Tab.Type.HOME.getTab()", "Tab.Type.SEARCH.getTab()", "Tab.Type.LIBRARY.getTab()"],
    main: ["CPlayResume.maybeRestore(this)"],
    search: ["CPlayVersionsChip.install", "!SearchResultOrdering.isShowAllVersions()"],
    ordering: ["fun isShowAllVersions", "if (group) groupVersions(unique)", r'Regex("""[\(\[]([^\)\]]*)[\)\]]""")'],
    styles: ["colorPrimary\">#008080"],
    collector: ["Item omitido"],
    streamItem: ["getStreamTypeInternal"],
    upcoming: ["statusInternal", "schedulingTextsInternal", "thumbnailBadgesInternal"],
    adapter: ["useMiniVariant = true"],
    mini_layout: ["cplay_favorite", "layout_toStartOf=\"@+id/cplay_favorite\""],
    holder: ["CPlayFavorites.bind"],
    base_list: ["playOnMainPlayer("],
    theme: ["return false;\n    }\n\n    @Nullable\n    public static Integer getCustomThemeColor", "wizestream\" : stored"],
}
for path, needles in checks.items():
    text = path.read_text()
    for needle in needles:
        if needle not in text:
            raise SystemExit("VERIFICACION FALLIDA: %s en %s" % (needle, path))
print("verificacion OK")
