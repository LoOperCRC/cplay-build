/*
 * CPlay: search screen of the "Buscar" destination.
 * SPDX-License-Identifier: GPL-3.0-or-later
 */
package org.schabi.newpipe.cplay;

import android.os.Bundle;
import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.view.inputmethod.EditorInfo;
import android.widget.Toast;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.fragment.app.Fragment;

import com.google.android.material.textfield.TextInputEditText;

import org.schabi.newpipe.R;
import org.schabi.newpipe.util.KeyboardUtil;
import org.schabi.newpipe.util.NavigationHelper;
import org.schabi.newpipe.util.ServiceHelper;

public class SearchHomeFragment extends Fragment {

    @Nullable
    @Override
    public View onCreateView(@NonNull final LayoutInflater inflater,
                             @Nullable final ViewGroup container,
                             @Nullable final Bundle savedInstanceState) {
        final View root = inflater.inflate(R.layout.cplay_search_home, container, false);
        final TextInputEditText input = root.findViewById(R.id.cplay_search_input);
        input.setOnEditorActionListener((view, actionId, event) -> {
            if (actionId == EditorInfo.IME_ACTION_SEARCH) {
                submit(input);
                return true;
            }
            return false;
        });
        return root;
    }

    private void submit(final TextInputEditText input) {
        final CharSequence text = input.getText();
        final String query = text == null ? "" : text.toString().trim();
        if (query.isEmpty()) {
            return;
        }
        if (getActivity() != null) {
            KeyboardUtil.hideKeyboard(getActivity(), input);
        }
        try {
            NavigationHelper.openSearchFragment(getParentFragmentManager(),
                    ServiceHelper.getSelectedServiceId(requireContext()), query);
        } catch (final Exception e) {
            Toast.makeText(requireContext(), "No se pudo abrir la búsqueda", Toast.LENGTH_SHORT).show();
        }
    }
}
