# -*- coding: utf-8 -*-
"""Biểu đồ phiên bản 2 — tiết chế màu, bỏ chartjunk, đồng bộ với slide học thuật."""
import os
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.unicode_minus": False,
    "axes.edgecolor": "#DCD6CB",
    "axes.labelcolor": "#6F6B66",
    "xtick.color": "#6F6B66",
    "ytick.color": "#6F6B66",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.color": "#EDE9E2",
    "grid.linewidth": 0.8,
    "grid.linestyle": "-",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
})

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT, exist_ok=True)

INK = "#1A1A1A"
MUTED = "#6F6B66"
SAND = "#D8D1C5"
PAPER = "#F7F4EF"
ACCENT = "#A6492E"
NAVY = "#1F3A5F"
GRID = "#EDE9E2"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def clean(ax, xgrid=False):
    ax.spines["left"].set_color("#DCD6CB")
    ax.spines["bottom"].set_color("#DCD6CB")
    ax.grid(False)
    ax.grid(True, axis="x" if xgrid else "y")
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


# ------------------------------------------------------------------ kiến trúc
def fig_architecture():
    fig, ax = plt.subplots(figsize=(15, 8.0))
    ax.set_xlim(0, 100); ax.set_ylim(3, 87); ax.axis("off")

    def box(x, y, w, h, title, sub="", ec="#D9D3C8", lw=1.0, ts=11.0, ss=8.6, tc=INK):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.9",
                                    fc="white", ec=ec, lw=lw, zorder=2))
        ax.text(x + w / 2, y + h / 2 + (h * 0.14 if sub else 0), title, ha="center", va="center",
                fontsize=ts, fontweight="bold", color=tc, zorder=3)
        if sub:
            ax.text(x + w / 2, y + h / 2 - h * 0.20, sub, ha="center", va="center",
                    fontsize=ss, color=MUTED, zorder=3, linespacing=1.45)

    def arrow(x1, y1, x2, y2, color="#B9B2A6", lw=1.1, ls="-"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11,
                                     color=color, lw=lw, linestyle=ls, zorder=1))

    # hàng 1 — dữ liệu
    box(2, 68, 18, 16, "Mô tả tự nhiên", "raw_nl")
    box(24, 68, 20, 16, "Canonicalize", "clean_nl · stdz_intent\nclean_code · slot map",
        ec=ACCENT, lw=1.4)
    box(48, 68, 20, 16, "Cặp huấn luyện", "temp_nl + slot_map\ntarget: temp_code")
    box(72, 68, 21, 16, "Mã sinh ra", "temp_code → raw_code\n(decanonicalize)")
    for x in (20.6, 44.6, 68.6):
        arrow(x, 76, x + 3.0, 76)

    # hàng 2 — mô hình
    box(2, 38, 23, 21, "Hai encoder CodeBERT",
        "raw_nl → H_raw\n(temp_nl, temp_code) → H_canon", ec=NAVY, lw=1.3)
    box(28, 38, 22, 21, "Semantic attention",
        "hidden_states 1..12\ncủa encoder canonical", ec=NAVY, lw=1.3)
    box(53, 38, 20, 21, "Fusion", "concat | diff | product", ec=NAVY, lw=1.3)
    box(76, 38, 21, 21, "Residual + Decoder",
        "raw + fused → cross-attn\nsinh temp_code", ec=NAVY, lw=1.3)
    for x in (25.6, 50.6, 73.6):
        arrow(x, 48.5, x + 1.9, 48.5, color=NAVY)
    arrow(11.5, 67.2, 11.5, 59.8)
    arrow(34, 67.2, 37, 59.8)

    # hàng 3 — suy luận
    ax.text(2, 31.2, "Suy luận", fontsize=10, fontweight="bold", color=INK)
    ax.plot([2, 96.5], [28.6, 28.6], color=GRID, lw=1.0)
    box(2, 9, 20, 14, "raw_nl", "mô tả người dùng")
    box(26, 9, 22, 14, "Encoder + beam", "beam 2..10")
    box(52, 9, 18, 14, "temp_code", "mã canonical")
    box(74, 9, 18, 14, "raw_code", "mã chạy được", ec=ACCENT, tc=ACCENT)
    for x in (22.6, 48.6, 70.6):
        arrow(x, 16, x + 2.9, 16)
    arrow(88, 28.4, 88, 23.6, ls="--")

    save(fig, "fig_architecture.png")


# ------------------------------------------------------------------ RQ1
def fig_rq1():
    models = ["Seq2Seq", "Transformer", "CodeBERT", "CodeGPT", "CodeGPT*", "DualSC", "ExploitGen", "Self"]
    asm = {"BLEU-4": [33.03, 69.74, 81.70, 46.64, 22.67, 75.70, 91.65, 85.96],
           "ROUGE-W": [56.24, 59.43, 67.35, 66.51, 68.61, 64.70, 74.25, 70.54],
           "EM": [32.13, 38.03, 51.80, 48.20, 61.31, 50.16, 66.89, 55.08]}
    py = {"BLEU-4": [41.10, 57.77, 73.43, 53.72, 68.24, 63.82, 78.44, 73.45],
          "ROUGE-W": [60.13, 63.11, 72.79, 67.19, 71.52, 67.16, 75.68, 70.69],
          "EM": [37.33, 41.07, 59.47, 48.80, 62.67, 53.87, 70.93, 54.67]}
    colors = {"BLEU-4": SAND, "ROUGE-W": NAVY, "EM": ACCENT}
    x = np.arange(len(models)); w = 0.26
    fig, axes = plt.subplots(2, 1, figsize=(13.2, 8.4))
    for ax, data, title in zip(axes, [asm, py], ["Assembly (N = 305)", "Python (N = 375)"]):
        for k, (m, vals) in enumerate(data.items()):
            bars = ax.bar(x + (k - 1) * w, vals, w, label=m, color=colors[m], edgecolor="none")
            if m == "BLEU-4":
                for b, v in zip(bars, vals):
                    ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v:.0f}", ha="center",
                            va="bottom", fontsize=7.2, color=MUTED)
        ax.set_xticks(x); ax.set_xticklabels(models, fontsize=9.5)
        ax.set_ylim(0, 104); ax.set_ylabel("Điểm (%)", fontsize=9.5)
        ax.text(0, 1.03, title, transform=ax.transAxes, fontsize=11, color=INK, fontweight="bold")
        ax.legend(ncol=3, loc="upper left", fontsize=8.6, frameon=False, bbox_to_anchor=(0, 1.0))
        clean(ax)
    fig.tight_layout(h_pad=1.6)
    save(fig, "fig_rq1_metrics.png")


# ------------------------------------------------------------------ lỗi
def fig_error():
    asm_cats = ["Thiếu token", "Thừa token", "Sai thanh ghi", "Sai lệnh nhảy", "Sai hằng số", "Thừa lệnh nhảy"]
    asm_n = [38, 31, 26, 13, 5, 4]; asm_p = [27.9, 22.8, 19.1, 9.6, 3.7, 2.9]
    py_cats = ["Sai literal", "Sai định danh", "Thiếu token", "Thừa token", "Sai điều khiển"]
    py_n = [78, 72, 37, 21, 2]; py_p = [46.4, 42.9, 22.0, 12.5, 1.2]
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.2))
    for ax, cats, ns, ps, title, color in [
        (axes[0], asm_cats, asm_n, asm_p, "Assembly — 136/305 mẫu sai", NAVY),
        (axes[1], py_cats, py_n, py_p, "Python — 168/375 mẫu sai", ACCENT),
    ]:
        y = np.arange(len(cats))[::-1]
        bars = ax.barh(y, ps, color=color, height=0.55, edgecolor="none")
        for b, n, p in zip(bars, ns, ps):
            ax.text(b.get_width() + 1.2, b.get_y() + b.get_height() / 2, f"{n}  ({p:.1f}%)",
                    va="center", fontsize=9, color=MUTED)
        ax.set_yticks(y); ax.set_yticklabels(cats, fontsize=9.6, color=INK)
        ax.set_xlim(0, 58); ax.set_xlabel("% trên số mẫu sai", fontsize=9)
        ax.text(0, 1.04, title, transform=ax.transAxes, fontsize=11, color=INK, fontweight="bold")
        clean(ax, xgrid=True)
    fig.tight_layout(w_pad=3.0)
    save(fig, "fig_error_analysis.png")


# ------------------------------------------------------------------ CVE
def fig_cve_stats():
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.0))
    data = [
        ("Theo năm CVE-ID", ["2024", "2025", "2026"], [5, 10, 15], SAND),
        ("Theo loại exploit", ["webapps", "remote", "hardware", "dos"], [22, 5, 2, 1], NAVY),
        ("Theo nền tảng", ["multiple", "php", "hardware", "python", "windows", "ts"],
         [20, 5, 2, 1, 1, 1], NAVY),
    ]
    for ax, (title, labels, vals, base) in zip(axes, data):
        cols = [base] * len(vals)
        cols[int(np.argmax(vals))] = ACCENT
        bars = ax.bar(labels, vals, color=cols, edgecolor="none", width=0.6)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.35, str(v), ha="center", fontsize=9.5,
                    color=MUTED)
        ax.text(0, 1.05, title, transform=ax.transAxes, fontsize=10.5, color=INK, fontweight="bold")
        ax.set_ylim(0, max(vals) * 1.25)
        ax.tick_params(axis="x", labelsize=8.6)
        clean(ax)
    fig.tight_layout(w_pad=3.0)
    save(fig, "fig_cve_stats.png")


# ------------------------------------------------------------------ domain shift
def fig_domain():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 4.8))
    labels = ["Train\n14.790", "Test\n375", "CVE mới\n30"]
    x = np.arange(3)
    code_tok = [12, 11, 512]
    bars = ax1.bar(x, code_tok, width=0.5, color=[SAND, SAND, ACCENT], edgecolor="none")
    for b, v in zip(bars, code_tok):
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.12, f"{v}", ha="center", fontsize=10,
                 color=MUTED)
    ax1.axhline(64, color=ACCENT, lw=1.0, ls=(0, (4, 3)))
    ax1.text(2.45, 68, "giới hạn 64 token", color=ACCENT, fontsize=8.6, ha="right")
    ax1.set_yscale("log"); ax1.set_ylim(5, 1500)
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=9)
    ax1.set_ylabel("Token mã (trung vị, log)", fontsize=9)
    ax1.text(0, 1.04, "Độ dài mã", transform=ax1.transAxes, fontsize=10.5, color=INK,
             fontweight="bold")
    clean(ax1)

    pct = [1.0, 3.5, 100.0]
    bars = ax2.bar(x, pct, width=0.5, color=[SAND, SAND, ACCENT], edgecolor="none")
    for b, v in zip(bars, pct):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.5, f"{v:.1f}%", ha="center", fontsize=10,
                 color=MUTED)
    ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=9)
    ax2.set_ylim(0, 118); ax2.set_ylabel("% mẫu vượt 64 token", fontsize=9)
    ax2.text(0, 1.04, "Tỷ lệ vượt giới hạn", transform=ax2.transAxes, fontsize=10.5, color=INK,
             fontweight="bold")
    clean(ax2)
    fig.tight_layout(w_pad=2.6)
    save(fig, "fig_domain_shift.png")


# ------------------------------------------------------------------ LLM
def fig_llm():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, 4.8),
                                   gridspec_kw={"width_ratios": [1, 1.55]})
    # trái: CVE — gần như 0, chỉ còn syntax-valid để so
    labels = ["ExploitGen", "DeepSeek"]
    vals = [40.0, 100.0]
    bars = ax1.bar(labels, vals, width=0.45, color=[SAND, ACCENT], edgecolor="none")
    for b, v in zip(bars, vals):
        ax1.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.1f}%", ha="center", fontsize=10,
                 color=MUTED)
    ax1.set_ylim(0, 100); ax1.set_ylabel("Syntax-valid (%)", fontsize=9)
    ax1.text(0, 1.04, "CVE 2024–2026 (N = 30)", transform=ax1.transAxes, fontsize=10.5,
             color=INK, fontweight="bold")
    ax1.text(0.02, 0.78, "BLEU-4: 0,00 → 1,04\nROUGE-W: 0,11 → 1,85\nEM: 0 → 0",
             transform=ax1.transAxes, fontsize=9, color=MUTED, linespacing=1.6)
    clean(ax1)

    # phải: Python-50
    metrics = ["BLEU-4", "ROUGE-W", "EM"]
    eg = [72.87, 66.29, 36.00]; ds = [59.23, 70.44, 58.00]
    x = np.arange(3); w = 0.3
    ax2.bar(x - w / 2, eg, w, label="ExploitGen (self)", color=SAND, edgecolor="none")
    b2 = ax2.bar(x + w / 2, ds, w, label="DeepSeek V4.1 Flash", color=ACCENT, edgecolor="none")
    for i, v in enumerate(ds):
        ax2.text(i + w / 2, v + 1.2, f"{v:.1f}", ha="center", fontsize=9, color=MUTED)
    for i, v in enumerate(eg):
        ax2.text(i - w / 2, v + 1.2, f"{v:.1f}", ha="center", fontsize=9, color=MUTED)
    ax2.set_xticks(x); ax2.set_xticklabels(metrics, fontsize=10)
    ax2.set_ylim(0, 100); ax2.set_ylabel("Điểm (%)", fontsize=9)
    ax2.text(0, 1.04, "Python test — 50 mẫu (seed 42)", transform=ax2.transAxes, fontsize=10.5,
             color=INK, fontweight="bold")
    ax2.legend(ncol=2, loc="upper left", fontsize=8.8, frameon=False)
    ax2.text(0.98, 0.72, "Syntax-valid\n76,0% → 80,0%", transform=ax2.transAxes, fontsize=8.8,
             color=MUTED, ha="right", linespacing=1.6)
    # (giá trị cập nhật: BLEU 72,87/59,23; ROUGE-W 66,29/70,44; EM 36,00/58,00)
    clean(ax2)
    fig.tight_layout(w_pad=2.6)
    save(fig, "fig_llm_benchmark.png")


# ------------------------------------------------------------------ RQ2
def fig_rq2():
    path = os.path.join(os.path.dirname(OUT), "..", "ExploitGen", "result", "rq2_syntax.csv")
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    models = ["Seq2Seq", "Transformer", "CodeBERT", "CodeGPT", "CodeGPT_Adapted",
              "DualSC", "ExploitGen", "ExploitGen (self)", "Reference (raw_code)"]
    labels = ["Seq2Seq", "Transformer", "CodeBERT", "CodeGPT", "CodeGPT_Adapted", "DualSC",
              "ExploitGen", "ExploitGen (self)", "Reference"]
    fig, axes = plt.subplots(1, 2, figsize=(13.2, 5.4), sharey=True)
    y = np.arange(len(models))
    h = 0.36
    for ax, lang, title in zip(axes, ["python", "assembly"],
                               ["Python (N = 375)", "Assembly (N = 305)"]):
        sub = {r["Model"]: r for r in rows if r["Language"] == lang}
        tol = [float(sub[m]["RatePct"]) for m in models]
        strict = [float(sub[m]["StrictPct"]) for m in models]
        colors = [ACCENT if m == "ExploitGen (self)" else NAVY for m in models]
        ax.barh(y - h / 2, tol, h, color=colors, edgecolor="none", label="Syntax-valid (fragment-tolerant)")
        ax.barh(y + h / 2, strict, h, color=SAND, edgecolor="none", label="Strict (không bọc / không bỏ qua nhãn)")
        for yi, v in zip(y, tol):
            ax.text(v + 0.8, yi - h / 2, f"{v:.1f}", va="center", fontsize=8, color=MUTED)
        ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=9.5)
        for t in ax.get_yticklabels():
            if "self" in t.get_text():
                t.set_color(ACCENT); t.set_fontweight("bold")
        ax.set_xlim(0, 108); ax.set_xlabel("Tỷ lệ (%)", fontsize=9.5)
        ax.text(0, 1.04, title, transform=ax.transAxes, fontsize=11, color=INK, fontweight="bold")
        ax.invert_yaxis()
        clean(ax, xgrid=True)
    handles, leg_labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, leg_labels, loc="upper center", ncol=2, fontsize=9, frameon=False,
               bbox_to_anchor=(0.5, 1.01))
    fig.tight_layout(w_pad=1.5, rect=[0, 0, 1, 0.95])
    save(fig, "fig_rq2_syntax.png")


# ------------------------------------------------------------------ RQ3
def fig_rq3():
    path = os.path.join(os.path.dirname(OUT), "..", "ExploitGen", "result", "rq3_length_bins.csv")
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    models = ["ExploitGen", "CodeBERT", "Transformer", "ExploitGen (self)"]
    colors = {"ExploitGen": NAVY, "CodeBERT": ACCENT, "Transformer": MUTED,
              "ExploitGen (self)": "#D97706"}
    styles = {"ExploitGen": "-", "CodeBERT": "-", "Transformer": "-",
              "ExploitGen (self)": "--"}
    markers = {"ExploitGen": "o", "CodeBERT": "s", "Transformer": "^",
               "ExploitGen (self)": "D"}
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 7.8))
    panels = [("assembly", "nl", "Assembly · NL"), ("assembly", "code", "Assembly · CODE"),
              ("python", "nl", "Python · NL"), ("python", "code", "Python · CODE")]
    for ax, (lang, axis, title) in zip(axes.flat, panels):
        sub = [r for r in rows if r["Language"] == lang and r["Axis"] == axis]
        buckets = sorted({r["Bucket"] for r in sub},
                         key=lambda b: int(next(r["Lo"] for r in sub if r["Bucket"] == b)))
        # chỉ vẽ bucket có n >= 5 (các bucket n nhỏ gây nhiễu, xem báo cáo)
        keep = []
        for b in buckets:
            n = int(next(r["N"] for r in sub if r["Bucket"] == b and r["Model"] == "ExploitGen"))
            if n >= 5:
                keep.append((b, n))
        x = np.arange(len(keep))
        for m in models:
            vals = []
            for b, _ in keep:
                r0 = next(r for r in sub if r["Bucket"] == b and r["Model"] == m)
                vals.append(float(r0["ROUGE-W"]))
            ax.plot(x, vals, color=colors[m], ls=styles[m], marker=markers[m], ms=4.5,
                    lw=1.8, label=m)
        ax.set_xticks(x)
        ax.set_xticklabels([f"{b}\nn={n}" for b, n in keep], fontsize=8.5)
        ax.set_ylim(25, 85); ax.set_ylabel("ROUGE-W (%)", fontsize=9)
        ax.text(0, 1.04, title, transform=ax.transAxes, fontsize=10.5, color=INK,
                fontweight="bold")
        clean(ax)
    axes[0, 0].legend(ncol=2, loc="lower left", fontsize=8.2, frameon=False)
    fig.tight_layout(h_pad=1.5, w_pad=2.0)
    save(fig, "fig_rq3_length.png")


# ------------------------------------------------------------------ validator
def fig_validator():
    fig, ax = plt.subplots(figsize=(9.2, 3.9))
    labels = ["Python\n375 mẫu", "Assembly\n305 mẫu"]
    vals = [76.8, 56.07]
    bars = ax.barh(labels[::-1], vals[::-1], height=0.45, color=[SAND, ACCENT][::-1], edgecolor="none")
    for b, v, r, n in zip(bars, vals[::-1], [171, 288], [305, 375]):
        ax.text(v + 1.5, b.get_y() + b.get_height() / 2, f"{v:.1f}%  ({r}/{n})", va="center",
                fontsize=10, color=MUTED)
    ax.set_xlim(0, 100); ax.set_xlabel("% mã sinh ra parse/biên dịch được", fontsize=9)
    clean(ax, xgrid=True)
    fig.tight_layout()
    save(fig, "fig_validator.png")


if __name__ == "__main__":
    fig_architecture()
    fig_rq1()
    fig_error()
    fig_cve_stats()
    fig_domain()
    fig_llm()
    fig_rq2()
    fig_rq3()
    fig_validator()
    print("Done:", sorted(os.listdir(OUT)))
