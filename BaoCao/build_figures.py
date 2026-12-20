# -*- coding: utf-8 -*-
"""Tạo toàn bộ biểu đồ / hình vẽ minh họa cho báo cáo và slide NT521 (nhóm 04)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT, exist_ok=True)

NAVY = "#0B2545"
BLUE = "#1D4E89"
TEAL = "#0E7490"
ORANGE = "#F59E0B"
RED = "#DC2626"
GREEN = "#16A34A"
GREY = "#64748B"
LIGHT = "#EAF2FB"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ----------------------------------------------------------------------------- Hình 2.1: Kiến trúc
def fig_architecture():
    fig, ax = plt.subplots(figsize=(15, 8.6))
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    def box(x, y, w, h, title, sub="", fc=LIGHT, ec=BLUE, tc=NAVY, fs=10.5, sfs=8.8, lw=1.6):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2",
                           fc=fc, ec=ec, lw=lw, zorder=2)
        ax.add_patch(p)
        ax.text(x + w / 2, y + h / 2 + (h * 0.13 if sub else 0), title, ha="center", va="center",
                fontsize=fs, fontweight="bold", color=tc, zorder=3)
        if sub:
            ax.text(x + w / 2, y + h / 2 - h * 0.22, sub, ha="center", va="center",
                    fontsize=sfs, color=NAVY, zorder=3, linespacing=1.3)
        return (x, y, w, h)

    def arrow(x1, y1, x2, y2, color=BLUE, lw=2.0, style="-|>", ls="-"):
        a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=15,
                            color=color, lw=lw, linestyle=ls, zorder=1)
        ax.add_patch(a)

    # Tiêu đề dải khung
    ax.add_patch(FancyBboxPatch((1.5, 89.5), 97, 8.5, boxstyle="round,pad=0.2,rounding_size=1",
                                fc=NAVY, ec=NAVY))
    ax.text(50, 95.4, "EXPLOITGEN — TEMPLATE-AUGMENTED EXPLOIT CODE GENERATION",
            ha="center", va="center", color="white", fontsize=15, fontweight="bold")
    ax.text(50, 91.7, "Đầu vào: mô tả tự nhiên (raw_nl)  •  Đầu ra: mã khai thác (raw_code)",
            ha="center", va="center", color="#DCE7F5", fontsize=10.5)

    # Giai đoạn tiền xử lý / hậu xử lý (hàng trên)
    box(2, 65, 19, 17, "Mô tả tự nhiên", "raw_nl\n\"initialize bad_chars to ...\"", fc="#FFFFFF")
    box(26, 65, 21, 17, "Template-based\nCanonicalization", "clean_nl • stdz_intent\nclean_code • slot extraction",
        fc="#FFF4E0", ec=ORANGE)
    box(52, 65, 20, 17, "Cặp huấn luyện", "temp_nl  +  slot_map\n→ target: temp_code", fc="#FFFFFF")
    box(77, 65, 21, 17, "Mã sinh ra", "temp_code (canonical)\n→ decanonicalize(slot_map)", fc="#FFFFFF")

    arrow(21.5, 73.5, 25.3, 73.5, ORANGE)
    arrow(47.7, 73.5, 51.3, 73.5, ORANGE)
    arrow(72.7, 73.5, 76.3, 73.5, ORANGE)

    # Khối mô hình giữa
    box(2, 33, 25, 25, "Hai bộ mã hóa\n(khởi tạo từ CodeBERT)",
        "raw_encoder(raw_nl)  →  H_raw\nencoder(temp_nl, temp_code)  →  H_canon\n\nCùng vocab BPE CodeBERT",
        fc="#E0F2FE", ec=TEAL, fs=10.5, sfs=8.6)
    box(30, 33, 22, 25, "Semantic Attention\n(12 lớp)",
        "Trích hidden_states[1..12]\ncủa bộ mã hóa canonical\n\nlayer_attention=True\n→ gắn ngữ nghĩa xuyên lớp",
        fc="#E0F2FE", ec=TEAL, fs=10.5, sfs=8.6)
    box(55, 33, 20, 25, "Fusion",
        "concat(H_raw, H_attn)\n| diff | product\n\nfusion=True\n→ hợp nhất 2 nguồn biểu diễn",
        fc="#E0F2FE", ec=TEAL, fs=10.5, sfs=8.6)
    box(78, 33, 20, 25, "Residual +\nBộ giải mã (Decoder)",
        "encoder_output =\n  raw_outputs + fused\n\nCross-attention → sinh temp_code\ntối ưu cross-entropy",
        fc="#E0F2FE", ec=TEAL, fs=10.5, sfs=8.6)

    arrow(27.5, 45.5, 29.3, 45.5, TEAL)
    arrow(52.5, 45.5, 54.3, 45.5, TEAL)
    arrow(75.5, 45.5, 77.3, 45.5, TEAL)
    arrow(11.5, 64.3, 11.5, 58.7, ORANGE)
    arrow(36.5, 64.3, 38, 58.7, ORANGE)
    arrow(88, 58.7, 88, 64.3, TEAL, ls="--")

    # Hàng dưới: quá trình suy luận
    ax.add_patch(FancyBboxPatch((2, 4), 96, 22, boxstyle="round,pad=0.3,rounding_size=1",
                                fc="#F8FAFC", ec=GREY, lw=1.2, ls="--"))
    ax.text(4, 23, "Suy luận (inference):", fontsize=10.5, fontweight="bold", color=NAVY)
    box(4, 7, 22, 13, "raw_nl", "\ncanonicalize NL → temp_nl", fc="white", ec=GREY, fs=10.5, sfs=8.8)
    box(30, 7, 22, 13, "Dual encoder + Fusion", "\nbeam search (k = 2..10)", fc="white", ec=GREY, fs=10.5, sfs=8.8)
    box(56, 7, 18, 13, "temp_code", "\n(decanonicalized bởi slot_map)", fc="white", ec=GREY, fs=10.5, sfs=8.8)
    box(78, 7, 18, 13, "raw_code", "\n(script Python / Assembly)", fc="white", ec=GREEN, tc=GREEN, fs=10.5, sfs=8.8)
    arrow(26.4, 13.5, 29.3, 13.5, GREY)
    arrow(52.4, 13.5, 55.3, 13.5, GREY)
    arrow(74.4, 13.5, 77.3, 13.5, GREY)

    save(fig, "fig_architecture.png")


# ----------------------------------------------------------------------------- Hình 3.1: RQ1 metrics
def fig_rq1():
    models = ["Seq2Seq", "Transformer", "CodeBERT", "CodeGPT", "CodeGPT_\nAdapted", "DualSC", "ExploitGen\n(post_result)", "ExploitGen\n(self)"]
    asm = {
        "BLEU-4": [64.60, 70.33, 81.55, 77.02, 80.70, 75.76, 88.70, 84.01],
        "ROUGE-W": [56.24, 59.43, 67.35, 66.51, 68.61, 64.70, 74.25, 70.54],
        "EM": [32.13, 38.03, 51.80, 48.20, 61.31, 50.16, 66.89, 55.08],
    }
    py = {
        "BLEU-4": [69.92, 75.22, 87.93, 79.99, 86.62, 80.28, 91.27, 82.06],
        "ROUGE-W": [60.13, 63.11, 72.79, 67.19, 71.52, 67.16, 75.68, 70.69],
        "EM": [37.33, 41.07, 59.47, 48.80, 62.67, 53.87, 70.93, 54.67],
    }
    colors = {"BLEU-4": BLUE, "ROUGE-W": TEAL, "EM": ORANGE}
    x = np.arange(len(models)); w = 0.27
    fig, axes = plt.subplots(2, 1, figsize=(14, 9.2))
    for ax, data, title, n in zip(axes, [asm, py],
                                  ["Assembly (N = 305)", "Python (N = 375)"], [305, 375]):
        for k, (m, vals) in enumerate(data.items()):
            bars = ax.bar(x + (k - 1) * w, vals, w, label=m, color=colors[m], edgecolor="white")
            if k == 0:
                for b, v in zip(bars, vals):
                    ax.text(b.get_x() + b.get_width() / 2, v + 1.0, f"{v:.1f}", ha="center",
                            va="bottom", fontsize=7.8, color=BLUE)
        ax.axvspan(6.55, 7.45, color="#FDE68A", alpha=0.35, zorder=0)
        ax.set_xticks(x); ax.set_xticklabels(models, fontsize=9.5)
        ax.set_ylim(0, 105); ax.set_ylabel("Điểm (%)", fontsize=10)
        ax.set_title(f"{title} — 7 mô hình gốc (post_result) + ExploitGen nhóm tự train; BLEU-4 theo protocol Paper Table 4",
                     fontsize=12, fontweight="bold", color=NAVY, loc="left")
        ax.grid(axis="y", alpha=0.3, ls="--"); ax.set_axisbelow(True)
        ax.legend(ncol=3, loc="upper left", fontsize=9, frameon=False)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle("RQ1 — So sánh BLEU-4 / ROUGE-W / Exact Match (EM)", fontsize=14,
                 fontweight="bold", color=NAVY)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    save(fig, "fig_rq1_metrics.png")


# ----------------------------------------------------------------------------- Hình 3.2: Error analysis
def fig_error():
    asm_cats = ["Thiếu token", "Thừa token", "Sai thanh ghi", "Sai lệnh nhảy", "Sai hằng số", "Thừa lệnh nhảy"]
    asm_n = [38, 31, 26, 13, 5, 4]; asm_p = [27.9, 22.8, 19.1, 9.6, 3.7, 2.9]
    py_cats = ["Sai literal", "Sai định danh", "Thiếu token", "Thừa token", "Sai điều khiển"]
    py_n = [78, 72, 37, 21, 2]; py_p = [46.4, 42.9, 22.0, 12.5, 1.2]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.9))
    for ax, cats, ns, ps, title, color in [
        (axes[0], asm_cats, asm_n, asm_p, "Assembly — 136 mẫu sai (N = 305)", TEAL),
        (axes[1], py_cats, py_n, py_p, "Python — 168 mẫu sai (N = 375)", ORANGE),
    ]:
        y = np.arange(len(cats))[::-1]
        bars = ax.barh(y, ps, color=color, height=0.62, edgecolor="white")
        for b, n, p in zip(bars, ns, ps):
            ax.text(b.get_width() + 1.0, b.get_y() + b.get_height() / 2,
                    f"{n} mẫu  ({p:.1f}%)", va="center", fontsize=9.2, color=NAVY)
        ax.set_yticks(y); ax.set_yticklabels(cats, fontsize=10)
        ax.set_xlim(0, 58); ax.set_xlabel("% trên số mẫu sai (một mẫu có thể thuộc nhiều nhóm)", fontsize=9)
        ax.set_title(title, fontsize=11.5, fontweight="bold", color=NAVY, loc="left")
        ax.grid(axis="x", alpha=0.3, ls="--"); ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    save(fig, "fig_error_analysis.png")


# ----------------------------------------------------------------------------- Hình 4.1: CVE stats
def fig_cve_stats():
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    data = [
        ("Theo năm CVE-ID", ["2024", "2025", "2026"], [5, 10, 15], [TEAL, BLUE, NAVY]),
        ("Theo loại exploit", ["webapps", "remote", "hardware", "dos"], [22, 5, 2, 1], [ORANGE, BLUE, TEAL, GREY]),
        ("Theo nền tảng", ["multiple", "php", "hardware", "python", "windows", "typescript"],
         [20, 5, 2, 1, 1, 1], [BLUE, ORANGE, TEAL, GREEN, RED, GREY]),
    ]
    for ax, (title, labels, vals, cols) in zip(axes, data):
        bars = ax.bar(labels, vals, color=cols, edgecolor="white")
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 0.4, str(v), ha="center", fontsize=10,
                    fontweight="bold", color=NAVY)
        ax.set_title(title, fontsize=11.5, fontweight="bold", color=NAVY, loc="left")
        ax.set_ylim(0, max(vals) * 1.2)
        ax.grid(axis="y", alpha=0.3, ls="--"); ax.set_axisbelow(True)
        ax.tick_params(axis="x", labelsize=8.8, rotation=12)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.suptitle("Bộ dữ liệu CVE mới 2024–2026 (N = 30, PoC Python thật từ Exploit-DB)",
                 fontsize=13.5, fontweight="bold", color=NAVY)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "fig_cve_stats.png")


# ----------------------------------------------------------------------------- Hình 4.2: Domain shift
def fig_domain():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2))
    labels = ["Train\nPython\n(14.790)", "Test\nPython\n(375)", "CVE mới\n(30)"]
    code_tok = [12, 11, 512]
    code_chars = [37, 26, 5988]
    x = np.arange(3)
    bars = ax1.bar(x, code_tok, width=0.55, color=[BLUE, TEAL, ORANGE], edgecolor="white")
    for b, v in zip(bars, code_tok):
        ax1.text(b.get_x() + b.get_width() / 2, v * 1.08, f"{v}", ha="center", fontsize=10.5,
                 fontweight="bold", color=NAVY)
    ax1.axhline(64, color=RED, ls="--", lw=1.5)
    ax1.text(2.42, 64, " giới hạn 64 token", color=RED, fontsize=9, va="bottom", ha="right")
    ax1.set_yscale("log"); ax1.set_ylim(5, 1400)
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=9.5)
    ax1.set_ylabel("Số token mã (median, thang log)", fontsize=9.5)
    ax1.set_title("Độ dài mã (token BPE) — đối chiếu ngưỡng mô hình", fontsize=11, fontweight="bold",
                  color=NAVY, loc="left")
    ax1.grid(axis="y", alpha=0.3, ls="--"); ax1.set_axisbelow(True)

    pct = [1.0, 3.5, 100.0]
    bars = ax2.bar(x, pct, width=0.55, color=[BLUE, TEAL, ORANGE], edgecolor="white")
    for b, v in zip(bars, pct):
        ax2.text(b.get_x() + b.get_width() / 2, v + 2.0, f"{v:.1f}%", ha="center", fontsize=10.5,
                 fontweight="bold", color=NAVY)
    ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=9.5)
    ax2.set_ylim(0, 115); ax2.set_ylabel("% mẫu có mã > 64 token", fontsize=9.5)
    ax2.set_title("Tỷ lệ mẫu vượt giới hạn đầu vào/đầu ra 64 token", fontsize=11,
                  fontweight="bold", color=NAVY, loc="left")
    ax2.grid(axis="y", alpha=0.3, ls="--"); ax2.set_axisbelow(True)
    for ax in (ax1, ax2):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    fig.tight_layout()
    save(fig, "fig_domain_shift.png")


# ----------------------------------------------------------------------------- Hình 4.3: LLM benchmark
def fig_llm():
    fig, axes = plt.subplots(1, 2, figsize=(15, 5.4))
    metrics = ["BLEU-4", "ROUGE-W", "EM"]

    # CVE
    ax = axes[0]
    eg = [0.00, 0.11, 0.0]; ds = [6.64, 1.85, 0.0]
    x = np.arange(3); w = 0.34
    b1 = ax.bar(x - w / 2, eg, w, label="ExploitGen (self, zero-shot)", color=GREY)
    b2 = ax.bar(x + w / 2, ds, w, label="DeepSeek V4.1 Flash (zero-shot)", color=ORANGE)
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.08, f"{b.get_height():.2f}",
                    ha="center", fontsize=8.5, color=NAVY)
    ax.set_xticks(x); ax.set_xticklabels(metrics, fontsize=10)
    ax.set_ylim(0, 5.6); ax.set_title("CVE mới 2024–2026 (N = 30, ref raw_code)", fontsize=11,
                                      fontweight="bold", color=NAVY, loc="left")
    ax2 = ax.twinx()
    ax2.bar([3.1, 3.9], [40.0, 100.0], width=0.55, color=[GREY, ORANGE], alpha=0.85)
    ax2.text(3.1, 41.5, "40.0%", ha="center", fontsize=8.5, color=NAVY)
    ax2.text(3.9, 101.5, "100.0%", ha="center", fontsize=8.5, color=NAVY)
    ax2.set_ylim(0, 120); ax2.set_ylabel("Syntax-valid (%)", fontsize=9)
    ax2.set_xticks([3.1, 3.9]); ax2.set_xticklabels(["Valid\nEG", "Valid\nDS"], fontsize=8)
    ax.set_xlim(-0.6, 4.6)
    ax.legend(fontsize=8.5, loc="upper left", frameon=False)
    ax.set_ylabel("Điểm (%)"); ax.grid(axis="y", alpha=0.3, ls="--"); ax.set_axisbelow(True)

    # Python 50
    ax = axes[1]
    eg = [77.64, 66.29, 36.00]; ds = [90.14, 70.44, 58.00]
    x = np.arange(3)
    b1 = ax.bar(x - w / 2, eg, w, label="ExploitGen (self)", color=GREY)
    b2 = ax.bar(x + w / 2, ds, w, label="DeepSeek V4.1 Flash (zero-shot)", color=ORANGE)
    for bars in (b1, b2):
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.0, f"{b.get_height():.2f}",
                    ha="center", fontsize=8.5, color=NAVY)
    ax.set_xticks(x); ax.set_xticklabels(metrics, fontsize=10)
    ax.set_ylim(0, 105); ax.set_title("Python test — 50 mẫu (seed 42, ref test.csv raw_code)",
                                      fontsize=11, fontweight="bold", color=NAVY, loc="left")
    ax2 = ax.twinx()
    ax2.bar([3.1, 3.9], [76.0, 80.0], width=0.55, color=[GREY, ORANGE], alpha=0.85)
    ax2.text(3.1, 77.8, "76.0%", ha="center", fontsize=8.5, color=NAVY)
    ax2.text(3.9, 81.8, "80.0%", ha="center", fontsize=8.5, color=NAVY)
    ax2.set_ylim(0, 130); ax2.set_ylabel("Syntax-valid (%)", fontsize=9)
    ax2.set_xticks([3.1, 3.9]); ax2.set_xticklabels(["Valid\nEG", "Valid\nDS"], fontsize=8)
    ax.set_xlim(-0.6, 4.6)
    ax.legend(fontsize=8.5, loc="upper left", frameon=False)
    ax.set_ylabel("Điểm (%)"); ax.grid(axis="y", alpha=0.3, ls="--"); ax.set_axisbelow(True)
    for ax in (axes[0], axes[1]):
        for s in ("top",):
            ax.spines[s].set_visible(False)
    fig.suptitle("Hướng B1 — LLM zero-shot baseline (DeepSeek V4.1 Flash) vs ExploitGen",
                 fontsize=13.5, fontweight="bold", color=NAVY)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    save(fig, "fig_llm_benchmark.png")


# ----------------------------------------------------------------------------- Hình 4.4: Validator
def fig_validator():
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
    ax = axes[0]
    labels = ["Python\n(375 mẫu)", "Assembly\n(305 mẫu)"]
    vals = [76.8, 56.07]; raw = [288, 171]; ns = [375, 305]
    bars = ax.bar(labels, vals, color=[TEAL, ORANGE], width=0.5, edgecolor="white")
    for b, v, r, n in zip(bars, vals, raw, ns):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{v:.2f}%\n({r}/{n})", ha="center",
                fontsize=10, fontweight="bold", color=NAVY)
    ax.set_ylim(0, 100); ax.set_ylabel("Syntax-valid (%)")
    ax.set_title("Tỷ lệ mã sinh ra vượt kiểm tra cú pháp", fontsize=11.5, fontweight="bold",
                 color=NAVY, loc="left")
    ax.grid(axis="y", alpha=0.3, ls="--"); ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

    ax = axes[1]; ax.axis("off")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    steps = [
        (8.6, "Lớp 1 — Tĩnh (static)", "Python: ast.parse(code)  •  Assembly: nasm -f bin\n(nếu thiếu nasm: heuristic mnemonic + toán hạng)"),
        (5.6, "Lớp 2 — Sandbox (tuỳ chọn execute=True)", "Chạy subprocess cô lập, timeout 5s, TEMP/TMP riêng\nDocker (nếu dùng): --network none --memory 256m --cap-drop ALL"),
        (2.6, "Đầu ra JSON thống nhất", "{\"language\", \"code\", \"static\": {syntax_ok, checker, message},\n \"sandbox\": {executed, returncode, stdout, timed_out}}"),
    ]
    for y, t, s in steps:
        ax.add_patch(FancyBboxPatch((0.3, y - 1.25), 9.4, 2.45, boxstyle="round,pad=0.12,rounding_size=0.25",
                                    fc=LIGHT, ec=BLUE, lw=1.4))
        ax.text(0.7, y + 0.65, t, fontsize=10.5, fontweight="bold", color=NAVY)
        ax.text(0.7, y - 0.35, s, fontsize=8.8, color=NAVY, linespacing=1.35)
    fig.tight_layout()
    save(fig, "fig_validator.png")


if __name__ == "__main__":
    fig_architecture()
    fig_rq1()
    fig_error()
    fig_cve_stats()
    fig_domain()
    fig_llm()
    fig_validator()
    print("Done:", os.listdir(OUT))
