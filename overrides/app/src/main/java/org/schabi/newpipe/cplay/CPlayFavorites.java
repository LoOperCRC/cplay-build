/*
 * CPlay: favoritos con corazon rojo.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.cplay;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.PorterDuff;
import android.view.View;
import android.widget.ImageButton;

import org.schabi.newpipe.R;

import java.util.HashSet;
import java.util.Set;

/** Guarda los favoritos en el dispositivo y pinta el corazon de cada fila. */
public final class CPlayFavorites {
    private static final String PREFS = "cplay_favorites";
    private static final String KEY = "urls";
    private static final int RED = 0xFFE53935;
    private static final int GREY = 0xFF9E9E9E;

    private CPlayFavorites() {
    }

    private static SharedPreferences prefs(final Context context) {
        return context.getApplicationContext()
                .getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    public static boolean isFavorite(final Context context, final String url) {
        if (url == null) {
            return false;
        }
        return prefs(context).getStringSet(KEY, new HashSet<>()).contains(url);
    }

    public static boolean toggle(final Context context, final String url) {
        if (url == null) {
            return false;
        }
        final SharedPreferences preferences = prefs(context);
        final Set<String> current = new HashSet<>(
                preferences.getStringSet(KEY, new HashSet<>()));
        final boolean nowFavorite;
        if (current.contains(url)) {
            current.remove(url);
            nowFavorite = false;
        } else {
            current.add(url);
            nowFavorite = true;
        }
        preferences.edit().putStringSet(KEY, current).apply();
        return nowFavorite;
    }

    /** Enlaza el corazon de una fila con su estado guardado. */
    public static void bind(final View row, final String url) {
        if (row == null) {
            return;
        }
        final View found = row.findViewById(R.id.cplay_favorite);
        if (!(found instanceof ImageButton)) {
            return;
        }
        final ImageButton heart = (ImageButton) found;
        apply(heart, isFavorite(heart.getContext(), url));
        heart.setOnClickListener(view -> apply(heart,
                toggle(heart.getContext(), url)));
    }

    private static void apply(final ImageButton heart, final boolean favorite) {
        heart.setImageResource(favorite ? R.drawable.ic_favorite : R.drawable.ic_favorite_outline);
        heart.setColorFilter(favorite ? RED : GREY, PorterDuff.Mode.SRC_IN);
        heart.setContentDescription(favorite ? "Quitar de favoritos" : "Agregar a favoritos");
    }
}
