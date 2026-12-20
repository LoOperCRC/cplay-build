package org.schabi.newpipe.fragments.list.search

import java.text.Normalizer
import java.util.Locale
import kotlin.math.roundToLong
import org.schabi.newpipe.extractor.InfoItem
import org.schabi.newpipe.extractor.stream.StreamInfoItem
import org.schabi.newpipe.extractor.stream.StreamType

object SearchResultOrdering {
    const val SERVICE_ORDER = 0
    const val LONGEST_FIRST = 1
    const val SHORTEST_FIRST = 2

    private val BRACKETS = Regex("[\\\\(\\\\[]([^\\\\)\\\\]]*)[\\\\)\\\\]]")

    private val NOISE = listOf(
        "official", "oficial", "video", "audio", "lyric", "lyrics", "letra", "letras",
        "hd", "4k", "8k", "1080p", "720p", "mv", "m/v", "visualizer", "remaster",
        "remastered", "remasterizado", "sped up", "speed up", "slowed", "reverb",
        "nightcore", "8d", "live", "en vivo", "en directo", "directo", "cover",
        "version", "acoustic", "acustico", "unplugged", "instrumental", "karaoke",
        "demo", "deluxe", "bonus", "extended", "remix", "edit", "feat", "ft.", "prod"
    )

    @JvmStatic
    fun hoursToSeconds(value: String): Long {
        if (value.isBlank()) return 0
        val hours = value.trim().toDouble()
        require(hours.isFinite() && hours >= 0 && hours <= 1_000_000)
        return (hours * 3600).roundToLong()
    }

    @JvmStatic
    fun secondsToHours(value: Long): String = if (value == 0L) "" else (value / 3600.0).toString()

    @JvmStatic
    fun validate(order: Int, minimum: Long, maximum: Long) {
        require(order in SERVICE_ORDER..SHORTEST_FIRST)
        require(minimum >= 0 && maximum >= 0 && (maximum == 0L || minimum <= maximum))
    }

    @JvmStatic
    fun arrange(items: List<InfoItem>, order: Int, minimum: Long, maximum: Long): List<InfoItem> {
        validate(order, minimum, maximum)
        val ranged = minimum > 0 || maximum > 0
        val unique = items.distinctBy { Triple(it.serviceId, it.infoType, it.url) }
        val onePerSong = groupVersions(unique)
        val matches = if (!ranged) {
            onePerSong
        } else {
            onePerSong.filter {
                val duration = knownDuration(it)
                duration != null && duration >= minimum && (maximum == 0L || duration <= maximum)
            }
        }
        if (order == SERVICE_ORDER) return matches
        return matches.sortedWith { first, second ->
            val a = knownDuration(first)
            val b = knownDuration(second)
            when {
                a == null && b == null -> 0
                a == null -> 1
                b == null -> -1
                order == LONGEST_FIRST -> b.compareTo(a)
                else -> a.compareTo(b)
            }
        }
    }

    /**
     * Deja una sola version por cancion: agrupa los videos por servicio, canal, titulo limpio
     * y duracion parecida, y conserva el primero (el mejor ubicado por la busqueda).
     * Los canales y listas quedan intactos y en su lugar.
     */
    @JvmStatic
    fun groupVersions(items: List<InfoItem>): List<InfoItem> {
        val seen = HashSet<String>()
        val result = ArrayList<InfoItem>(items.size)
        for (item in items) {
            if (item !is StreamInfoItem) {
                result.add(item)
                continue
            }
            if (seen.add(versionKey(item))) result.add(item)
        }
        return result
    }

    private fun versionKey(stream: StreamInfoItem): String {
        val title = cleanTitle(stream.name)
        val uploader = normalize(stream.uploaderName ?: "")
        val bucket = if (stream.duration > 0) ((stream.duration + 2) / 5).toString() else "x"
        return "${stream.serviceId}|$uploader|$title|$bucket"
    }

    private fun normalize(text: String): String {
        val lower = text.lowercase(Locale.ROOT).trim()
        val stripped = Normalizer.normalize(lower, Normalizer.Form.NFD)
            .replace(Regex("\\p{Mn}+"), "")
        return stripped.replace(Regex("\\s+"), " ").trim()
    }

    private fun isNoise(text: String): Boolean {
        val n = normalize(text)
        return NOISE.any { n == it || n.contains(it) }
    }

    private fun cleanTitle(rawTitle: String): String {
        var working = rawTitle.replace('\u00A0', ' ').trim()
        val kept = ArrayList<String>()
        working = BRACKETS.replace(working) { match ->
            val inner = match.groupValues[1]
            if (isNoise(inner)) "" else { kept.add(inner); "" }
        }
        var title = (listOf(working) + kept).joinToString(" ")
            .replace(Regex("\\s+"), " ")
            .trim()
        val parts = title.split("|").map { it.trim() }.filter { it.isNotEmpty() }
        if (parts.size > 1) {
            val useful = parts.filter { !isNoise(it) }
            title = if (useful.isEmpty()) parts.first() else useful.joinToString(" ")
        }
        val dash = title.split(" - ").map { it.trim() }.filter { it.isNotEmpty() }
        if (dash.size >= 2 && isNoise(dash.last())) title = dash.first()
        title = title.replace(Regex("\\s*[-–—]\\s*$"), "").replace(Regex("\\s+"), " ").trim()
        return normalize(if (title.isEmpty()) rawTitle else title)
    }

    private fun knownDuration(item: InfoItem): Long? {
        val stream = item as? StreamInfoItem ?: return null
        if (stream.streamType == StreamType.LIVE_STREAM || stream.streamType == StreamType.AUDIO_LIVE_STREAM) return null
        return stream.duration.takeIf { it > 0 }
    }
}
