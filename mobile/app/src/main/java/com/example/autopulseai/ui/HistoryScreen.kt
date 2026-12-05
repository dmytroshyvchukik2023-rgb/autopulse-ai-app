package com.example.autopulseai.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.example.autopulseai.data.HistoryEntry

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HistoryScreen(
    viewModel: DiagnoseViewModel,
    onBack: () -> Unit,
    modifier: Modifier = Modifier
) {
    val history by viewModel.history.collectAsState()
    val loading by viewModel.historyLoading.collectAsState()
    val selected by viewModel.selectedEntry.collectAsState()

    var showClearConfirm by remember { mutableStateOf(false) }
    var pendingDeleteId by remember { mutableStateOf<Long?>(null) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Історія діагностик") },
                navigationIcon = {
                    TextButton(onClick = onBack) { Text("Назад") }
                },
                actions = {
                    if (history.isNotEmpty()) {
                        TextButton(onClick = { showClearConfirm = true }) {
                            Text("Очистити все")
                        }
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    titleContentColor = MaterialTheme.colorScheme.onPrimaryContainer
                )
            )
        },
        modifier = modifier
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            when {
                loading -> {
                    CircularProgressIndicator(modifier = Modifier.align(Alignment.Center))
                }
                history.isEmpty() -> {
                    Column(
                        modifier = Modifier
                            .align(Alignment.Center)
                            .padding(32.dp),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        Text(
                            text = "Історія порожня",
                            style = MaterialTheme.typography.titleMedium,
                            fontWeight = FontWeight.Bold
                        )
                        Spacer(modifier = Modifier.height(8.dp))
                        Text(
                            text = "Виконайте діагностику — успішні результати будуть збережені тут і залишаться після перезапуску застосунку.",
                            style = MaterialTheme.typography.bodyMedium,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }
                else -> {
                    LazyColumn(
                        modifier = Modifier.fillMaxSize(),
                        contentPadding = PaddingValues(16.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        items(history, key = { it.id }) { entry ->
                            HistoryCard(
                                entry = entry,
                                onClick = { viewModel.selectEntry(entry) },
                                onDelete = { pendingDeleteId = entry.id }
                            )
                        }
                    }
                }
            }
        }
    }

    selected?.let { entry ->
        DetailsDialog(
            entry = entry,
            onDismiss = { viewModel.selectEntry(null) },
            onDelete = { pendingDeleteId = entry.id }
        )
    }

    if (showClearConfirm) {
        AlertDialog(
            onDismissRequest = { showClearConfirm = false },
            title = { Text("Очистити історію?") },
            text = { Text("Усі ${history.size} записів буде видалено з пам'яті пристрою. Дію не можна скасувати.") },
            confirmButton = {
                TextButton(onClick = {
                    viewModel.clearHistory()
                    showClearConfirm = false
                }) { Text("Очистити") }
            },
            dismissButton = {
                TextButton(onClick = { showClearConfirm = false }) { Text("Скасувати") }
            }
        )
    }

    pendingDeleteId?.let { id ->
        AlertDialog(
            onDismissRequest = { pendingDeleteId = null },
            title = { Text("Видалити запис?") },
            text = { Text("Запис буде видалено назавжди.") },
            confirmButton = {
                TextButton(onClick = {
                    viewModel.deleteEntry(id)
                    pendingDeleteId = null
                }) { Text("Видалити") }
            },
            dismissButton = {
                TextButton(onClick = { pendingDeleteId = null }) { Text("Скасувати") }
            }
        )
    }
}

@Composable
private fun HistoryCard(
    entry: HistoryEntry,
    onClick: () -> Unit,
    onDelete: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .clickable { onClick() },
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Box(
                modifier = Modifier
                    .size(12.dp)
                    .background(urgencyColor(entry.urgency), CircleShape)
            )
            Spacer(modifier = Modifier.width(12.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = entry.resultSummary,
                    fontWeight = FontWeight.SemiBold,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Text(
                    text = entry.inputSummary,
                    style = MaterialTheme.typography.bodySmall,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis
                )
                Text(
                    text = entry.diagnosedAt.ifEmpty { "—" } + " · " + entry.status,
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
            TextButton(onClick = onDelete) { Text("Видалити") }
        }
    }
}

@Composable
private fun DetailsDialog(
    entry: HistoryEntry,
    onDismiss: () -> Unit,
    onDelete: () -> Unit
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Деталі запису") },
        text = {
            Column {
                DetailRow("Дата", entry.diagnosedAt.ifEmpty { "—" })
                DetailRow("Запит", entry.requestId ?: "—")
                Spacer(modifier = Modifier.height(8.dp))
                Text("Вхідні дані", fontWeight = FontWeight.Bold)
                DetailRow("Авто", entry.make + ", " + entry.year)
                DetailRow("Пробіг", entry.mileageKm.toString() + " км")
                DetailRow("Симптом", entry.description)
                Spacer(modifier = Modifier.height(8.dp))
                Text("Результат", fontWeight = FontWeight.Bold)
                DetailRow("Система", entry.systemUa + " (" + entry.system + ")")
                DetailRow("Терміновість", entry.urgency.uppercase())
                DetailRow("Впевненість", (entry.confidence * 100).toInt().toString() + "%")
                DetailRow("Вартість", entry.costMin.toInt().toString() + " – " + entry.costMax.toInt() + " грн")
                DetailRow("Час ремонту", entry.durationMin.toString() + " – " + entry.durationMax + " год")
                DetailRow("Рекомендація", entry.advice)
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "Оцінка орієнтовна й не замінює діагностику на СТО.",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant
                )
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) { Text("Закрити") }
        },
        dismissButton = {
            TextButton(onClick = onDelete) { Text("Видалити") }
        }
    )
}

@Composable
private fun DetailRow(label: String, value: String) {
    Row(modifier = Modifier.padding(vertical = 2.dp)) {
        Text(
            text = "$label: ",
            style = MaterialTheme.typography.bodySmall,
            fontWeight = FontWeight.SemiBold
        )
        Text(text = value, style = MaterialTheme.typography.bodySmall)
    }
}

internal fun urgencyColor(urgency: String): Color = when (urgency.lowercase()) {
    "red" -> Color(0xFFD32F2F)
    "yellow" -> Color(0xFFED6C02)
    else -> Color(0xFF2E7D32)
}
