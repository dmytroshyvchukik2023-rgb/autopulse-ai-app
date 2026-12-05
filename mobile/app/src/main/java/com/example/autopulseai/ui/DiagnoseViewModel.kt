package com.example.autopulseai.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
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

class DiagnoseViewModel : ViewModel() {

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

    private val _history = MutableStateFlow<List<DiagnoseResponse>>(emptyList())
    val history: StateFlow<List<DiagnoseResponse>> = _history.asStateFlow()

    fun clearHistory() {
        _history.value = emptyList()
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
                    _history.value = (listOf(body) + _history.value).take(20)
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
}
