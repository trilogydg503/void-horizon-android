package com.voidhorizon.browser.ui

import android.text.format.DateFormat
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.DatePicker
import androidx.compose.material3.DatePickerDialog
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SelectableDates
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimePicker
import androidx.compose.material3.TimePickerDefaults
import androidx.compose.material3.rememberDatePickerState
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.DialogProperties
import androidx.core.graphics.toColorInt
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.prompts.PagePrompts
import com.voidhorizon.browser.prompts.PagePrompts.Request
import com.voidhorizon.browser.prompts.PromptValues
import java.time.LocalDate
import java.time.LocalTime

/**
 * Trusted dialogs for page prompts (BUG-078). Shown only for the selected tab; a background
 * tab's prompt waits. Page text is plain, bounded text under a site line the app writes itself.
 * Back answers the safe way (OK for alerts, Cancel/Stay otherwise). Nothing here pauses media.
 */
@Composable
fun PagePromptDialog(tab: BrowserTab) {
    val prompts = tab.prompts
    when (val request = prompts.request ?: return) {
        is Request.Alert -> MessageDialog(request.site, request.message, request.offerBlock, cancel = null,
            onOk = { prompts.acknowledge(it) }, onDismiss = { prompts.acknowledge(false) })
        is Request.Confirm -> MessageDialog(request.site, request.message, request.offerBlock, cancel = "Cancel",
            onOk = { prompts.confirm(true, it) }, onCancel = { prompts.confirm(false, it) },
            onDismiss = { prompts.confirm(false) })
        is Request.Text -> TextDialog(request, prompts)
        is Request.Choice -> ChoiceDialog(request, prompts)
        is Request.DateTime -> DateTimeDialog(request, prompts)
        is Request.Color -> ColorDialog(request, prompts)
        is Request.Files -> FilesDialog(request, prompts)
        is Request.BeforeUnload -> AlertDialog(
            onDismissRequest = { prompts.leavePage(false) },
            title = { Text("Leave this page?") },
            text = { Column { SiteLine(request.site); Text("Changes you made may not be saved.") } },
            confirmButton = { TextButton(onClick = { prompts.leavePage(true) }, modifier = Modifier.testTag("prompt_leave")) { Text("Leave") } },
            dismissButton = { TextButton(onClick = { prompts.leavePage(false) }, modifier = Modifier.testTag("prompt_stay")) { Text("Stay") } },
        )
        is Request.Repost -> AlertDialog(
            onDismissRequest = { prompts.resend(false) },
            title = { Text("Send the form again?") },
            text = { Column { SiteLine(request.site); Text("Reloading sends the information you submitted again. That can repeat a purchase, payment or post.") } },
            confirmButton = { TextButton(onClick = { prompts.resend(true) }, modifier = Modifier.testTag("prompt_resend")) { Text("Send again") } },
            dismissButton = { TextButton(onClick = { prompts.resend(false) }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
        )
        is Request.Share -> ShareSheet(request, prompts)
        is Request.Auth -> AuthDialog(request, prompts)
    }
}

@Composable
private fun SiteLine(site: String?) {
    Text(
        "From ${site ?: "this page"}",
        style = MaterialTheme.typography.labelLarge,
        color = MaterialTheme.colorScheme.primary,
        modifier = Modifier.padding(bottom = 8.dp).testTag("prompt_site"),
    )
}

@Composable
private fun PageText(text: String) {
    Box(Modifier.heightIn(max = 280.dp).verticalScroll(rememberScrollState())) {
        Text(text, modifier = Modifier.testTag("prompt_message"))
    }
}

@Composable
private fun BlockMore(offer: Boolean, checked: Boolean, onChange: (Boolean) -> Unit) {
    if (!offer) return
    Row(
        Modifier.fillMaxWidth().padding(top = 8.dp).clickable(role = Role.Checkbox) { onChange(!checked) }.testTag("prompt_block"),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Checkbox(checked = checked, onCheckedChange = null)
        Text("Don't allow more dialogs from this page", modifier = Modifier.padding(start = 8.dp))
    }
}

@Composable
private fun MessageDialog(
    site: String?,
    message: String,
    offerBlock: Boolean,
    cancel: String?,
    onOk: (Boolean) -> Unit,
    onCancel: (Boolean) -> Unit = {},
    onDismiss: () -> Unit,
) {
    var block by remember(message) { mutableStateOf(false) }
    AlertDialog(
        onDismissRequest = onDismiss,
        properties = DialogProperties(dismissOnClickOutside = false),
        title = { Text("Message from the page") },
        text = { Column { SiteLine(site); PageText(message); BlockMore(offerBlock, block) { block = it } } },
        confirmButton = { TextButton(onClick = { onOk(block) }, modifier = Modifier.testTag("prompt_ok")) { Text("OK") } },
        dismissButton = cancel?.let { label ->
            { TextButton(onClick = { onCancel(block) }, modifier = Modifier.testTag("prompt_cancel")) { Text(label) } }
        },
    )
}

@Composable
private fun TextDialog(request: Request.Text, prompts: PagePrompts) {
    var value by remember(request) { mutableStateOf(request.default) }
    var block by remember(request) { mutableStateOf(false) }
    AlertDialog(
        onDismissRequest = { prompts.submitText(null) },
        properties = DialogProperties(dismissOnClickOutside = false),
        title = { Text("Message from the page") },
        text = {
            Column {
                SiteLine(request.site)
                PageText(request.message)
                OutlinedTextField(
                    value = value,
                    onValueChange = { value = it.take(PromptValues.MAX_ANSWER) },
                    modifier = Modifier.fillMaxWidth().padding(top = 8.dp).testTag("prompt_text"),
                    singleLine = true,
                )
                BlockMore(request.offerBlock, block) { block = it }
            }
        },
        confirmButton = { TextButton(onClick = { prompts.submitText(value, block) }, modifier = Modifier.testTag("prompt_ok")) { Text("OK") } },
        dismissButton = { TextButton(onClick = { prompts.submitText(null, block) }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
    )
}

@Composable
private fun ChoiceDialog(request: Request.Choice, prompts: PagePrompts) {
    val picked = remember(request) { mutableStateListOf<String>().apply { addAll(request.items.filter { it.selected && !it.group }.map { it.id }) } }
    AlertDialog(
        onDismissRequest = { prompts.dismiss() },
        title = { Text(if (request.multiple) "Choose options" else "Choose an option") },
        text = {
            Column {
                SiteLine(request.site)
                LazyColumn(Modifier.heightIn(max = 420.dp).testTag("prompt_choices")) {
                    items(request.items) { item ->
                        when {
                            item.separator -> HorizontalDivider(Modifier.padding(vertical = 4.dp))
                            item.group -> Text(
                                item.label,
                                style = MaterialTheme.typography.labelLarge,
                                modifier = Modifier.padding(start = (item.depth * 16).dp, top = 8.dp, bottom = 4.dp),
                            )
                            else -> {
                                val on = item.id in picked
                                Row(
                                    Modifier.fillMaxWidth()
                                        .clickable(enabled = item.enabled, role = if (request.multiple) Role.Checkbox else Role.RadioButton) {
                                            if (request.multiple) { if (on) picked.remove(item.id) else picked.add(item.id) }
                                            else prompts.choose(listOf(item.id))
                                        }
                                        .padding(start = (item.depth * 16).dp, top = 4.dp, bottom = 4.dp)
                                        .testTag("prompt_choice"),
                                    verticalAlignment = Alignment.CenterVertically,
                                ) {
                                    if (request.multiple) Checkbox(checked = on, onCheckedChange = null, enabled = item.enabled)
                                    else RadioButton(selected = item.selected, onClick = null, enabled = item.enabled)
                                    Text(
                                        item.label.ifEmpty { " " },
                                        modifier = Modifier.padding(start = 8.dp),
                                        color = if (item.enabled) Color.Unspecified else MaterialTheme.colorScheme.onSurface.copy(alpha = 0.38f),
                                    )
                                }
                            }
                        }
                    }
                }
            }
        },
        confirmButton = {
            if (request.multiple) TextButton(onClick = { prompts.choose(picked.toList()) }, modifier = Modifier.testTag("prompt_ok")) { Text("OK") }
        },
        dismissButton = { TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
    )
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun DateTimeDialog(request: Request.DateTime, prompts: PagePrompts) {
    val kind = request.kind
    val min = remember(request) { PromptValues.parseDate(kind, request.min) }
    val max = remember(request) { PromptValues.lastDay(kind, request.max) }
    var date by remember(request) {
        mutableStateOf(PromptValues.parseDate(kind, request.initial) ?: LocalDate.now().coerceIn(min, max))
    }
    // datetime-local picks the date first, then the time.
    var choosingTime by remember(request) { mutableStateOf(!PromptValues.hasDate(kind)) }
    val clear: @Composable () -> Unit = {
        Row {
            TextButton(onClick = { prompts.pickValue("") }, modifier = Modifier.testTag("prompt_clear")) { Text("Clear") }
            TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") }
        }
    }
    if (!choosingTime) {
        val state = rememberDatePickerState(
            initialSelectedDateMillis = PromptValues.utcMillis(date),
            selectableDates = object : SelectableDates {
                override fun isSelectableDate(utcTimeMillis: Long): Boolean {
                    val d = PromptValues.dateOfUtcMillis(utcTimeMillis)
                    return (min == null || !d.isBefore(min)) && (max == null || !d.isAfter(max))
                }
            },
        )
        DatePickerDialog(
            onDismissRequest = { prompts.dismiss() },
            confirmButton = {
                TextButton(onClick = {
                    val picked = state.selectedDateMillis?.let(PromptValues::dateOfUtcMillis) ?: return@TextButton
                    if (PromptValues.hasTime(kind)) { date = picked; choosingTime = true }
                    else PromptValues.format(kind, picked, null)?.let(prompts::pickValue)
                }, modifier = Modifier.testTag("prompt_ok")) { Text(if (PromptValues.hasTime(kind)) "Next" else "OK") }
            },
            dismissButton = clear,
        ) {
            // BUG-124: a sideways window is too short for a whole month; the buttons stay in place.
            Column(Modifier.testTag("prompt_date").verticalScroll(rememberScrollState())) {
                Box(Modifier.padding(start = 24.dp, top = 16.dp)) { SiteLine(request.site) }
                DatePicker(state = state)
            }
        }
    } else {
        val context = LocalContext.current
        val initial = PromptValues.parseTime(kind, request.initial) ?: LocalTime.of(12, 0)
        val state = rememberTimePickerState(initial.hour, initial.minute, DateFormat.is24HourFormat(context))
        AlertDialog(
            onDismissRequest = { prompts.dismiss() },
            title = { Text("Choose a time") },
            text = {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    SiteLine(request.site)
                    // The dark theme defines no container roles; keep the picker on the VOID accents in both themes.
                    val accents = MaterialTheme.colorScheme
                    TimePicker(state = state, modifier = Modifier.testTag("prompt_time"), colors = TimePickerDefaults.colors(
                        selectorColor = accents.primary,
                        clockDialSelectedContentColor = accents.onPrimary,
                        timeSelectorSelectedContainerColor = accents.primary.copy(alpha = 0.22f),
                        timeSelectorSelectedContentColor = accents.primary,
                        periodSelectorSelectedContainerColor = accents.secondary.copy(alpha = 0.22f),
                        periodSelectorSelectedContentColor = accents.secondary,
                        periodSelectorBorderColor = MaterialTheme.colorScheme.outline,
                    ))
                }
            },
            confirmButton = {
                TextButton(onClick = {
                    PromptValues.format(kind, date, LocalTime.of(state.hour, state.minute))?.let(prompts::pickValue)
                }, modifier = Modifier.testTag("prompt_ok")) { Text("OK") }
            },
            dismissButton = clear,
        )
    }
}

private fun LocalDate.coerceIn(min: LocalDate?, max: LocalDate?): LocalDate = when {
    min != null && isBefore(min) -> min
    max != null && isAfter(max) -> max
    else -> this
}

private val PALETTE = listOf(
    "#000000", "#5f6b73", "#c3ccd2", "#ffffff", "#0ff09e", "#00c2d1", "#1e88e5", "#3949ab",
    "#8e24aa", "#d81b60", "#e53935", "#f4511e", "#fb8c00", "#fdd835", "#7cb342", "#00897b",
)

@Composable
private fun ColorDialog(request: Request.Color, prompts: PagePrompts) {
    var hex by remember(request) { mutableStateOf(request.initial) }
    val valid = PromptValues.color(hex)
    val swatches = remember(request) { (request.predefined + PALETTE).distinct().take(32) }
    AlertDialog(
        onDismissRequest = { prompts.dismiss() },
        title = { Text("Choose a colour") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                SiteLine(request.site)
                swatches.chunked(8).forEach { row ->
                    Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                        row.forEach { c ->
                            Box(
                                Modifier.size(28.dp)
                                    .background(parse(c), RoundedCornerShape(4.dp))
                                    .border(if (c == valid) 3.dp else 1.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(4.dp))
                                    .clickable { hex = c }
                                    .semantics { contentDescription = "Colour $c" },
                            )
                        }
                    }
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(36.dp).background(valid?.let(::parse) ?: Color.Transparent, RoundedCornerShape(4.dp))
                        .border(1.dp, MaterialTheme.colorScheme.outline, RoundedCornerShape(4.dp)))
                    OutlinedTextField(
                        value = hex,
                        onValueChange = { hex = it.take(7) },
                        label = { Text("Hex #rrggbb") },
                        isError = valid == null,
                        singleLine = true,
                        modifier = Modifier.padding(start = 12.dp).testTag("prompt_color_hex"),
                    )
                }
            }
        },
        confirmButton = { TextButton(onClick = { valid?.let(prompts::pickValue) }, enabled = valid != null, modifier = Modifier.testTag("prompt_ok")) { Text("OK") } },
        dismissButton = { TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
    )
}

private fun parse(hex: String): Color = Color(hex.toColorInt())

@Composable
private fun FilesDialog(request: Request.Files, prompts: PagePrompts) {
    val single = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri -> prompts.filesPicked(listOfNotNull(uri)) }
    val multiple = rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris -> prompts.filesPicked(uris) }
    LaunchedEffect(request.stage) {
        // Opens the system picker once per prompt (startPicking refuses repeats after rotation).
        if (request.stage == PagePrompts.FileStage.PICK && prompts.startPicking()) {
            runCatching { if (request.multiple) multiple.launch(request.mimeTypes) else single.launch(request.mimeTypes) }
                .onFailure { prompts.filesPicked(null) }
        }
    }
    when (request.stage) {
        PagePrompts.FileStage.COPYING -> AlertDialog(
            onDismissRequest = { prompts.dismiss() },
            title = { Text("Preparing file") },
            text = { Column { SiteLine(request.site); Text("Copying your choice so the page can read it. Only the files you chose are shared.") } },
            confirmButton = {},
            dismissButton = { TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
        )
        PagePrompts.FileStage.FAILED -> AlertDialog(
            onDismissRequest = { prompts.dismiss() },
            title = { Text("Couldn't read that file") },
            text = { Column { SiteLine(request.site); Text("Nothing was given to the page. The file may be unavailable, or the phone is low on storage.") } },
            confirmButton = { TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_ok")) { Text("Close") } },
        )
        else -> Unit
    }
}

/** BUG-123: no dialog of our own; you tapped Share on the page, and Android's sheet lets you pick or cancel. */
@Composable
private fun ShareSheet(request: Request.Share, prompts: PagePrompts) {
    val context = LocalContext.current
    LaunchedEffect(request) {
        if (request.stale()) {
            prompts.dismiss()
            return@LaunchedEffect
        }
        val opened = request.text != null &&
            runCatching { context.startActivity(pageShareIntent(request.text, request.title)) }.isSuccess
        prompts.shared(opened)
        if (!opened) Toast.makeText(context, "This page's link can't be shared", Toast.LENGTH_SHORT).show()
    }
}

@Composable
private fun AuthDialog(request: Request.Auth, prompts: PagePrompts) {
    var user by remember(request) { mutableStateOf(request.username) }
    var password by remember(request) { mutableStateOf("") }
    AlertDialog(
        onDismissRequest = { prompts.dismiss() },
        properties = DialogProperties(dismissOnClickOutside = false),
        title = { Text("Sign in to ${request.target ?: request.site ?: "this site"}") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (request.target != null && request.site != null && request.target != request.site)
                    Text("Requested while showing ${request.site}", modifier = Modifier.testTag("prompt_site"))
                if (request.previousFailed) Text("Sign-in failed. Check the username and password.", color = MaterialTheme.colorScheme.error, modifier = Modifier.testTag("prompt_auth_failed"))
                if (request.insecure) Text("Not secure: this connection is not encrypted, so the password can be read on the network.", color = MaterialTheme.colorScheme.error)
                if (!request.onlyPassword) OutlinedTextField(
                    value = user, onValueChange = { user = it.take(512) }, label = { Text("Username") }, singleLine = true,
                    keyboardOptions = KeyboardOptions(autoCorrectEnabled = false),
                    modifier = Modifier.fillMaxWidth().testTag("prompt_username"),
                )
                OutlinedTextField(
                    value = password, onValueChange = { password = it.take(512) }, label = { Text("Password") }, singleLine = true,
                    visualTransformation = PasswordVisualTransformation(),
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, autoCorrectEnabled = false),
                    modifier = Modifier.fillMaxWidth().testTag("prompt_password"),
                )
                Text("VOID HORIZON does not save these details.", style = MaterialTheme.typography.bodySmall)
            }
        },
        confirmButton = { TextButton(onClick = { prompts.signIn(user, password) }, modifier = Modifier.testTag("prompt_signin")) { Text("Sign in") } },
        dismissButton = { TextButton(onClick = { prompts.dismiss() }, modifier = Modifier.testTag("prompt_cancel")) { Text("Cancel") } },
    )
}
