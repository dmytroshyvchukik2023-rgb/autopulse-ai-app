package com.example.autopulseai.ui

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.autopulseai.data.HistoryEntry
import com.example.autopulseai.data.HistoryRepository
import com.example.autopulseai.network.DiagnoseRequest
import com.example.autopulseai.network.DiagnoseResponse
import com.example.autopulseai.network.RetrofitClient
import com.google.gson.JsonParseException
import com.google.gson.JsonSyntaxException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import retrofit2.HttpException
import java.io.IOException

sealed interface DiagnoseUiState {
    object Idle : DiagnoseUiState
    object Loading : DiagnoseUiState
    data class Success(val result: DiagnoseResponse) : DiagnoseUiState
    data class Error(val message: String) : DiagnoseUiState
}

class DiagnoseViewModel(application: Application) : AndroidViewModel(application) {

    private val repository = HistoryRepository(application)

    private val _uiState = MutableStateFlow<DiagnoseUiState>(DiagnoseUiState.Idle)
    val uiState: StateFlow<DiagnoseUiState> = _uiState.asStateFlow()

    // Input fields state
    var make: String = ""
    var year: String = ""
    var mileage: String = ""
    var description: String = ""
    var warningLight: Boolean = false

    private val _validationError = MutableStateFlow<String?>(null)
    val validationError: StateFlow<String?> = _validationError.asStateFlow()

    private val _history = MutableStateFlow<List<HistoryEntry>>(emptyList())
    val history: StateFlow<List<HistoryEntry>> = _history.asStateFlow()

    private val _historyLoading = MutableStateFlow(false)
    val historyLoading: StateFlow<Boolean> = _historyLoading.asStateFlow()

    private val _selectedEntry = MutableStateFlow<HistoryEntry?>(null)
    val selectedEntry: StateFlow<HistoryEntry?> = _selectedEntry.asStateFlow()

    init {
        loadHistory()
    }

    fun loadHistory() {
        viewModelScope.launch {
            _historyLoading.value = true
            _history.value = repository.getAll()
            _historyLoading.value = false
        }
    }

    fun selectEntry(entry: HistoryEntry?) {
        _selectedEntry.value = entry
    }

    fun deleteEntry(id: Long) {
        viewModelScope.launch {
            repository.deleteById(id)
            _selectedEntry.value = null
            _history.value = repository.getAll()
        }
    }

    fun clearHistory() {
        viewModelScope.launch {
            repository.clearAll()
            _selectedEntry.value = null
            _history.value = repository.getAll()
        }
    }

    fun resetState() {
        _uiState.value = DiagnoseUiState.Idle
        _validationError.value = null
    }

    fun diagnose() {
        val trimmedMake = make.trim()
        val trimmedDesc = description.trim()
        val yearInt = year.toIntOrNull()
        val mileageInt = mileage.toIntOrNull()

        if (trimmedMake.isEmpty()) {
            _validationError.value = "Будь ласка, введіть марку автомобіля."
            return
        }
        if (yearInt == null || yearInt !in 1980..2026) {
            _validationError.value = "Рік повинен бути в діапазоні від 1980 до 2026."
            return
        }
        if (mileageInt == null || mileageInt < 0) {
            _validationError.value = "Пробіг має бути невід'ємним числом (>= 0)."
            return
        }
        if (trimmedDesc.isEmpty()) {
            _validationError.value = "Опис симптому не може бути порожнім."
            return
        }

        _validationError.value = null
        _uiState.value = DiagnoseUiState.Loading

        viewModelScope.launch {
            try {
                val request = DiagnoseRequest(
                    make = trimmedMake,
                    year = yearInt,
                    mileageKm = mileageInt,
                    description = trimmedDesc,
                    warningLight = warningLight
                )

                val response = RetrofitClient.apiService.diagnose(request)
                if (response.isSuccessful && response.body() != null) {
                    val body = response.body()!!
                    _uiState.value = DiagnoseUiState.Success(body)
                    saveToHistory(request, body)
                } else {
                    val message = when (response.code()) {
                        422 -> "Некоректні дані. Перевірте марку, рік, пробіг та опис симптому."
                        in 500..599 -> "Сервіс тимчасово недоступний. Спробуйте пізніше."
                        else -> "Не вдалося отримати результат (код ${response.code()})."
                    }
                    _uiState.value = DiagnoseUiState.Error(message)
                }
            } catch (e: HttpException) {
                _uiState.value = DiagnoseUiState.Error("Помилка мережі (HTTP ${e.code()}): ${e.message()}")
            } catch (e: IOException) {
                _uiState.value = DiagnoseUiState.Error("Сервер недоступний. Перевірте підключення до інтернету.")
            } catch (e: JsonSyntaxException) {
                _uiState.value = DiagnoseUiState.Error("Помилка формату даних (JSON): не вдалося розібрати відповідь сервера.")
            } catch (e: JsonParseException) {
                _uiState.value = DiagnoseUiState.Error("Помилка розбору JSON: ${e.localizedMessage}")
            } catch (e: Exception) {
                _uiState.value = DiagnoseUiState.Error("Сталася непередбачена помилка: ${e.localizedMessage ?: e.toString()}")
            }
        }
    }

    /**
     * Зберігає ЛИШЕ успішний результат. Помилки backend та неповні відповіді
     * у локальну історію не потрапляють.
     */
    private suspend fun saveToHistory(request: DiagnoseRequest, result: DiagnoseResponse) {
        val entry = HistoryEntry(
            diagnosedAt = result.diagnosedAt ?: "",
            requestId = result.requestId,
            make = request.make,
            year = request.year,
            mileageKm = request.mileageKm,
            description = request.description,
            system = result.system,
            systemUa = result.systemUa,
            urgency = result.urgency,
            advice = result.advice,
            confidence = result.confidence,
            costMin = result.costUah.min,
            costMax = result.costUah.max,
            durationMin = result.durationHours.min,
            durationMax = result.durationHours.max
        )
        repository.insert(entry)
        _history.value = repository.getAll()
    }
}
