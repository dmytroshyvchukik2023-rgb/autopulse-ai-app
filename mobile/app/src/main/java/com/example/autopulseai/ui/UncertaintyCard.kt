package com.example.autopulseai.ui

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.example.autopulseai.network.DiagnoseResponse

/**
 * Показує чесне попередження, коли AI не зміг надійно визначити систему,
 * і список найімовірніших альтернатив.
 *
 * Якщо результат надійний і альтернатив немає — не малюється взагалі.
 */
@Composable
fun UncertaintyCard(result: DiagnoseResponse) {
    val uncertain = result.confident == false
    val alternatives = result.alternatives.orEmpty()

    if (!uncertain && alternatives.isEmpty()) return

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(
            containerColor = if (uncertain) {
                MaterialTheme.colorScheme.errorContainer
            } else {
                MaterialTheme.colorScheme.surfaceVariant
            }
        ),
        elevation = CardDefaults.cardElevation(defaultElevation = 2.dp)
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            if (uncertain) {
                Text(
                    text = "⚠ Результат ненадійний",
                    style = MaterialTheme.typography.titleSmall,
                    fontWeight = FontWeight.Bold
                )
                Text(
                    text = "Опис занадто загальний, щоб упевнено визначити систему. " +
                        "Уточніть симптом — коли він з'являється, на якій швидкості, " +
                        "які звуки чи запахи його супроводжують.",
                    style = MaterialTheme.typography.bodySmall
                )
            }

            if (alternatives.isNotEmpty()) {
                Text(
                    text = "Інші можливі варіанти:",
                    style = MaterialTheme.typography.labelLarge,
                    fontWeight = FontWeight.SemiBold
                )
                alternatives.forEach { item ->
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.SpaceBetween
                    ) {
                        Text(
                            text = item.systemUa,
                            style = MaterialTheme.typography.bodySmall
                        )
                        Text(
                            text = "${(item.confidence * 100).toInt()}%",
                            style = MaterialTheme.typography.bodySmall,
                            fontWeight = FontWeight.SemiBold
                        )
                    }
                }
            }

            if (result.source == "fallback") {
                Text(
                    text = "Відповідь надано резервним алгоритмом: основна модель була недоступна.",
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }
    }
}
