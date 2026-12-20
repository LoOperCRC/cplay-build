/*
 * CPlay: chip "Todas las versiones" en los resultados de busqueda.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.fragments.list.search;

import android.view.LayoutInflater;
import android.view.ViewGroup;

import com.google.android.material.chip.Chip;

import org.schabi.newpipe.R;

/**
 * Muestra un chip visible que alterna entre una fila por cancion (version principal) y todas
 * las versiones encontradas.
 */
public final class CPlayVersionsChip {
    private CPlayVersionsChip() {
    }

    public static void install(final Chip anchor, final Runnable onToggle) {
        try {
            if (anchor == null || !(anchor.getParent() instanceof ViewGroup)) {
                return;
            }
            final ViewGroup parent = (ViewGroup) anchor.getParent();
            for (int i = 0; i < parent.getChildCount(); i++) {
                if ("cplay_versions".equals(parent.getChildAt(i).getTag())) {
                    return;
                }
            }
            final Chip chip = (Chip) LayoutInflater.from(anchor.getContext())
                    .inflate(R.layout.item_search_music_filter_chip, parent, false);
            chip.setId(android.view.View.generateViewId());
            chip.setText("Todas las versiones");
            chip.setCheckable(true);
            chip.setChecked(SearchResultOrdering.isShowAllVersions());
            chip.setTag("cplay_versions");
            chip.setOnCheckedChangeListener((view, checked) -> {
                SearchResultOrdering.setShowAllVersions(checked);
                if (onToggle != null) {
                    onToggle.run();
                }
            });
            parent.addView(chip, Math.min(parent.indexOfChild(anchor) + 1, parent.getChildCount()));
        } catch (final RuntimeException ignored) {
            // El chip nunca debe romper la busqueda.
        }
    }
}
