package com.example.autopulseai.network

import com.google.gson.annotations.SerializedName

data class DiagnoseRequest(
    @SerializedName("make")
    val make: String,

    @SerializedName("year")
    val year: Int,

    @SerializedName("mileage_km")
    val mileageKm: Int,

    @SerializedName("description")
    val description: String,

    @SerializedName("warning_light")
    val warningLight: Boolean = false
)

data class RangeDto(
    @SerializedName("min")
    val min: Double,

    @SerializedName("max")
    val max: Double
)

data class DiagnoseResponse(
    @SerializedName("system")
    val system: String,

    @SerializedName("system_ua")
    val systemUa: String,

    @SerializedName("confidence")
    val confidence: Float,

    @SerializedName("urgency")
    val urgency: String,

    @SerializedName("advice")
    val advice: String,

    @SerializedName("cost_uah")
    val costUah: RangeDto,

    @SerializedName("duration_hours")
    val durationHours: RangeDto,

    @SerializedName("disclaimer")
    val disclaimer: String,

    @SerializedName("request_id")
    val requestId: String? = null,

    @SerializedName("diagnosed_at")
    val diagnosedAt: String? = null,

    @SerializedName("source")
    val source: String? = null,

    @SerializedName("confident")
    val confident: Boolean = true,

    @SerializedName("alternatives")
    val alternatives: List<AlternativeDto> = emptyList()
)

data class AlternativeDto(
    @SerializedName("system")
    val system: String,

    @SerializedName("system_ua")
    val systemUa: String,

    @SerializedName("confidence")
    val confidence: Float
)
