"""
Pomodoro Timer — ターミナル用ポモドーロタイマー
使い方: python pomodoro.py
"""

import time
import sys
import os
import json
from datetime import datetime, date

# ---- 設定 ----
WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
LONG_BREAK_EVERY = 4
LOG_FILE = "pomodoro_log.json"

# ---- カラーコード (ANSI) ----
class C:
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    CYAN   = "\033[96m"
    BOLD   = "\033[1m"
    DIM    = "\033[2m"
    RESET  = "\033[0m"

# ---- 大きな数字 (7セグ風) ----
DIGITS = {
    "0": ["█████","█   █","█   █","█   █","█████"],
    "1": ["  █  ","  █  ","  █  ","  █  ","  █  "],
    "2": ["█████","    █","█████","█    ","█████"],
    "3": ["█████","    █","█████","    █","█████"],
    "4": ["█   █","█   █","█████","    █","    █"],
    "5": ["█████","█    ","█████","    █","█████"],
    "6": ["█████","█    ","█████","█   █","█████"],
    "7": ["█████","    █","    █","    █","    █"],
    "8": ["█████","█   █","█████","█   █","█████"],
    "9": ["█████","█   █","█████","    █","█████"],
    ":": ["     "," ██  ","     "," ██  ","     "],
}

def render_time(mm: int, ss: int) -> list[str]:
    """MM:SS を大きな文字の行リストに変換する"""
    parts = f"{mm:02d}:{ss:02d}"
    rows = [""] * 5
    for ch in parts:
        seg = DIGITS.get(ch, ["     "] * 5)
        for i in range(5):
            rows[i] += seg[i] + "  "
    return rows

def clear():
    os.system("cls" if os.name == "nt" else "clear")

def print_header(title: str, color: str, session_num: int, total: int):
    width = 42
    print(color + C.BOLD + "═" * width + C.RESET)
    print(color + C.BOLD + f"  🍅 POMODORO TIMER  —  {title}" + C.RESET)
    print(color + C.DIM  + f"  セッション {session_num} / {total}   完了: {total - 1}" + C.RESET)
    print(color + C.BOLD + "─" * width + C.RESET)

def countdown(seconds: int, title: str, color: str, session_num: int, total: int):
    """seconds 秒カウントダウン。Ctrl+C で中断。"""
    start = time.time()
    elapsed = 0
    while elapsed < seconds:
        remaining = seconds - int(elapsed)
        mm, ss = divmod(remaining, 60)
        clear()
        print_header(title, color, session_num, total)
        rows = render_time(mm, ss)
        for row in rows:
            print("  " + color + C.BOLD + row + C.RESET)
        bar_len = 30
        filled = int(bar_len * elapsed / seconds)
        bar = "█" * filled + "░" * (bar_len - filled)
        pct = int(100 * elapsed / seconds)
        print()
        print(f"  [{color}{bar}{C.RESET}] {pct}%")
        print()
        print(C.DIM + "  Ctrl+C でスキップ / 終了" + C.RESET)
        time.sleep(0.5)
        elapsed = time.time() - start

def load_log() -> dict:
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_log(log: dict):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log, f, ensure_ascii=False, indent=2)

def record_session(log: dict, kind: str, minutes: int, note: str):
    today = str(date.today())
    if today not in log:
        log[today] = {"pomodoros": 0, "total_min": 0, "sessions": []}
    entry = {
        "time": datetime.now().strftime("%H:%M"),
        "type": kind,
        "minutes": minutes,
    }
    if note:
        entry["note"] = note
    log[today]["sessions"].append(entry)
    if kind == "work":
        log[today]["pomodoros"] += 1
        log[today]["total_min"] += minutes
    save_log(log)

def show_stats(log: dict):
    clear()
    print(C.CYAN + C.BOLD + "═" * 42 + C.RESET)
    print(C.CYAN + C.BOLD + "  📊 今日の記録" + C.RESET)
    print(C.CYAN + "─" * 42 + C.RESET)
    today = str(date.today())
    if today not in log:
        print("  まだ記録がありません。")
    else:
        d = log[today]
        print(f"  🍅 完了ポモドーロ: {d['pomodoros']} 個")
        print(f"  ⏱  集中時間合計: {d['total_min']} 分")
        print()
        print(C.DIM + "  時刻   種別         メモ" + C.RESET)
        for s in d["sessions"]:
            kind_str = "集中" if s["type"] == "work" else "休憩"
            note = s.get("note", "")
            print(f"  {s['time']}  {kind_str} {s['minutes']:2d}分  {note}")
    print(C.CYAN + "═" * 42 + C.RESET)
    input("\n  Enter で戻る...")

def ask_note() -> str:
    print()
    note = input(C.DIM + "  作業メモ (省略可、Enter でスキップ): " + C.RESET).strip()
    return note

def main():
    log = load_log()
    pomodoro_count = 0
    session_num = 1

    clear()
    print(C.GREEN + C.BOLD + """
  ╔══════════════════════════════════════╗
  ║   🍅  Pomodoro Timer へようこそ！   ║
  ║                                      ║
  ║  25分集中 → 5分休憩のサイクルで     ║
  ║  生産性を高めましょう。              ║
  ║                                      ║
  ║  コマンド:                           ║
  ║    Enter  → 開始                     ║
  ║    s      → 統計を見る               ║
  ║    q      → 終了                     ║
  ╚══════════════════════════════════════╝
""" + C.RESET)

    while True:
        cmd = input("  コマンド [Enter/s/q]: ").strip().lower()
        if cmd == "q":
            print(C.DIM + "\n  お疲れさまでした！\n" + C.RESET)
            break
        if cmd == "s":
            show_stats(log)
            continue

        # --- 作業セッション ---
        note = ask_note()
        try:
            countdown(WORK_MIN * 60, "集中タイム", C.RED, session_num, session_num)
        except KeyboardInterrupt:
            print(C.YELLOW + "\n  スキップしました。" + C.RESET)
            time.sleep(1)
            continue

        record_session(log, "work", WORK_MIN, note)
        pomodoro_count += 1
        session_num += 1

        # 長い休憩か短い休憩か
        if pomodoro_count % LONG_BREAK_EVERY == 0:
            break_min = LONG_BREAK_MIN
            break_label = f"長い休憩 ({break_min}分)"
        else:
            break_min = SHORT_BREAK_MIN
            break_label = f"短い休憩 ({break_min}分)"

        clear()
        print(C.GREEN + C.BOLD + f"\n  ✅ ポモドーロ #{pomodoro_count} 完了！ {break_label}を取りましょう。\n" + C.RESET)
        time.sleep(2)

        try:
            countdown(break_min * 60, break_label, C.GREEN, session_num, session_num)
        except KeyboardInterrupt:
            pass

        record_session(log, "break", break_min, "")

        clear()
        print(C.CYAN + C.BOLD + "\n  🔔 休憩終了！次のポモドーロを始めましょう。\n" + C.RESET)
        time.sleep(1)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(C.DIM + "\n\n  終了しました。お疲れさまでした！\n" + C.RESET)
        sys.exit(0)
