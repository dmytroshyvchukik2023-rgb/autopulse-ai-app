# Architecture

![Архітектура AutoPulse AI](architecture.png)

## Компоненти

### Мобільний застосунок (`mobile/`)

Kotlin, Jetpack Compose, Material 3.

| Файл | Відповідальність |
|---|---|
| `MainActivity.kt` | Точка входу, встановлює тему й екран |
| `ui/DiagnoseScreen.kt` | Форма введення, відображення станів, результату та історії сесії (`HistorySection`, `HistoryRow`) |
| `ui/DiagnoseViewModel.kt` | Стан екрана (`StateFlow`), валідація полів, виклик API, обробка помилок, історія сесії |
| `ui/theme/` | Кольори, типографіка, тема Material 3 |
| `network/ApiService.kt` | Опис endpoint для Retrofit |
| `network/RetrofitClient.kt` | Налаштування Retrofit, Gson, OkHttp, таймаути, `BASE_URL` з `BuildConfig` |
| `network/Models.kt` | DTO: `DiagnoseRequest`, `DiagnoseResponse`, `RangeDto` |
| `ui/HistoryScreen.kt` | Екран локальної історії: список, порожній стан, деталі запису, видалення, очищення |
| `data/HistoryEntry.kt` | Модель запису локальної історії |
| `data/HistoryDbHelper.kt` | Схема локальної бази SQLite |
| `data/HistoryRepository.kt` | Операції з базою, відокремлені від інтерфейсу |

Стан екрана описаний запечатаним інтерфейсом `DiagnoseUiState`:
`Idle`, `Loading`, `Success(result)`, `Error(message)`.

Окремо від стану екрана `DiagnoseViewModel` тримає `_history: MutableStateFlow<List<HistoryEntry>>` —
історію успішних діагностик, завантажену з локальної бази. Після успішної відповіді запис
додається в базу через `HistoryRepository`, після чого список перечитується. Помилки до історії
не потрапляють. Деталі сховища — у [local-storage.md](local-storage.md).

Навігація між двома екранами реалізована станом `showHistory` у `MainActivity`
без окремої бібліотеки навігації; апаратна кнопка «Назад» обробляється через `BackHandler`.

### Backend (`backend/`)

Python, FastAPI, Pydantic v2, scikit-learn.

| Файл | Відповідальність |
|---|---|
| `app/main.py` | Створення застосунку, CORS, endpoints `/health` і `/diagnose`, обробники помилок, генерація `request_id` і `diagnosed_at` |
| `app/models.py` | Pydantic-моделі запиту й відповіді, валідація полів |
| `app/config.py` | Налаштування через environment variables (`pydantic-settings`) |
| `app/ai_classifier.py` | AI-компонент: TF-IDF + Logistic Regression, навчання при старті |
| `app/estimator.py` | Рівень терміновості, вартість, тривалість, застереження |
| `app/knowledge_base.json` | База знань: діапазони вартості й часу по системах авто |

## Потік даних

```
Користувач
   │ вводить дані й натискає «Діагностувати»
   ▼
DiagnoseScreen  ──►  DiagnoseViewModel
                         │ валідація на клієнті
                         │ стан → Loading
                         ▼
                    RetrofitClient / ApiService
                         │ POST /diagnose (JSON)
                         ▼
                    FastAPI main.py
                         │ валідація Pydantic (models.py)
                         ▼
                    ai_classifier.predict(description)
                         │ система + впевненість
                         ▼
                    estimator.estimate_repair()
                         │ терміновість, вартість, час, застереження
                         │ дані з knowledge_base.json
                         ▼
                    JSON-відповідь
                         │
                         ▼
                    DiagnoseViewModel → стан Success
                         │
                         ├─► HistoryRepository.insert() → SQLite
                         │        (лише успішний результат)
                         ▼
                    DiagnoseScreen показує картку результату
                    і три останні записи історії;
                    повний список — на екрані HistoryScreen
```

У разі збою на будь-якому кроці стан переходить у `Error`, користувач бачить
узагальнене повідомлення й кнопку «Спробувати ще раз».

## Мережа

Адреса backend задається не в коді, а через `buildConfigField` у
`mobile/app/build.gradle.kts` і читається як `BuildConfig.BASE_URL`.

| Середовище | Значення | Примітка |
|---|---|---|
| Емулятор (основний спосіб) | `http://localhost:8000/` | Потребує `adb reverse tcp:8000 tcp:8000` |
| Емулятор (альтернатива) | `http://10.0.2.2:8000/` | Може блокуватися брандмауером Windows |
| Фізичний пристрій | `http://<IP-ПК>:8000/` | Спільна Wi-Fi мережа, backend слухає `0.0.0.0` |

## Архітектурні межі станом на зараз

`DiagnoseViewModel` наразі поєднує валідацію, виклик мережі й формування повідомлень
для UI, а DTO з мережевого шару використовуються безпосередньо як модель екрана.
Це свідоме спрощення MVP; розділення відповідальності заплановане на
Лабораторну роботу №5 (див. `known-limitations.md`).
