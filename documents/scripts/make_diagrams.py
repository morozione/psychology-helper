# -*- coding: utf-8 -*-
"""Generates diagram PNGs for the thesis: layered architecture, Firestore schema, prompt sequence."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties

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
        "core/ui – спільні компоненти, тема",
        BOX_UI, fontsize=11.5, weight="bold")

    arrow(ax, (5, 7.6), (5, 6.5))

    box(ax, (0.5, 5.0), 9, 1.5,
        "Domain-шар  (core/domain)\nсутності · інтерфейси репозиторіїв · use-case'и\n"
        "без залежностей від інших шарів",
        BOX_DOMAIN, fontsize=11.5, weight="bold")

    arrow(ax, (3, 5.0), (3, 3.9))
    ax.text(3.15, 4.45, "реалізує", fontsize=9.5, color=INK, style="italic")
    arrow(ax, (5, 3.9), (5, 5.0))
    ax.text(5.15, 4.45, "викликає", fontsize=9.5, color=INK, style="italic")

    box(ax, (0.5, 2.4), 9, 1.5,
        "Data-шар  (core/data)\nAuthRepositoryImpl · MoodRepositoryImpl · JournalRepositoryImpl · "
        "ChatRepositoryImpl\nDTO ↔ доменна модель · Koin dataModule",
        BOX_DATA, fontsize=11.2, weight="bold")

    arrow(ax, (2.6, 2.4), (2.0, 1.3))
    arrow(ax, (7.4, 2.4), (8.0, 1.3))

    box(ax, (0.3, 0.3), 4.2, 1.0, "Firebase\nAuth · Firestore · Storage", BOX_EXT, fontsize=10.5)
    box(ax, (5.5, 0.3), 4.2, 1.0, "Gemini API\nREST generateContent", BOX_EXT, fontsize=10.5)

    fig.tight_layout()
    out = os.path.join(OUT_DIR, "diagram_architecture.png")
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
        (7.65, "(профіль зберігається\nу самому документі\nusers/{uid})", BOX_EXT),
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


if __name__ == "__main__":
    diagram_architecture()
    diagram_firestore()
    diagram_sequence()
