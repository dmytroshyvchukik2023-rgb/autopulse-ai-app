# AutoPulse AI

Мобільний застосунок первинної діагностики автомобіля за описом симптому.
Водій вводить дані авто та описує проблему своїми словами — AI-компонент на backend
визначає ймовірну несправну систему, рівень терміновості, орієнтовну вартість
і тривалість ремонту.

Проєкт виконано в межах курсу «Програмування мобільних додатків»:
ЛР1 — концепція та архітектура, ЛР2 — MVP, ЛР3 — Knowledge Base та vibe coding,
ЛР4 — локальні дані, ЛР5 — оптимізація архітектури (**варіант Б, backend на FastAPI**;
сценарій `POST /diagnose`), ЛР6 — розвиток AI-функціональності (**варіант А,
розширення наявної функції**), ЛР7 — підсумкова інтеграція, тестування та збірка APK.

**Готова збірка:** [`release/autopulse-ai-v1.0-debug.apk`](release/autopulse-ai-v1.0-debug.apk)
(debug, 12 МБ, зібрана з commit `ce2e33d`).

---

## Основний сценарій

1. Користувач на єдиному екрані вводить марку авто, рік випуску, пробіг і текстовий опис
   симптому, за потреби позначає «Горить індикатор Check Engine».
2. Застосунок надсилає `POST /diagnose` на backend.
3. Backend валідує дані через Pydantic.
4. AI-класифікатор (TF-IDF + Logistic Regression) визначає систему автомобіля.
5. Сервіс оцінки обчислює рівень терміновості, діапазон вартості та часу ремонту
   за базою знань і віком авто.
6. Мобільний екран показує результат разом із застереженням, що оцінка є орієнтовною.

Екран має чотири стани: початковий, завантаження, успіх і помилка.
З екрана помилки можна повторити запит без перезапуску застосунку.

Рівень терміновості показується кольоровим бейджем: **НЕГАЙНО** (червоний),
**ОБЕРЕЖНО** (жовтий), **МОЖНА ЇХАТИ** (зелений).

Якщо AI не може надійно визначити систему, застосунок каже про це прямо:
показує блок «Результат ненадійний», просить уточнити опис і наводить
найімовірніші альтернативи з їхніми оцінками.

Під карткою результату показуються три останні записи **локальної історії** і кнопка
«Відкрити». Повний список — на окремому екрані «Історія діагностик»: записи від новіших
до старіших, тап відкриває деталі (вхідні дані та результат), є видалення одного запису
й очищення всієї історії — обидві дії з підтвердженням.

Історія зберігається в локальній базі SQLite у приватному каталозі застосунку
й **залишається доступною після перезапуску**. До історії потрапляють лише успішні
результати: помилки backend і неповні відповіді не зберігаються.
Деталі — у [docs/local-storage.md](docs/local-storage.md).

---

## Структура репозиторію

```
autopulse-ai-app/
├── backend/              FastAPI + AI-компонент
│   ├── app/
│   │   ├── main.py                 складання застосунку
│   │   ├── api/                    роутери, обробники помилок, DI
│   │   ├── schemas/                Pydantic-моделі запиту й відповіді
│   │   ├── services/               сценарій діагностики та чисті функції оцінки
│   │   ├── domain/                 моделі, помилки, Protocol-інтерфейси
│   │   ├── infrastructure/         класифікатори та довідник
│   │   ├── core/config.py          конфігурація через environment variables
│   │   └── knowledge_base.json     база знань по системах авто
│   ├── tests/                      23 тести на pytest
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── mobile/               Android-застосунок (Kotlin, Jetpack Compose)
│   └── app/src/main/java/com/example/autopulseai/
│       ├── MainActivity.kt
│       ├── network/      Retrofit, DTO-моделі, клієнт
│       ├── data/         локальна історія: модель, схема SQLite, репозиторій
│       └── ui/           екрани діагностики та історії, ViewModel
└── docs/                 документація, скріншоти, тести
```

---

## Вимоги до середовища

| Компонент | Вимога |
|---|---|
| Android | 7.0 (API 24) і вище; перевірено на Android 11 (API 30) |
| Android Studio | версія з підтримкою AGP 9.5.3; потрібна лише для збірки з коду |
| Python | 3.11 і вище |
| Місце на диску | ≈500 МБ для віртуального середовища backend |
| Мережа | ПК і пристрій в одній мережі **або** USB/емулятор із `adb reverse` |
| Інтернет | потрібен лише для встановлення залежностей; AI працює локально без зовнішніх API і ключів |

## Швидкий старт: встановити APK і запустити

```bash
# 1. backend
cd backend
python -m venv .venv
.venv\Scripts\activate            # Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000

# 2. у другому вікні — встановити застосунок
adb install release/autopulse-ai-v1.0-debug.apk
adb reverse tcp:8000 tcp:8000

# 3. запустити AutoPulseAI з іконки на пристрої
```

Перевірка, що все піднялося: `curl http://127.0.0.1:8000/health` має повернути
`{"status":"ok","service":"AutoPulse AI","classifier":"fallback"}`.

Якщо `adb` не в `PATH`, вказуйте повний шлях, наприклад
`"E:\Android\Sdk\platform-tools\adb.exe"`.

## Технології

**Backend:** Python 3.11+, FastAPI, Pydantic v2, pydantic-settings, scikit-learn, Uvicorn
**Mobile:** Kotlin, Jetpack Compose, Material 3, Retrofit 2, Gson, OkHttp, ViewModel + StateFlow, SQLite (`SQLiteOpenHelper`)

---

## Запуск backend

```bash
cd backend
python -m venv .venv
```

Активація віртуального середовища:

```bash
.venv\Scripts\activate          # Windows PowerShell / CMD
source .venv/Scripts/activate   # Git Bash / MSYS2
source .venv/bin/activate       # Linux / macOS
```

Встановлення залежностей і запуск:

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Перевірка:

- Swagger UI — http://127.0.0.1:8000/docs
- Health check — http://127.0.0.1:8000/health (поле `classifier` показує активну реалізацію)

### Тести backend

```bash
cd backend
pip install -r requirements-dev.txt
python -m pytest
```

Очікуваний результат: **29 passed**. Тести не потребують мережі й не навчають ML-модель.

За потреби скопіюйте `.env.example` у `.env` і змініть параметри.
Файл `.env` у репозиторій не потрапляє.

| Змінна | Типово | Призначення |
|---|---|---|
| `APP_HOST`, `APP_PORT` | `0.0.0.0`, `8000` | Адреса сервісу |
| `CLASSIFIER_PROVIDER` | `sklearn` | Реалізація класифікатора: `sklearn` або `keyword` |
| `ENABLE_FALLBACK` | `true` | Резервний класифікатор при збої основного |
| `CURRENT_YEAR` | `2026` | Рік, відносно якого рахується вік авто |
| `CONFIDENCE_THRESHOLD` | `0.25` | Нижче цього значення результат позначається ненадійним |

---

## Запуск мобільного застосунку

1. Відкрити в Android Studio папку **`mobile`** (саме її, не корінь репозиторію).
2. Дочекатися Gradle Sync.
3. Запустити емулятор або під'єднати фізичний пристрій.
4. Натиснути **Run ▶**.

### Мережева адреса backend

Адреса задається не в коді, а в конфігурації складання —
`mobile/app/build.gradle.kts`, поле `BASE_URL`:

```kotlin
buildConfigField("String", "BASE_URL", "\"http://localhost:8000/\"")
```

Застосунок читає її через `BuildConfig.BASE_URL` у `RetrofitClient.kt`.

**Основний спосіб (використаний у роботі) — перенаправлення порту емулятора на ПК.**
Виконати один раз після запуску емулятора:

```bash
adb reverse tcp:8000 tcp:8000
```

Якщо `adb` не в PATH, вказати повний шлях, наприклад:
`"E:\Android\Sdk\platform-tools\adb.exe" reverse tcp:8000 tcp:8000`

**Альтернативи:**

| Ситуація | Значення `BASE_URL` | Примітка |
|---|---|---|
| Емулятор без `adb reverse` | `http://10.0.2.2:8000/` | `10.0.2.2` — це `localhost` ПК з боку емулятора. Може блокуватися брандмауером Windows |
| Фізичний телефон у тій самій Wi-Fi мережі | `http://<IP-ПК>:8000/` | IP дізнатися командою `ipconfig`; backend має слухати `0.0.0.0` |

Після зміни `BASE_URL` обов'язково **Sync Now** і повторний **Run ▶**,
інакше на пристрої залишиться стара збірка.

---

## API

Короткий опис:

| Метод | Шлях | Призначення |
|---|---|---|
| `GET` | `/health` | Перевірка доступності сервісу |
| `POST` | `/diagnose` | Основний сценарій: опис симптому → діагноз |

Відповідь `POST /diagnose` містить, окрім результату діагностики, поля `request_id` (UUID запиту)
і `diagnosed_at` (час у UTC, ISO 8601). Обидва необов'язкові — старі збірки застосунку
залишаються сумісними.

Повний опис полів, прикладів запитів, відповідей і кодів помилок — у [docs/API.md](docs/API.md).

---

## Документація

- [docs/API.md](docs/API.md) — контракт API, приклади коректного та некоректного запиту
- [docs/AI_TESTS.md](docs/AI_TESTS.md) — перевірка AI-функції на тестових прикладах і обов'язкові тест-сценарії
- [docs/LIMITATIONS.md](docs/LIMITATIONS.md) — обмеження поточної версії MVP
- [docs/screenshots/](docs/screenshots/) — скріншоти завершеного сценарію

### Knowledge Base (Лабораторна робота №3)

- [docs/project-overview.md](docs/project-overview.md) — проблема, користувач, основний сценарій, межі MVP
- [docs/requirements.md](docs/requirements.md) — реалізовані й незавершені вимоги, критерії готовності
- [docs/architecture.md](docs/architecture.md) — компоненти, потік даних, схема
- [docs/api-contract.md](docs/api-contract.md) — контракт API та правила його зміни
- [docs/ai-component.md](docs/ai-component.md) — призначення, формат даних, обмеження, fallback
- [docs/testing.md](docs/testing.md) — команди запуску та обов'язкові сценарії перевірки
- [docs/known-limitations.md](docs/known-limitations.md) — технічний борг і ризики
- [docs/decisions.md](docs/decisions.md) — журнал технічних рішень
- [docs/ai-instructions.md](docs/ai-instructions.md) — правила роботи coding agent
- [docs/vibe-coding-report.md](docs/vibe-coding-report.md) — порівняння планів з контекстом і без
- [docs/local-storage.md](docs/local-storage.md) — локальне сховище: вибір технології, структура запису, що не зберігається
- [docs/refactoring-report.md](docs/refactoring-report.md) — ЛР5: проблеми початкової реалізації, нові межі відповідальності, інтерфейс і реалізації, тести, висновки
- [docs/ai-evolution-report.md](docs/ai-evolution-report.md) — ЛР6: порівняння версій AI-функції «до/після» на контрольному наборі з 10 прикладів
- [docs/final-test-report.md](docs/final-test-report.md) — ЛР7: середовище, 10 функціональних перевірок із доказами, знайдені дефекти та виправлення, обмеження фінальної версії
- [docs/defense-plan.md](docs/defense-plan.md) — план демонстрації на 7–10 хвилин і відповіді на питання до захисту

---

## Безпека

- Ключі та параметри задаються через environment variables, `.env` не комітиться.
- Застосунок не збирає персональні дані; запитується лише дозвіл `INTERNET`.
- Внутрішні повідомлення про помилки та stack trace користувачеві не показуються —
  клієнт отримує лише узагальнені повідомлення.
- Усі оцінки супроводжуються застереженням, що вони орієнтовні й не замінюють
  діагностику на СТО.
