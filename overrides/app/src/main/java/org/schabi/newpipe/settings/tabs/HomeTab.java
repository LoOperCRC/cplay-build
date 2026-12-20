/*
 * CPlay: destination "Inicio".
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.settings.tabs;

import android.content.Context;

import androidx.annotation.DrawableRes;
import androidx.fragment.app.Fragment;

import org.schabi.newpipe.R;
import org.schabi.newpipe.recommendations.RecommendationsFragment;

public class HomeTab extends Tab {
    public static final int ID = 20;

    @Override
    public int getTabId() {
        return ID;
    }

    @Override
    public String getTabName(final Context context) {
        return "Inicio";
    }

    @DrawableRes
    @Override
    protected int getDefaultTabIconRes(final Context context) {
        return R.drawable.ic_home;
    }

    @Override
    public Fragment getFragment(final Context context) {
        return new RecommendationsFragment();
    }
}
