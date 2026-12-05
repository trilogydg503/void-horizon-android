package com.voidhorizon.browser.print

import android.app.Activity
import android.print.PrintManager
import android.util.Log
import android.view.ActionMode
import android.view.MenuItem
import android.widget.Toast
import com.voidhorizon.browser.R
import java.text.NumberFormat
import org.mozilla.geckoview.BasicSelectionActionDelegate
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSession.SelectionActionDelegate

/**
 * GeckoView's own selection toolbar (Copy, Select all, Cut, Paste, other apps' text actions),
 * plus **Print** for the selected text. One per GeckoView host; [attachTo] replaces the plain
 * delegate GeckoView installs on the session it shows, [detachFrom] removes ours again so a
 * background session never keeps a reference to the activity.
 *
 * Print sends only the selection's plain text, which GeckoView already hands to this delegate,
 * to Android's print dialog. The page cannot trigger it; only a tap on the toolbar does.
 */
class PrintSelectionDelegate(activity: Activity) : BasicSelectionActionDelegate(activity) {

    fun attachTo(session: GeckoSession) {
        if (session.selectionActionDelegate !== this) session.selectionActionDelegate = this
    }

    fun detachFrom(session: GeckoSession) {
        if (session.selectionActionDelegate === this) session.selectionActionDelegate = null
    }

    /** The toolbar on screen, if any; the phone test reads its menu and taps through it. */
    internal val toolbar: ActionMode? get() = mActionMode

    override fun getAllActions(): Array<String> = SelectionPrint.withPrint(super.getAllActions())

    override fun isActionAvailable(id: String): Boolean {
        if (id != SelectionPrint.ACTION) return super.isActionAvailable(id)
        val selection = mSelection ?: return false
        return SelectionPrint.offered(
            text = selection.text,
            flags = selection.flags,
            copyAllowed = selection.isActionAvailable(SelectionActionDelegate.ACTION_COPY),
            otherAppsAllowed = areExternalActionsEnabled(),
        )
    }

    override fun prepareAction(id: String, item: MenuItem) {
        if (id == SelectionPrint.ACTION) item.setTitle(R.string.selection_print)
        else super.prepareAction(id, item)
    }

    override fun performAction(id: String, item: MenuItem): Boolean {
        if (id != SelectionPrint.ACTION) return super.performAction(id, item)
        // Checked again at the tap: the selection may have changed since the toolbar was built.
        if (!isActionAvailable(id)) return true
        val prepared = SelectionPrint.prepare(mSelection?.text) ?: return true
        // As Copy does: the toolbar goes away before the print dialog opens.
        if (mUseFloatingToolbar) clearSelection() else mActionMode?.finish()
        print(prepared)
        return true
    }

    private fun print(prepared: SelectionPrint.Prepared) {
        val activity = mActivity
        val text = if (!prepared.shortened) prepared.text else {
            val limit = NumberFormat.getIntegerInstance().format(SelectionPrint.MAX_CHARS)
            prepared.text + "\n\n" + activity.getString(R.string.print_shortened, limit)
        }
        val manager = activity.getSystemService(PrintManager::class.java)
        try {
            checkNotNull(manager).print(activity.getString(R.string.print_job_name), TextPrintAdapter(text), null)
        } catch (e: RuntimeException) {
            Log.w("VHPrint", "print dialog not started: ${e.javaClass.simpleName}")
            Toast.makeText(activity, R.string.print_unavailable, Toast.LENGTH_SHORT).show()
        }
    }
}
