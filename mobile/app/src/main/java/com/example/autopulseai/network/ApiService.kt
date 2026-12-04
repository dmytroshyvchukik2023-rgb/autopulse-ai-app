package com.example.autopulseai.network

import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.POST

interface ApiService {
    @POST("diagnose")
    suspend fun diagnose(
        @Body request: DiagnoseRequest
    ): Response<DiagnoseResponse>
}
