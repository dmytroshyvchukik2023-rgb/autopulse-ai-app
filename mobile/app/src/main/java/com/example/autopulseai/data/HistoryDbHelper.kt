package com.example.autopulseai.data

import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper

/**
 * Локальна база даних застосунку (SQLite).
 * Файл бази лежить у приватному каталозі застосунку і переживає його перезапуск.
 */
class HistoryDbHelper(context: Context) :
    SQLiteOpenHelper(context.applicationContext, DB_NAME, null, DB_VERSION) {

    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL(
            """
            CREATE TABLE $TABLE (
                $COL_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                $COL_DIAGNOSED_AT TEXT NOT NULL,
                $COL_REQUEST_ID TEXT,
                $COL_MAKE TEXT NOT NULL,
                $COL_YEAR INTEGER NOT NULL,
                $COL_MILEAGE INTEGER NOT NULL,
                $COL_DESCRIPTION TEXT NOT NULL,
                $COL_SYSTEM TEXT NOT NULL,
                $COL_SYSTEM_UA TEXT NOT NULL,
                $COL_URGENCY TEXT NOT NULL,
                $COL_ADVICE TEXT NOT NULL,
                $COL_CONFIDENCE REAL NOT NULL,
                $COL_COST_MIN REAL NOT NULL,
                $COL_COST_MAX REAL NOT NULL,
                $COL_DURATION_MIN REAL NOT NULL,
                $COL_DURATION_MAX REAL NOT NULL,
                $COL_STATUS TEXT NOT NULL
            )
            """.trimIndent()
        )
    }

    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        db.execSQL("DROP TABLE IF EXISTS $TABLE")
        onCreate(db)
    }

    companion object {
        const val DB_NAME = "autopulse_history.db"
        const val DB_VERSION = 1

        const val TABLE = "diagnosis_history"
        const val COL_ID = "id"
        const val COL_DIAGNOSED_AT = "diagnosed_at"
        const val COL_REQUEST_ID = "request_id"
        const val COL_MAKE = "make"
        const val COL_YEAR = "year"
        const val COL_MILEAGE = "mileage_km"
        const val COL_DESCRIPTION = "description"
        const val COL_SYSTEM = "system"
        const val COL_SYSTEM_UA = "system_ua"
        const val COL_URGENCY = "urgency"
        const val COL_ADVICE = "advice"
        const val COL_CONFIDENCE = "confidence"
        const val COL_COST_MIN = "cost_min"
        const val COL_COST_MAX = "cost_max"
        const val COL_DURATION_MIN = "duration_min"
        const val COL_DURATION_MAX = "duration_max"
        const val COL_STATUS = "status"
    }
}
