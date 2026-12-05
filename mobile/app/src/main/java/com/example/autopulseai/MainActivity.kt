package com.example.autopulseai

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.lifecycle.viewmodel.compose.viewModel
import com.example.autopulseai.ui.DiagnoseScreen
import com.example.autopulseai.ui.DiagnoseViewModel
import com.example.autopulseai.ui.HistoryScreen
import com.example.autopulseai.ui.theme.AutoPulseAITheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            AutoPulseAITheme {
                val viewModel: DiagnoseViewModel = viewModel()
                var showHistory by remember { mutableStateOf(false) }

                if (showHistory) {
                    BackHandler { showHistory = false }
                    HistoryScreen(
                        viewModel = viewModel,
                        onBack = { showHistory = false },
                        modifier = Modifier.fillMaxSize()
                    )
                } else {
                    DiagnoseScreen(
                        viewModel = viewModel,
                        onOpenHistory = { showHistory = true },
                        modifier = Modifier.fillMaxSize()
                    )
                }
            }
        }
    }
}
