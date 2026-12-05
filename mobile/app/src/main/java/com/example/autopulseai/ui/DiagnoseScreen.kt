package com.example.autopulseai.ui

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import com.example.autopulseai.network.DiagnoseResponse
import com.example.autopulseai.data.HistoryEntry

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DiagnoseScreen(
    viewModel: DiagnoseViewModel,
    onOpenHistory: () -> Unit,
    modifier: Modifier = Modifier
) {
    val uiState by viewModel.uiState.collectAsState()
    val validationError by viewModel.validationError.collectAsState()
    val history by viewModel.history.collectAsState()

    var makeText by remember { mutableStateOf(viewModel.make) }
    var yearText by remember { mutableStateOf(viewModel.year) }
    var mileageText by remember { mutableStateOf(viewModel.mileage) }
    var descText by remember { mutableStateOf(viewModel.description) }
    var warningChecked by remember { mutableStateOf(viewModel.warningLight) }

    val scrollState = rememberScrollState()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("AutoPulse AI - Автодіагностика") },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = MaterialTheme.colorScheme.primaryContainer,
                    titleContentColor = MaterialTheme.colorScheme.onPrimaryContainer
                )
            )
        },
        modifier = modifier
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(16.dp)
                .verticalScroll(scrollState),
            verticalArrangement = Arrangement.spacedBy(16.dp)
        ) {
            // Input Form Card
            Card(
                modifier = Modifier.fillMaxWidth(),
                elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    Text(
                        text = "Параметри автомобіля",
                        style = MaterialTheme.typography.titleMedium,
                        fontWeight = FontWeight.Bold
                    )

                    OutlinedTextField(
                        value = makeText,
                        onValueChange = {
                            makeText = it
                            viewModel.make = it
                        },
                        label = { Text("Марка та модель (напр. Toyota Camry)") },
                        modifier = Modifier.fillMaxWidth(),
                        singleLine = true
                    )

                    OutlinedTextField(
                        value = yearText,
                        onValueChange = {
                            yearText = it
                            viewModel.year = it
                        },
                        label = { Text("Рік випуску (1980 - 2026)") },
                        modifier = Modifier.fillMaxWidth(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )

                    OutlinedTextField(
                        value = mileageText,
                        onValueChange = {
                            mileageText = it
                            viewModel.mileage = it
                        },
                        label = { Text("Пробіг (км)") },
                        modifier = Modifier.fillMaxWidth(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                        singleLine = true
                    )

                    OutlinedTextField(
                        value = descText,
                        onValueChange = {
                            descText = it
                            viewModel.description = it
                        },
                        label = { Text("Опис симптому або звуку") },
                        modifier = Modifier.fillMaxWidth(),
                        minLines = 3
                    )

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Checkbox(
                            checked = warningChecked,
                            onCheckedChange = {
                                warningChecked = it
                                viewModel.warningLight = it
                            }
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(text = "Горить індикатор Check Engine / Попередження")
                    }

                    // Validation Error Banner
                    validationError?.let { err ->
                        Text(
                            text = err,
                            color = MaterialTheme.colorScheme.error,
                            style = MaterialTheme.typography.bodyMedium,
                            fontWeight = FontWeight.Medium
                        )
                    }

                    Button(
                        onClick = { viewModel.diagnose() },
                        modifier = Modifier.fillMaxWidth(),
                        enabled = uiState !is DiagnoseUiState.Loading
                    ) {
                        if (uiState is DiagnoseUiState.Loading) {
                            CircularProgressIndicator(
                                modifier = Modifier.size(24.dp),
                                color = MaterialTheme.colorScheme.onPrimary,
                                strokeWidth = 2.dp
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text("Діагностика...")
                        } else {
                            Text("Діагностувати")
                        }
                    }
                }
            }

            // Results / Loading / Error states
            when (val state = uiState) {
                is DiagnoseUiState.Loading -> {
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(32.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        CircularProgressIndicator()
                    }
                }
                is DiagnoseUiState.Success -> {
                    ResultCard(result = state.result)
                    UncertaintyCard(result = state.result)
                }
                is DiagnoseUiState.Error -> {
                    ErrorCard(
                        message = state.message,
                        onRetry = { viewModel.diagnose() }
                    )
                }
                is DiagnoseUiState.Idle -> {
                    // Initial empty state
                }
            }

            HistorySection(history = history, onOpen = onOpenHistory)
        }
    }
}

@Composable
fun ResultCard(result: DiagnoseResponse) {
    val urgencyKey = result.urgency.lowercase()
    // Ненадійний результат не може давати впевнене «можна їхати».
    // Червоний рівень залишається червоним завжди — він рахується правилами.
    val uncertain = !result.confident && urgencyKey != "red"

    val urgencyColor = when {
        urgencyKey == "red" -> Color(0xFFD32F2F)
        urgencyKey == "yellow" -> Color(0xFFED6C02)
        uncertain -> Color(0xFF6E6E78)
        else -> Color(0xFF2E7D32)
    }
    val urgencyLabel = when {
        urgencyKey == "red" -> "НЕГАЙНО"
        urgencyKey == "yellow" -> "ОБЕРЕЖНО"
        uncertain -> "НЕВИЗНАЧЕНО"
        else -> "МОЖНА ЇХАТИ"
    }
    val urgencyText = when {
        urgencyKey == "red" -> "Червоний — не рухатись, потрібен евакуатор"
        urgencyKey == "yellow" -> "Жовтий — їхати обережно до СТО"
        uncertain -> "Не визначено: опис надто загальний для оцінки ризику"
        else -> "Зелений — можна їхати"
    }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant),
        elevation = CardDefaults.cardElevation(defaultElevation = 6.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Результат діагностики",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold,
                    modifier = Modifier.weight(1f, fill = false),
                    maxLines = 2
                )
                Spacer(modifier = Modifier.width(8.dp))
                // Urgency Badge
                Surface(
                    color = urgencyColor,
                    shape = MaterialTheme.shapes.small
                ) {
                    Text(
                        text = urgencyLabel,
                        color = Color.White,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = FontWeight.Bold,
                        maxLines = 1,
                        softWrap = false,
                        overflow = TextOverflow.Ellipsis
                    )
                }
            }

            HorizontalDivider()

            Text(
                text = "Рівень терміновості: " + urgencyText,
                style = MaterialTheme.typography.bodyMedium,
                color = urgencyColor,
                fontWeight = FontWeight.SemiBold
            )

            Text(
                text = if (uncertain) {
                    "Найімовірніша система: ${result.systemUa} (${result.system}) — не підтверджено"
                } else {
                    "Система: ${result.systemUa} (${result.system})"
                },
                style = MaterialTheme.typography.bodyLarge,
                fontWeight = FontWeight.SemiBold
            )

            Text(
                text = "Ймовірність: ${(result.confidence * 100).toInt()}%",
                style = MaterialTheme.typography.bodyMedium
            )

            Text(
                text = "Рекомендація:\n${result.advice}",
                style = MaterialTheme.typography.bodyMedium
            )

            if (uncertain) {
                Text(
                    text = "Орієнтовну вартість і час ремонту не показано: " +
                            "поки система не визначена надійно, така оцінка вводила б в оману.",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Medium
                )
            } else {
                Text(
                    text = "Орієнтовна вартість: ${result.costUah.min.toInt()} – ${result.costUah.max.toInt()} грн",
                    style = MaterialTheme.typography.bodyMedium,
                    fontWeight = FontWeight.Medium
                )

                Text(
                    text = "Час ремонту: ${result.durationHours.min} - ${result.durationHours.max} год.",
                    style = MaterialTheme.typography.bodyMedium
                )
            }
            Spacer(modifier = Modifier.height(4.dp))

            // Disclaimer
            Surface(
                color = MaterialTheme.colorScheme.errorContainer.copy(alpha = 0.5f),
                shape = MaterialTheme.shapes.extraSmall
            ) {
                Text(
                    text = "⚠️ Застереження: ${result.disclaimer}",
                    color = MaterialTheme.colorScheme.onErrorContainer,
                    style = MaterialTheme.typography.bodySmall,
                    modifier = Modifier.padding(8.dp)
                )
            }
        }
    }
}

@Composable
fun ErrorCard(
    message: String,
    onRetry: () -> Unit
) {
    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer),
        elevation = CardDefaults.cardElevation(defaultElevation = 4.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Помилка діагностики",
                style = MaterialTheme.typography.titleMedium,
                color = MaterialTheme.colorScheme.onErrorContainer,
                fontWeight = FontWeight.Bold
            )

            Text(
                text = message,
                style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onErrorContainer
            )

            Button(
                onClick = onRetry,
                colors = ButtonDefaults.buttonColors(
                    containerColor = MaterialTheme.colorScheme.error,
                    contentColor = MaterialTheme.colorScheme.onError
                )
            ) {
                Text("Спробувати ще раз")
            }
        }
    }
}

@Composable
fun HistorySection(history: List<HistoryEntry>, onOpen: () -> Unit) {
    if (history.isEmpty()) return
    Card(
        modifier = Modifier.fillMaxWidth(),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Text(
                    text = "Історія сесії (" + history.size + ")",
                    style = MaterialTheme.typography.titleMedium,
                    fontWeight = FontWeight.Bold
                )
                TextButton(onClick = onOpen) {
                    Text("Відкрити")
                }
            }
            Spacer(modifier = Modifier.height(8.dp))
            history.take(3).forEach { item ->
                HistoryRow(item)
                HorizontalDivider()
            }
        }
    }
}

@Composable
fun HistoryRow(item: HistoryEntry) {
    val color = when (item.urgency.lowercase()) {
        "red" -> Color(0xFFD32F2F)
        "yellow" -> Color(0xFFED6C02)
        else -> Color(0xFF2E7D32)
    }
    Column(modifier = Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(modifier = Modifier.size(10.dp).background(color, CircleShape))
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = item.systemUa,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }
        Text(
            text = item.diagnosedAt.ifEmpty { "—" } + " · " + (item.requestId?.take(8) ?: "—"),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant
        )
    }
}
