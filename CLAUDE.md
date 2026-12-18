# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

"Psychology Helper" (`com.morozione.psychologyhelper`) — a Kotlin Multiplatform / Compose Multiplatform mental-wellness
app targeting **Android** and **iOS**. Features: email/password auth, daily mood tracking, journaling, an
AI chat assistant (Gemini) with mood-aware context, breathing exercises, and a profile/insights dashboard.
Backend is Firebase (Auth, Firestore, Storage) via the GitLive KMP wrappers.

## Build & run

Requires JDK 17+. `gradlew`/`gradlew.bat` need `JAVA_HOME` set — if it isn't, point it at Android Studio's
bundled JBR (e.g. `C:\Program Files\Android\Android Studio\jbr` on Windows).

```bash
# Fast Kotlin-only compile check (no resource/manifest/dex processing) — use this while iterating on errors
./gradlew :composeApp:compileDebugKotlinAndroid

# Full debug APK
./gradlew :composeApp:assembleDebug

# Release APK — signed only if RELEASE_KEYSTORE_PATH/PASSWORD/RELEASE_KEY_ALIAS/RELEASE_KEY_PASSWORD
# env vars are set (see distribute.yml); otherwise falls back to unsigned, same as before
./gradlew :composeApp:assembleRelease

# See errors across all modules instead of stopping at the first failure
./gradlew :composeApp:compileDebugKotlinAndroid --continue
```

There is no test suite in this repo yet (`commonTest` only wires `kotlin-test` in `composeApp`, with no
test sources).

**`composeApp/google-services.json` is required** even just to compile (the `processDebugGoogleServices`
task runs ahead of Kotlin compilation) and is gitignored. Locally, use a real file downloaded from the
Firebase console for `com.morozione.psychologyhelper`. CI (`.github/workflows/ci.yml`,
`distribute.yml`) writes it from the `GOOGLE_SERVICES_JSON` secret, falling back to a placeholder JSON
that's enough to compile but not to exercise real Firebase calls.

**Gemini chat** needs a `GEMINI_API_KEY` Gradle property (`-PGEMINI_API_KEY=...` or in
`gradle.properties`, not committed) — it's wired into `BuildConfig` on Android only.
`shared/core/data/.../GeminiApiKey.ios.kt` currently returns `""`; iOS chat is stubbed, not implemented.

**Signing** (`composeApp/build.gradle.kts`): the `debug` build type is signed with a dedicated, committed
`composeApp/debug.keystore.jks` (debug keys aren't sensitive — this just keeps one stable SHA-1/SHA-256
across every machine/CI runner instead of each dev's own auto-generated `~/.android/debug.keystore`). The
`release` build type is only signed when `RELEASE_KEYSTORE_PATH`/`RELEASE_KEYSTORE_PASSWORD`/
`RELEASE_KEY_ALIAS`/`RELEASE_KEY_PASSWORD` env vars are all set (CI decodes the keystore from the
`RELEASE_KEYSTORE_BASE64` secret in `distribute.yml`); without them it silently falls back to an unsigned
APK. An unsigned release APK is what previously made Firebase App Distribution installs fail while
Android Studio (which builds/installs the debug variant) worked fine. Both keystores' SHA-1/SHA-256 need
registering in Firebase console → Project Settings → Your apps → Add fingerprint for Google Sign-In and
Play Integrity to work.

**Google Sign-In** (Android only — iOS is stubbed the same way Gemini chat is, see
`shared/core/ui/.../GoogleSignInLauncher.ios.kt`): uses Credential Manager
(`androidx.credentials`/`googleid`), not the older `GoogleSignInClient`. `GOOGLE_WEB_CLIENT_ID` in
`shared/core/domain/.../util/GoogleAuthConfig.kt` is hardcoded — it's Firebase's auto-generated OAuth
"Web client ID", which is not a secret (it ships inside every APK's resources as
`R.string.default_web_client_id` regardless). If Google Sign-In is disabled/re-enabled in the Firebase
console, re-download `composeApp/google-services.json` and update that constant from its new
`oauth_client` entry (`client_type: 3`).

## Chat sessions, checkpoints & daily plan

The chat is session-based, not one endless log. Firestore layout under `users/{uid}/`:

- `chatSessions/{id}` — `startedAt`, `lastActivityAt`, `endedAt`, `active`, `summary`, `riskFlag`, `isAnalyzed`, optional `focusCheckpointId`/`focusTitle`.
- `chat/{id}` — messages, now with `sessionId` and an `expireAt` **Timestamp** (message time + 7 days).
- `checkpoints/{id}` — follow-ups extracted from a finished session (`TOPIC`/`ACTION`/`INSIGHT`, `OPEN`/`DONE`/`DISMISSED`). Ids are `<sessionId>_<n>`, so a retried analysis overwrites instead of duplicating.
- `dailyPlans/{yyyy-MM-dd}` — 2–4 checkbox items, generated once per day on the first Home load.

A session ends via the ✓ button or after 30 min of inactivity (checked by `ResumeChatUseCase` when the chat opens). `FinishChatSessionUseCase` asks Gemini (JSON mode) for a summary + checkpoints; a `riskFlag` conversation creates **no** checkpoints and shows a support card instead. If analysis fails, the session stays `isAnalyzed=false` and is retried on the next chat open. The assistant gets past-session summaries, open checkpoints and unfinished plan items as context instead of the full raw history. The daily plan falls back to rule-based items when Gemini is unavailable (e.g. iOS, where the key is stubbed).

**Manual Firebase console setup (not in code):**
- Firestore → TTL policies → add collection group `chat`, field `expireAt`. Until it's enabled, `ChatRepository.purgeExpiredMessages` still deletes old messages client-side whenever the chat opens.
- Queries filter on a single field (`sessionId`, `active`, `isAnalyzed`, `status`, `timestamp`) and sort client-side, so no composite indexes are needed.

## Localization (English + Ukrainian)

UI strings live in Compose Multiplatform resources per module: `src/commonMain/composeResources/values/strings.xml` (English, default) and `values-uk/strings.xml` (Ukrainian) — keep their keys identical. Each module sets `compose.resources { packageOfResClass = "com.morozione.psychologyhelper.<module>.resources" }`; `core:ui`'s `Res` is public and holds shared strings (mood labels via `Mood.localizedLabel()`/`labelRes`, breathing phases). Composables use `stringResource`/`pluralStringResource` (Ukrainian plurals need one/few/many/other); ScreenModels use the suspend `getString` — outside `reduce {}`, whose lambda isn't suspend. Domain enums keep English `label`s because those go into AI prompts.

The app follows the device language (Android 13+ per-app language via `res/xml/locales_config.xml`; iOS via `CFBundleLocalizations` in `Info.plist` — a language missing there is never reported to the app). `AppLanguage.current()` (domain) tells AI prompts which language to answer in, and picks the rule-based daily-plan fallback text.

## Module architecture

Gradle modules (see `settings.gradle.kts`):

```
composeApp                    — app entry points (MainActivity/MainViewController), Koin startup, navigation root
shared/core/domain            — entities, repository interfaces, use cases, expect/actual platform utils. No deps on other shared modules.
shared/core/data              — repository impls (Firebase/Ktor), DTOs, Koin `dataModule`/`domainModule`. Depends on domain.
shared/core/ui                — shared Compose components/theme (PsychologyButton, PsychologyCard, charts...). Depends on domain.
shared/feature/{auth,home,mood,journal,profile,chat} — one Gradle module per feature. Depend on domain + ui.
```

`composeApp` depends on every module directly (comment in its `build.gradle.kts` explains why: it needs
direct access to each feature's Koin module to wire up `startKoin`/`KoinApplication`). `shared/feature/home`
also depends on `mood`, `journal`, `profile`, and `chat` project-to-project, since its bottom-nav tabs embed
those features' screen content directly. `shared/feature/chat` additionally depends on `core:data`.

Platform-specific code uses Kotlin's `expect`/`actual` (see `AppPreferences`, `ImagePicker` in
`shared/core/domain/src/{androidMain,iosMain}`, `GeminiApiKey` in `shared/core/data`). **Anything shared
between `composeApp` and a `shared/feature/*` module must live in a `shared/*` module** — `composeApp`
depends on the feature modules, never the other way around, so an expect/actual class defined in
`composeApp` (as `AppPreferences` used to be) is invisible to feature code.

## Per-feature pattern (MVI + Voyager + Koin)

Every `shared/feature/*` module follows the same three-file shape (there's no shared base class — it's a
convention, not inheritance):

- `<Feature>Screen.kt` — Voyager `Screen` (or a `@Composable fun Screen.<X>Content()` extension called from
  another screen, e.g. from `HomeScreen`'s bottom-nav tabs) rendering UI from `state`.
- `<Feature>ScreenModel.kt` — a `data class <Feature>State`, a `sealed class <Feature>Intent`, a
  `sealed class <Feature>Effect`, and a `class <Feature>ScreenModel : ScreenModel` holding
  `MutableStateFlow<State>` + `MutableSharedFlow<Effect>` (one-shot events), with a single
  `onIntent(intent)` entry point and a private `reduce { copy(...) }` helper.
- `<Feature>Module.kt` — a Koin `val xModule = module { factory { XScreenModel(get(), get()) } }`,
  registered centrally in `PsychologyApplication` (Android) / `MainViewController` (iOS).

**`koinScreenModel<T>()`** (from `cafe.adriel.voyager.koin`) is an **extension function on `Screen`**, not
a free function. It only resolves when called either directly inside a `Screen.Content()` override, or
inside a `@Composable fun Screen.SomeContent()` extension. A plain top-level `@Composable fun SomeContent()`
that calls it will fail to compile with a misleading cascade of `Unresolved reference` errors on every
property of `state` (the whole `val state by screenModel.state.collectAsState()` line silently becomes an
error type) — fix by adding `Screen.` as the receiver, not by chasing the individual property errors.

Navigation is Voyager (`cafe.adriel.voyager:voyager-navigator`/`voyager-screenmodel`/`voyager-koin`).
`App.kt` picks the root screen (`OnboardingScreen` → `LoginScreen` → `HomeScreen`) based on
`AuthRepository.currentUser` and `AppPreferences.isOnboardingComplete()`.

## Dependency versions

Versions live in `gradle/libs.versions.toml`. Two upstream libraries in this project have published
inconsistent/incomplete releases before, so when bumping them, verify the new version actually resolves
rather than trusting the version number alone:

- **`dev.gitlive:firebase-*` (`firebase-gitlive`)** — GitLive occasionally tags `firebase-auth`/
  `firebase-firestore`/`firebase-storage`/`firebase-common` at a version whose shared base dependency
  `dev.gitlive:firebase-app` was never published (e.g. 2.6.0 exists for the leaf artifacts but not for
  `firebase-app`, which jumps 2.5.0 → 3.0.0-alpha01). This fails with
  `Could not find dev.gitlive:firebase-app:<version>` at dependency-resolution time.
- **`cafe.adriel.voyager` (`voyager`)** — `koinScreenModel` (vs. the deprecated `getScreenModel`) only
  exists from `1.1.0-alpha04` onward; this repo is pinned past that (`voyager` version tracks a
  `<kotlin>-<compose-multiplatform>`-suffixed release train, e.g. `2.2.21-1.10.3`).

`kotlinx.datetime.Clock`/`kotlinx.datetime.Instant` are deprecated typealiases for `kotlin.time.Clock`/
`kotlin.time.Instant` at the pinned `kotlinx-datetime` version — import from `kotlin.time.Clock`
(`kotlinx.datetime.Clock` no longer resolves at all, unlike `Instant` which still works with a warning).

AGP 9.2.1 warns on every Android library module that `org.jetbrains.kotlin.multiplatform` +
`com.android.library` is deprecated in favor of `com.android.kotlin.multiplatform.library` — not yet
migrated in this repo; currently a warning, not a build failure.

## CI/CD

- `.github/workflows/ci.yml` — builds `:composeApp:assembleDebug` on push/PR to `main`.
- `.github/workflows/distribute.yml` — builds `:composeApp:assembleRelease` and pushes to Firebase App
  Distribution on push to `main` (or manual dispatch). Required secrets are documented at the top of that
  file (`FIREBASE_APP_ID`, `CREDENTIAL_FILE_CONTENT`, `GOOGLE_SERVICES_JSON`, optional
  `FIREBASE_TESTER_GROUPS`).
- Firebase Auth's bot/abuse protection (reCAPTCHA/Play Integrity) is configured per-project in the Firebase
  console, not in code — a `RecaptchaAction(...) CONFIGURATION_NOT_FOUND` error on sign-in/sign-up means
  that protection needs enabling (and/or the signing certificate's SHA-1/SHA-256 fingerprints need to be
  registered) in the Firebase console for the app, not a code fix.

## App versioning

`VERSIONS.md` at the repo root is the single source of truth for the app's version — never hardcode
`versionCode`/`versionName` in `composeApp/build.gradle.kts`. Its format is exactly two lines per
entry (`<code> <title>` / `<description>`), newest entry at the top, one blank line between entries:

- **`versionCode`** and **`versionName`** are both read at build time (locally and in CI, identically)
  from the topmost entry — `<code>` (an integer that must equal the total number of entries in the
  file) becomes `versionCode`, `<title>` becomes `versionName`. The Gradle build fails fast if `<code>`
  doesn't match the entry count.
- Add a new entry at the top before opening a PR that should ship a new build — see the
  `release-version` skill. Bumping the version is a `VERSIONS.md` edit, never a Gradle or CI edit.
- The newest entry's one-line `<description>` is used verbatim as the Firebase App Distribution release
  notes in `distribute.yml` (overridable via the `release_notes` manual-dispatch input; `distribute.yml`
  also re-validates `<code>` against the entry count before building, failing fast on a bad bump).

## Master's Thesis (`documents/`) & Automated Normokontrol Validator

The `documents/` directory contains Ivan Moroz's Master's qualification thesis (`Кваліфікаційна робота магістра`, LNTU 2026, specialty `F2 «Інженерія програмного забезпечення»`, group `ІПЗм-21`) and the automated Python pipeline that generates and validates it.

### Key Files in `documents/`
- **`documents/2026 F2 магістр Мороз ІС.docx`** — The current, directly edited Master's thesis, as requested by the user on 2026-10-26. Treat this DOCX as the source of truth and preserve direct edits. The historical `generate_thesis.py` does not contain the reviewed corrections and now refuses to overwrite the document unless explicitly given `--overwrite-reviewed-document`. Do not regenerate the thesis as a routine editing step. The pre-review original is retained in `documents/backups/`.
- **`documents/Методичні_вказівки_до_кваліфікаційної_роботи_магістра_2026.pdf`** — Official 2026 LNTU methodical guidelines (`ДСТУ 3008:2015` / `ДСТУ 8302:2015`).
- **`documents/Програма_Переддипломна_практика_іпз_магістр_2026.pdf`** — Pre-diploma internship program.
- **`documents/121_2025_ІПЗмз21_Бик ВМ.(ПЗ).docx`**, **`2025 121 магістр Шмаровоз СВ.docx`**, **`2025 121 магістр Тимчук ВВ.docx`** — Reference examples of 2025 Master's theses from the same department.
- **`documents/scripts/build_thesis.py`** — Low-level `python-docx` formatting helpers enforcing `ДСТУ 3008:2015`:
  - `normalize_ua(text)` automatically converts straight ASCII apostrophes `'` inside words to typographical `’` (`U+2019`) and inserts non-breaking spaces (`\u00A0`) between surnames and initials (e.g., `Мороз І. С.`, `Андрущак І. Є.`).
  - `heading1`, `heading2`, `heading3`, `heading_plain`, `appendix_heading` set `w:outlineLvl` (`0` and `1`) so Word's `TOC \o "1-2"` updates automatically.
  - `formula`, `figure`, `listing`, `simple_table`, `bullet_list`, `lettered_list` enforce exact margins, indentations, and caption rules.
- **`documents/scripts/generate_thesis.py`** — Full content generator for `documents/2026 F2 магістр Мороз ІС.docx` (~65 pages, >10,200 words, 19 figures, 13 numbered tables, 9 code listings, 8 numbered formulas, 23 references, 3 appendices `Додаток А, Б, В`).
- **`documents/scripts/make_diagrams.py`** — Matplotlib generator for the 6 architectural and experimental PNG diagrams in `documents/screenshots/` (`diagram_architecture.png`, `diagram_mvi.png`, `diagram_firestore.png`, `diagram_sequence.png`, `diagram_startup.png`, `diagram_memory.png`).
- **`documents/scripts/validate_thesis.py`** — Automated Normokontrol & Smart Validator checking 23 rule groups (`R01`–`R20` + `S01`–`S05`). Exits with code `0` only if all 23 groups pass.

### Historical Generation and Current Validation
The generation commands below describe the old workflow; they are not the workflow for editing the reviewed thesis. Use direct DOCX edits, update the contents, render and inspect the result, and run the validator. The validator's passing status does not establish research validity or current pagination.
Requires Python 3 with `python-docx` and `matplotlib` installed:

```bash
# 1. (Optional) Regenerate architecture & benchmark diagrams in documents/screenshots/
python3 documents/scripts/make_diagrams.py

# 2. Regenerate documents/2026 F2 магістр Мороз ІС.docx
python3 documents/scripts/generate_thesis.py

# 3. Run the 24-rule Normokontrol + Smart validator (must pass 24/24)
python3 documents/scripts/validate_thesis.py
```

### Summary of Enforced Rules in `validate_thesis.py` (Must Not Be Broken)
1. **Standard Normokontrol Rules (`R01`–`R20`):**
   - `R01`: File name `2026 F2 магістр Мороз ІС.docx`; zero mixed Cyrillic/Latin homoglyphs inside words (anti-plagiarism requirement, p. 11).
   - `R02`: Exact order of 12 mandatory structural sections (`ТИТУЛЬНИЙ АРКУШ` → `ЗАВДАННЯ` → `АНОТАЦІЯ` → `ABSTRACT` → `ЗМІСТ` → `ВСТУП` → `РОЗДІЛ 1` → `РОЗДІЛ 2` → `РОЗДІЛ 3` → `ВИСНОВКИ` → `СПИСОК ВИКОРИСТАНИХ ДЖЕРЕЛ` → `ДОДАТКИ`).
   - `R03–R05`: All mandatory fields on Title Page (group `ІПЗм-21`, specialty `F2 «Інженерія програмного забезпечення»`, single-spaced `14 pt` so Title Page height is `≤ 680 pt` and fits strictly on 1 A4 page), `ЗАВДАННЯ` (item 5 graphic counts must equal actual counts in body: `19 рисунків, 13 таблиць, 9 лістингів`), `АНОТАЦІЯ` and `ABSTRACT`.
   - `R06`: Auto-updating Word `TOC \o "1-2"` field + `w:outlineLvl` markers.
   - `R07`: All 10 mandatory `ВСТУП` rubrics; *Мета дослідження* must not start with `"Дослідження..."` or `"Вивчення..."` (p. 13); *Наукова новизна* must state degree of novelty (*удосконалено / дістав подальшого розвитку*).
   - `R08–R09`: Subsections `1.1–1.3`, `2.1–2.2`, `3.1–3.2`, introductory bridge paragraph after each `РОЗДІЛ X` heading, `Висновки до розділу X`, and full general `ВИСНОВКИ`.
   - `R10–R13`: A4 (`210×297 mm`), margins `left 30 mm, right 10 mm, top 20 mm, bottom 20 mm`, header/footer `10 mm`, page number in top-right header (`12 pt`, no period, suppressed on title page via `different_first_page_header_footer`), Times New Roman `14 pt`, `1.5` line spacing, `1.25 cm` first-line indent, typographical apostrophe `’`.
   - `R14–R20`: Figures (`Рисунок X.Y – Назва` centered below, with `Джерело: ...`), Tables (`Таблиця X.Y – Назва` above with `1.25 cm` indent, `12 pt` single-spaced cells), Listings (`Лістинг X.Y – Назва` centered above, `Consolas 12 pt` between horizontal borders, `Кінець лістингу X.Y` centered below), Formulas (centered with right-aligned `(X.Y)` tab stop, followed by `де ` without colon), Bibliography (`ДСТУ 8302:2015`, 100% cited), Appendices (`ДОДАТКИ` title page + `Додаток А, Б, В` sentence-case).
2. **Smart Validation Rules (`S01`–`S06`):**
   - `S01`: Strict ascending first-appearance order `[1..23]` of citations in text/tables, semantic keyword match between each cited reference and its citing paragraph, valid `https://` URL/DOI + `(дата звернення: ...)`.
   - `S02`: Gap-free sequential numbering of all figures, tables, listings, and formulas, plus callout proximity (referenced immediately before placement).
   - `S03`: Zero double spaces, zero spaces before punctuation, zero `" - "` space-hyphen-space in prose (use `" – "` en-dash in prose or `" − "` minus in math), zero em-dash `"—"` in prose, balanced `«...»` quotes with no inner spaces, zero straight `"` quotes in prose, zero Russian characters (`ы, э, ъ, ё`), non-breaking spaces `\u00A0` in all surname+initials.
   - `S04`: List punctuation (introductory paragraph ends with `:`, list items start with lowercase letter, non-final items end with `;`, final item ends with `.`).
   - `S05`: 100% (`113/113`) of the `.kt` files/classes in the repository are covered in the thesis text/tables; zero phantom `.kt` files; main-body listings `≤ 35` lines.
   - `S06`: All main-body paragraphs have `space_before = 0 pt, space_after = 0 pt`; explicit single empty paragraphs (`""`) separate headings, figures, tables, listings, and formulas per pp. 19–23; zero consecutive blank paragraphs in the main body; zero bold/italic/underline runs in ordinary prose (p. 19).

### Recent Kotlin Codebase Fixes (Already Applied & Reflected in Thesis Chapter 3)
- `shared/feature/home/src/commonMain/kotlin/com/morozione/psychologyhelper/feature/home/BreathingExerciseScreen.kt`: Added `BreathingStep` and `BreathingExerciseScreenModel.configure(title)` so `"Box Breathing"` runs the `4-4-4-4s` cycle (`boxBreathingSteps`) and `"4-7-8 Breathing"` runs the `4-7-8s` cycle (`default478Steps`).
- Added `.catch { e -> reduce { copy(isLoading = false, error = e.message) } }` error handling to Firestore `Flow` streams in `HomeScreenModel.kt`, `InsightsScreenModel.kt` (plus local fallback insight text when Gemini API fails), `JournalScreenModel.kt`, `ChatScreenModel.kt`, and `ProfileScreenModel.kt`.

