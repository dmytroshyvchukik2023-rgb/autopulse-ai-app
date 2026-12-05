package com.example.autopulseai.data

/**
 * Один запис локальної історії діагностик.
 * Зберігається в SQLite-таблиці diagnosis_history.
 */
data class HistoryEntry(
    val id: Long = 0,
    val diagnosedAt: String,
    val requestId: String?,
    val make: String,
    val year: Int,
    val mileageKm: Int,
    val description: String,
    val system: String,
    val systemUa: String,
    val urgency: String,
    val advice: String,
    val confidence: Float,
    val costMin: Double,
    val costMax: Double,
    val durationMin: Double,
    val durationMax: Double,
    val status: String = "готово"
) {
    /** Короткий опис входу для списку. */
    val inputSummary: String
        get() = "$make, $year, $mileageKm км"

    /** Короткий опис результату для списку. */
    val resultSummary: String
        get() = systemUa
}
