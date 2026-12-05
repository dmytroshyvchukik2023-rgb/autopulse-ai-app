package com.example.autopulseai.data

import android.content.ContentValues
import android.content.Context
import android.database.Cursor
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_ADVICE
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_CONFIDENCE
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_COST_MAX
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_COST_MIN
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_DESCRIPTION
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_DIAGNOSED_AT
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_DURATION_MAX
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_DURATION_MIN
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_ID
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_MAKE
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_MILEAGE
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_REQUEST_ID
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_STATUS
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_SYSTEM
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_SYSTEM_UA
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_URGENCY
import com.example.autopulseai.data.HistoryDbHelper.Companion.COL_YEAR
import com.example.autopulseai.data.HistoryDbHelper.Companion.TABLE
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

/**
 * Єдина точка доступу до локальної історії.
 * Операції з базою відокремлені від коду інтерфейсу і виконуються на IO-диспетчері.
 */
class HistoryRepository(context: Context) {

    private val helper = HistoryDbHelper(context)

    suspend fun insert(entry: HistoryEntry): Long = withContext(Dispatchers.IO) {
        val values = ContentValues().apply {
            put(COL_DIAGNOSED_AT, entry.diagnosedAt)
            put(COL_REQUEST_ID, entry.requestId)
            put(COL_MAKE, entry.make)
            put(COL_YEAR, entry.year)
            put(COL_MILEAGE, entry.mileageKm)
            put(COL_DESCRIPTION, entry.description)
            put(COL_SYSTEM, entry.system)
            put(COL_SYSTEM_UA, entry.systemUa)
            put(COL_URGENCY, entry.urgency)
            put(COL_ADVICE, entry.advice)
            put(COL_CONFIDENCE, entry.confidence)
            put(COL_COST_MIN, entry.costMin)
            put(COL_COST_MAX, entry.costMax)
            put(COL_DURATION_MIN, entry.durationMin)
            put(COL_DURATION_MAX, entry.durationMax)
            put(COL_STATUS, entry.status)
        }
        helper.writableDatabase.insert(TABLE, null, values)
    }

    suspend fun getAll(): List<HistoryEntry> = withContext(Dispatchers.IO) {
        val result = mutableListOf<HistoryEntry>()
        helper.readableDatabase.query(
            TABLE, null, null, null, null, null, "$COL_ID DESC"
        ).use { cursor ->
            while (cursor.moveToNext()) {
                result.add(cursor.toEntry())
            }
        }
        result
    }

    suspend fun getById(id: Long): HistoryEntry? = withContext(Dispatchers.IO) {
        helper.readableDatabase.query(
            TABLE, null, "$COL_ID = ?", arrayOf(id.toString()), null, null, null
        ).use { cursor ->
            if (cursor.moveToFirst()) cursor.toEntry() else null
        }
    }

    suspend fun deleteById(id: Long): Int = withContext(Dispatchers.IO) {
        helper.writableDatabase.delete(TABLE, "$COL_ID = ?", arrayOf(id.toString()))
    }

    suspend fun clearAll(): Int = withContext(Dispatchers.IO) {
        helper.writableDatabase.delete(TABLE, null, null)
    }

    private fun Cursor.toEntry(): HistoryEntry = HistoryEntry(
        id = getLong(getColumnIndexOrThrow(COL_ID)),
        diagnosedAt = getString(getColumnIndexOrThrow(COL_DIAGNOSED_AT)),
        requestId = getString(getColumnIndexOrThrow(COL_REQUEST_ID)),
        make = getString(getColumnIndexOrThrow(COL_MAKE)),
        year = getInt(getColumnIndexOrThrow(COL_YEAR)),
        mileageKm = getInt(getColumnIndexOrThrow(COL_MILEAGE)),
        description = getString(getColumnIndexOrThrow(COL_DESCRIPTION)),
        system = getString(getColumnIndexOrThrow(COL_SYSTEM)),
        systemUa = getString(getColumnIndexOrThrow(COL_SYSTEM_UA)),
        urgency = getString(getColumnIndexOrThrow(COL_URGENCY)),
        advice = getString(getColumnIndexOrThrow(COL_ADVICE)),
        confidence = getFloat(getColumnIndexOrThrow(COL_CONFIDENCE)),
        costMin = getDouble(getColumnIndexOrThrow(COL_COST_MIN)),
        costMax = getDouble(getColumnIndexOrThrow(COL_COST_MAX)),
        durationMin = getDouble(getColumnIndexOrThrow(COL_DURATION_MIN)),
        durationMax = getDouble(getColumnIndexOrThrow(COL_DURATION_MAX)),
        status = getString(getColumnIndexOrThrow(COL_STATUS))
    )
}
