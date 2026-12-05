package com.voidhorizon.browser.print

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.Typeface
import android.graphics.pdf.PdfDocument
import android.os.Bundle
import android.os.CancellationSignal
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.print.PageRange
import android.print.PrintAttributes
import android.print.PrintDocumentAdapter
import android.print.PrintDocumentInfo
import android.text.StaticLayout
import android.text.TextPaint
import android.util.Log
import androidx.core.graphics.withTranslation
import java.io.FileOutputStream
import java.io.OutputStream
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors
import java.util.concurrent.RejectedExecutionException

/**
 * Prints plain text through Android's print framework (printer or Save as PDF): black 11 pt
 * text on white, half-inch margins, page numbers when there is more than one page.
 *
 * Layout and PDF writing run on one worker thread, which alone calls [layOut] and [writePages];
 * results go back to the print framework on the main thread. The adapter opens no network
 * connection and keeps no file of its own: the framework hands it the destination.
 */
class TextPrintAdapter(private val text: String) : PrintDocumentAdapter() {
    private val worker: ExecutorService = Executors.newSingleThreadExecutor { task ->
        Thread(task, "vh-print").apply { isDaemon = true }
    }
    private val main = Handler(Looper.getMainLooper())

    private class Laid(
        val attributes: PrintAttributes,
        val box: SelectionPrint.PageBox,
        val layout: StaticLayout,
        val pages: List<IntRange>,
    )

    private var laid: Laid? = null

    override fun onLayout(
        oldAttributes: PrintAttributes?,
        newAttributes: PrintAttributes,
        cancellationSignal: CancellationSignal,
        callback: LayoutResultCallback,
        extras: Bundle?,
    ) {
        if (cancellationSignal.isCanceled) {
            callback.onLayoutCancelled()
            return
        }
        submit({ callback.onLayoutFailed(null) }) {
            val changed = layOut(newAttributes)
            val info = PrintDocumentInfo.Builder(FILE_NAME)
                .setContentType(PrintDocumentInfo.CONTENT_TYPE_DOCUMENT)
                .setPageCount(pageCount)
                .build()
            main.post {
                if (cancellationSignal.isCanceled) callback.onLayoutCancelled()
                else callback.onLayoutFinished(info, changed)
            }
        }
    }

    override fun onWrite(
        pages: Array<out PageRange>,
        destination: ParcelFileDescriptor,
        cancellationSignal: CancellationSignal,
        callback: WriteResultCallback,
    ) {
        submit({ callback.onWriteFailed(null) }) {
            // The framework owns and closes the descriptor; the stream is only flushed.
            val out = FileOutputStream(destination.fileDescriptor)
            val written = writePages(pages.map { it.start..it.end }, out) { cancellationSignal.isCanceled }
            if (written == null) {
                main.post { callback.onWriteCancelled() }
            } else {
                val ranges = written.map { PageRange(it.first, it.last) }.toTypedArray()
                main.post { callback.onWriteFinished(ranges) }
            }
        }
    }

    override fun onFinish() {
        try {
            worker.execute { laid = null }
        } catch (_: RejectedExecutionException) {
        }
        worker.shutdown()
    }

    /** Pages of the current layout; 0 before [layOut]. */
    internal val pageCount: Int get() = laid?.pages?.size ?: 0

    /** Lays the text out for [attributes]; true when the pages changed. Worker thread (or a test). */
    internal fun layOut(attributes: PrintAttributes): Boolean {
        val previous = laid
        if (previous != null && previous.attributes == attributes) return false
        val media = attributes.mediaSize ?: PrintAttributes.MediaSize.ISO_A4
        val margins = attributes.minMargins ?: PrintAttributes.Margins.NO_MARGINS
        val box = SelectionPrint.pageBox(
            media.widthMils, media.heightMils,
            margins.leftMils, margins.topMils, margins.rightMils, margins.bottomMils,
        )
        val paint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
            color = Color.BLACK
            textSize = TEXT_POINTS
            typeface = Typeface.DEFAULT
        }
        // The builder's default break strategy is the simple (fast) one, which suits long selections.
        val layout = StaticLayout.Builder.obtain(text, 0, text.length, paint, box.textWidth.toInt().coerceAtLeast(1))
            .setLineSpacing(0f, LINE_SPACING)
            .setIncludePad(false)
            .build()
        val pages = SelectionPrint.paginate(layout.lineCount, layout::getLineTop, layout::getLineBottom, box.textHeight)
        laid = Laid(attributes, box, layout, pages)
        return true
    }

    /**
     * Writes the [requested] pages of the current layout as one PDF to [out]. Returns the written
     * page ranges, or null when [cancelled] turned true first. Worker thread (or a test).
     */
    internal fun writePages(requested: List<IntRange>, out: OutputStream, cancelled: () -> Boolean = { false }): List<IntRange>? {
        val doc = checkNotNull(laid) { "write before layout" }
        val wanted = SelectionPrint.requested(doc.pages.size, requested)
        val pdf = PdfDocument()
        try {
            for (index in wanted) {
                if (cancelled()) return null
                val info = PdfDocument.PageInfo.Builder(doc.box.width, doc.box.height, index).create()
                val page = pdf.startPage(info)
                draw(page.canvas, doc, index)
                pdf.finishPage(page)
            }
            pdf.writeTo(out)
            out.flush()
        } finally {
            pdf.close()
        }
        return SelectionPrint.collapse(wanted)
    }

    private fun draw(canvas: Canvas, doc: Laid, index: Int) {
        val lines = doc.pages[index]
        val top = doc.layout.getLineTop(lines.first).toFloat()
        val bottom = doc.layout.getLineBottom(lines.last).toFloat()
        canvas.withTranslation(doc.box.left, doc.box.top - top) {
            // Layout.draw paints only the lines inside the clip.
            clipRect(0f, top, doc.box.textWidth, bottom)
            doc.layout.draw(this)
        }
        if (doc.pages.size > 1) {
            val paint = TextPaint(Paint.ANTI_ALIAS_FLAG).apply {
                color = Color.DKGRAY
                textSize = FOOTER_POINTS
                textAlign = Paint.Align.CENTER
            }
            val y = doc.box.bottom + (doc.box.height - doc.box.bottom) / 2f
            canvas.drawText("${index + 1} / ${doc.pages.size}", doc.box.width / 2f, y, paint)
        }
    }

    /** Runs [work] on the worker; any failure reports [failed] on the main thread. */
    private fun submit(failed: () -> Unit, work: () -> Unit) {
        val task = Runnable {
            try {
                work()
            } catch (e: Exception) {
                // Only the exception type: a message could quote selected text.
                Log.w(TAG, "print failed: ${e.javaClass.simpleName}")
                main.post(failed)
            }
        }
        try {
            worker.execute(task)
        } catch (_: RejectedExecutionException) {
            failed()
        }
    }

    private companion object {
        const val TAG = "VHPrint"
        const val FILE_NAME = "void-horizon-selection.pdf"
        const val TEXT_POINTS = 11f
        const val FOOTER_POINTS = 9f
        const val LINE_SPACING = 1.15f
    }
}
