/*
 * CPlay: destination "Biblioteca".
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.settings.tabs;

import android.content.Context;

import androidx.annotation.DrawableRes;
import androidx.fragment.app.Fragment;

import org.schabi.newpipe.R;
import org.schabi.newpipe.local.bookmark.BookmarkFragment;

public class LibraryTab extends Tab {
    public static final int ID = 22;

    @Override
    public int getTabId() {
        return ID;
    }

    @Override
    public String getTabName(final Context context) {
        return "Biblioteca";
    }

    @DrawableRes
    @Override
    protected int getDefaultTabIconRes(final Context context) {
        return R.drawable.ic_bookmark;
    }

    @Override
    public Fragment getFragment(final Context context) {
        return new BookmarkFragment();
    }
}
