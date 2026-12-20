/*
 * CPlay: restores the last played song and position when the app is reopened.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.player.recovery

import androidx.appcompat.app.AppCompatActivity
import androidx.core.content.ContextCompat
import androidx.preference.PreferenceManager
import org.schabi.newpipe.local.history.IncognitoMode
import org.schabi.newpipe.player.Player
import org.schabi.newpipe.player.PlayerIntentType
import org.schabi.newpipe.player.PlayerService
import org.schabi.newpipe.player.helper.PlayerHolder
import org.schabi.newpipe.profiles.KidsMode
import org.schabi.newpipe.profiles.ProfileManager
import org.schabi.newpipe.util.NavigationHelper

/**
 * Reopens the last song, paused where the user left it, so the mini player shows what was
 * playing before the app was closed. Uses the queue snapshot the player already persists.
 */
object CPlayResume {
    const val ENABLED_KEY = "cplay_resume_last_song"
    private var attempted = false

    @JvmStatic
    fun maybeRestore(activity: AppCompatActivity) {
        if (attempted) {
            return
        }
        attempted = true
        if (activity.isFinishing || activity.isDestroyed) {
            return
        }
        if (PlayerHolder.getInstance().player.isPresent) {
            return
        }
        if (!QueueRecovery.enabled(activity)) {
            return
        }
        if (IncognitoMode.isEnabled(activity)) {
            return
        }
        if (KidsMode.requiresParentAccess(activity)) {
            return
        }
        val prefs = PreferenceManager.getDefaultSharedPreferences(activity)
        if (!prefs.getBoolean(ENABLED_KEY, true)) {
            return
        }
        val owner = ProfileManager.getActiveProfileId(activity)
        QueueRecovery.load(activity.applicationContext, owner) { snapshots ->
            if (snapshots.isEmpty() || activity.isFinishing || activity.isDestroyed) {
                return@load
            }
            QueueRecovery.restore(activity.applicationContext, owner, snapshots[0]) { queue ->
                if (queue == null || activity.isFinishing || activity.isDestroyed) {
                    return@restore
                }
                try {
                    val intent = NavigationHelper.getPlayerIntent(
                        activity,
                        PlayerService::class.java,
                        queue,
                        PlayerIntentType.AllOthers
                    )
                        .putExtra(Player.PLAY_WHEN_READY, false)
                        .putExtra(QueueRecovery.RESTORE_EXTRA, true)
                    ContextCompat.startForegroundService(activity, intent)
                } catch (ignored: RuntimeException) {
                    // Resuming must never break the launch.
                }
            }
        }
    }
}
