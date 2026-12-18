# -*- coding: utf-8 -*-
"""Generates diagram PNGs for the thesis:
- diagram_architecture.png (Layered KMP architecture)
- diagram_mvi.png (Unidirectional MVI data flow)
- diagram_firestore.png (Firestore collections schema)
- diagram_sequence.png (Context-aware prompt sequence)
- diagram_startup.png (Cold start experimental measurements chart)
- diagram_memory.png (Memory consumption PSS / Private Dirty breakdown chart)
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(os.path.dirname(HERE), "screenshots")

INK = "#1f2a24"
LINE = "#3c4a41"
BOX_UI = "#dfeee4"
BOX_DOMAIN = "#cfe3d6"
BOX_DATA = "#bcd6c6"
BOX_EXT = "#f3ead9"
WHITE = "#ffffff"

plt.rcParams["font.family"] = "DejaVu Sans"


def box(ax, xy, w, h, text, fc, fontsize=13, weight="normal", ec=LINE, lw=1.4, text_color=INK):
    x, y = xy
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=lw, edgecolor=ec, facecolor=fc
    )
    ax.add_patch(patch)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fontsize, color=text_color, weight=weight, linespacing=1.4)
    return patch


def arrow(ax, p1, p2, style="-|>", color=LINE, lw=1.6, connectionstyle="arc3,rad=0.0", ls="-"):
    a = FancyArrowPatch(p1, p2, arrowstyle=style, mutation_scale=16,
                        color=color, linewidth=lw, connectionstyle=connectionstyle, linestyle=ls)
    ax.add_patch(a)


# ============================================================================
# Diagram 1: Layered architecture
# ============================================================================
def diagram_architecture():
    fig, ax = plt.subplots(figsize=(9.5, 6.4), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0.1, 9.5)
    ax.axis("off")

    box(ax, (0.5, 7.6), 9, 1.8,
        "UI-шар  (Compose Multiplatform, MVI: Screen + ScreenModel)\n"
        "feature/auth · feature/home · feature/mood · feature/journal · feature/chat · feature/profile\n"
        "core/ui – спільні компоненти, тема оформлення, expect/actual утиліти UI",
        BOX_UI, fontsize=11.2, weight="bold")

    arrow(ax, (5, 7.6), (5, 6.5))

    box(ax, (0.5, 5.0), 9, 1.5,
        "Domain-шар  (core/domain)\nсутнісні моделі · інтерфейси репозиторіїв · сценарії використання (Use Cases)\n"
        "чистий Kotlin без залежностей від фреймворків та інших шарів",
        BOX_DOMAIN, fontsize=11.2, weight="bold")

    arrow(ax, (3, 5.0), (3, 3.9))
    ax.text(3.15, 4.45, "реалізує", fontsize=9.5, color=INK, style="italic")
    arrow(ax, (5, 3.9), (5, 5.0))
    ax.text(5.15, 4.45, "викликає", fontsize=9.5, color=INK, style="italic")

    box(ax, (0.5, 2.4), 9, 1.5,
        "Data-шар  (core/data)\nAuthRepositoryImpl · MoodRepositoryImpl · JournalRepositoryImpl · "
        "ChatRepositoryImpl · UserRepositoryImpl\nDTO ↔ доменна модель · GeminiService · Koin dataModule",
        BOX_DATA, fontsize=10.8, weight="bold")

    arrow(ax, (2.6, 2.4), (2.0, 1.3))
    arrow(ax, (7.4, 2.4), (8.0, 1.3))

    box(ax, (0.3, 0.3), 4.2, 1.0, "Firebase (GitLive KMP SDK)\nAuth · Cloud Firestore · Cloud Storage", BOX_EXT, fontsize=10.2)
    box(ax, (5.5, 0.3), 4.2, 1.0, "Google Gemini API (Ktor)\nREST generateContent (gemini-flash)", BOX_EXT, fontsize=10.2)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_architecture.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


# ============================================================================
# Diagram 1b: MVI Unidirectional Data Flow
# ============================================================================
def diagram_mvi():
    fig, ax = plt.subplots(figsize=(9.2, 4.4), dpi=220)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5.0)
    ax.axis("off")

    box(ax, (0.4, 1.7), 2.5, 1.7,
        "Compose UI\n(Voyager Screen)\n\nВідображення стану\nта перехоплення подій",
        BOX_UI, fontsize=10.5, weight="bold")

    box(ax, (3.75, 1.7), 2.7, 1.7,
        "ScreenModel\n(MVI Container)\n\nonIntent(intent)\nreduce { copy(...) }",
        BOX_DOMAIN, fontsize=10.5, weight="bold")

    box(ax, (7.2, 1.7), 2.4, 1.7,
        "Domain Use Cases &\nRepositories\n\nАсинхронні потоки\nFlow / suspend Result",
        BOX_DATA, fontsize=10.2, weight="bold")

    # Intent arrow (top)
    arrow(ax, (2.0, 3.4), (4.6, 3.4), connectionstyle="arc3,rad=-0.28")
    ax.text(3.3, 4.15, "1. Намір (Sealed Intent)", ha="center", va="center",
            fontsize=9.8, weight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.25", fc=BOX_EXT, ec=LINE, lw=1.0))

    # UseCase call arrow
    arrow(ax, (6.45, 2.85), (7.2, 2.85))
    ax.text(6.82, 3.12, "2. Виклик", ha="center", fontsize=9.0, style="italic", color=INK)

    # Result return arrow
    arrow(ax, (7.2, 2.2), (6.45, 2.2), ls=(0, (4, 3)))
    ax.text(6.82, 1.88, "3. Дані / Flow", ha="center", fontsize=9.0, style="italic", color=INK)

    # State / Effect arrow (bottom)
    arrow(ax, (4.6, 1.7), (2.0, 1.7), connectionstyle="arc3,rad=-0.28")
    ax.text(3.3, 0.85, "4. Стан StateFlow<State> та одноразові ефекти SharedFlow<Effect>",
            ha="center", va="center", fontsize=9.5, weight="bold", color=INK,
            bbox=dict(boxstyle="round,pad=0.25", fc=BOX_UI, ec=LINE, lw=1.0))

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_mvi.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


# ============================================================================
# Diagram 2: Firestore schema
# ============================================================================
def diagram_firestore():
    fig, ax = plt.subplots(figsize=(9.6, 4.2), dpi=220)
    ax.set_xlim(0, 10.3)
    ax.set_ylim(0, 5.95)
    ax.axis("off")

    box(ax, (3.45, 4.5), 3.4, 1.3, "users/{uid}\nid · email · displayName\nphotoUrl", BOX_DOMAIN,
        fontsize=10.5, weight="bold")

    children = [
        (0.15, "moods\nid · userId\nmood · note\ntimestamp", BOX_DATA),
        (2.65, "journal\nid · userId\ntitle · content\ntimestamp", BOX_DATA),
        (5.15, "chat\nid · content\nisFromUser\ntimestamp", BOX_DATA),
        (7.65, "Storage: profile.jpg\nusers/{uid}/profile.jpg\n(JPEG ≤1024px, q=0.75)", BOX_EXT),
    ]
    for x, label, fc in children:
        box(ax, (x, 2.0), 2.3, 1.8, label, fc, fontsize=9.3)
        arrow(ax, (5.15, 4.5), (x + 1.15, 3.8), connectionstyle="arc3,rad=0.15")

    ax.text(5.15, 1.0,
            "Кожна підколекція вкладена під документ користувача → природна ізоляція даних\n"
            "на рівні структури бази; правила безпеки: доступ лише при request.auth.uid == uid",
            ha="center", va="center", fontsize=9.6, color=INK,
            bbox=dict(boxstyle="round,pad=0.4", fc=BOX_UI, ec=LINE, linewidth=1.1))

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_firestore.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


# ============================================================================
# Diagram 3: Sequence — mood-aware prompt
# ============================================================================
def diagram_sequence():
    fig, ax = plt.subplots(figsize=(9.8, 6.2), dpi=220)
    ax.set_xlim(0, 12)
    ax.set_ylim(0.3, 10)
    ax.axis("off")

    actors = [
        (1.0, "User /\nChatScreen"),
        (3.8, "ChatScreenModel"),
        (6.6, "ChatRepositoryImpl"),
        (9.0, "MoodRepository\n(Firestore)"),
        (11.2, "GeminiService\n→ Gemini API"),
    ]
    top = 9.3
    bottom = 0.6
    for x, label in actors:
        box(ax, (x - 0.8, top), 1.6, 0.65, label, BOX_UI, fontsize=8.7, weight="bold")
        ax.plot([x, x], [top, bottom], color="#9fb3a7", linewidth=1.1, linestyle=(0, (4, 3)))

    def msg(y, x1, x2, text, dashed=False):
        arrow(ax, (x1, y), (x2, y), lw=1.3, ls=(0, (4, 3)) if dashed else "-")
        xm = (x1 + x2) / 2
        ax.text(xm, y + 0.16, text, ha="center", va="bottom", fontsize=8.3, color=INK)

    msg(8.4, 1.0, 3.8, "onIntent(SendMessage)")
    msg(7.6, 3.8, 6.6, "sendMessage(userId, text, history)")
    msg(6.8, 6.6, 9.0, "getMoodEntries(userId).first().take(5)")
    msg(6.0, 9.0, 6.6, "останні 5 записів настрою", dashed=True)
    ax.text(6.6, 5.4, "форматування у рядок контексту\n(getMoodContext)", ha="center", fontsize=8.3,
            style="italic", color=INK,
            bbox=dict(boxstyle="round,pad=0.3", fc=BOX_UI, ec="none"))
    msg(4.3, 6.6, 11.2, "sendMessage(history, systemPrompt + контекст настрою)")
    msg(3.5, 11.2, 6.6, "текст відповіді асистента", dashed=True)
    msg(2.7, 6.6, 3.8, "Result<ChatMessage>", dashed=True)
    msg(1.9, 3.8, 1.0, "оновлення стану, ScrollToBottom", dashed=True)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_sequence.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


# ============================================================================
# Diagram 4: Cold Start Time Chart (Section 3.2)
# ============================================================================
def diagram_startup():
    fig, ax = plt.subplots(figsize=(8.2, 4.2), dpi=220)
    runs = ["Запуск 1", "Запуск 2\n(викид)", "Запуск 3", "Запуск 4", "Запуск 5"]
    times = [3752, 8431, 3329, 3936, 3608]
    colors = ["#4a8c6f", "#d9825b", "#4a8c6f", "#4a8c6f", "#4a8c6f"]

    bars = ax.bar(runs, times, color=colors, edgecolor=LINE, linewidth=1.1, width=0.52)
    ax.axhline(3752, color="#1f4e5f", linestyle="--", linewidth=1.5, label="Медіана (3752 мс)")
    ax.axhline(3656, color="#2e6b4e", linestyle=":", linewidth=1.5, label="Середнє без викиду (3656 мс)")
    ax.axhline(4611, color="#8c4a4a", linestyle="-.", linewidth=1.3, label="Загальне середнє (4611 мс)")

    for bar, t in zip(bars, times):
        ax.text(bar.get_x() + bar.get_width() / 2, t + 180, f"{t} мс",
                ha="center", va="bottom", fontsize=9.5, weight="bold", color=INK)

    ax.set_ylabel("Час холодного старту TotalTime, мс", fontsize=10.5, color=INK)
    ax.set_ylim(0, 9600)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper right", fontsize=9.0, framealpha=0.95)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_startup.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


# ============================================================================
# Diagram 5: Memory Footprint Breakdown Chart (Section 3.2)
# ============================================================================
def diagram_memory():
    fig, ax = plt.subplots(figsize=(8.4, 4.3), dpi=220)
    categories = [
        "Код (.dex/.oat/\n.so/.apk mmap)",
        "Native Heap",
        "Інше (Graphics/\nStack/System)",
        "Dalvik Other",
        "Dalvik Heap\n(Kotlin/Compose)"
    ]
    pss = [72.30, 17.48, 17.44, 9.37, 8.02]
    priv = [0.40, 17.41, 8.03, 8.70, 7.60]

    x = range(len(categories))
    w = 0.36
    b1 = ax.bar([i - w / 2 for i in x], pss, width=w, label="PSS (Proportional Set Size), МБ",
                color="#4a8c6f", edgecolor=LINE, linewidth=1.0)
    b2 = ax.bar([i + w / 2 for i in x], priv, width=w, label="Private Dirty, МБ",
                color="#9bc4b0", edgecolor=LINE, linewidth=1.0)

    for bar in b1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}",
                ha="center", va="bottom", fontsize=8.8, color=INK, weight="bold")
    for bar in b2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}",
                ha="center", va="bottom", fontsize=8.8, color=INK)

    ax.set_xticks(list(x))
    ax.set_xticklabels(categories, fontsize=9.2)
    ax.set_ylabel("Обсяг оперативної пам’яті, МБ", fontsize=10.5, color=INK)
    ax.set_ylim(0, 84)
    ax.grid(axis="y", linestyle="--", alpha=0.4)
    ax.legend(loc="upper right", fontsize=9.5, framealpha=0.95)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_memory.png")
    fig.savefig(out, facecolor=WHITE)
    plt.close(fig)
    print("saved", out)


if __name__ == "__main__":
    diagram_architecture()
    diagram_mvi()
    diagram_firestore()
    diagram_sequence()
    diagram_startup()
    diagram_memory()
