/*
 * CPlay: destination "Buscar".
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.settings.tabs;

import android.content.Context;

import androidx.annotation.DrawableRes;
import androidx.fragment.app.Fragment;

import org.schabi.newpipe.R;
import org.schabi.newpipe.fragments.list.search.SearchFragment;
import org.schabi.newpipe.util.ServiceHelper;

public class SearchTab extends Tab {
    public static final int ID = 21;

    @Override
    public int getTabId() {
        return ID;
    }

    @Override
    public String getTabName(final Context context) {
        return "Buscar";
    }

    @DrawableRes
    @Override
    protected int getDefaultTabIconRes(final Context context) {
        return R.drawable.ic_search;
    }

    @Override
    public Fragment getFragment(final Context context) {
        return SearchFragment.getInstance(ServiceHelper.getSelectedServiceId(context), "");
    }
}
