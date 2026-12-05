"""把所有內容檔合成 ALL-IN-ONE.md（給不能讀網址的 AI 一次貼上用）。

用法：
    python scripts/build_bundle.py          # 重新產生
    python scripts/build_bundle.py --check  # 只檢查是否過期，過期回傳 1

「ORDER 有沒有漏列」只看 git 追蹤的 .md 檔（本機沒進 git 的筆記不算）；
不在 git 環境時退回掃資料夾，並略過 NEXT.md 與 my/。CI 每次 push／PR 都會跑 --check。
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "ALL-IN-ONE.md"

ORDER = [
    "START.md",
    "interview.md",
    "templates/my-travel-kit.md",
    "templates/trip-file.md",
    "templates/trip-review.md",
    "phases/plan.md",
    "phases/before.md",
    "phases/during.md",
    "phases/after.md",
    "guide/capabilities.md",
    "guide/timeline.md",
    "guide/baselines.md",
    "guide/first-trip-and-solo.md",
    "guide/collaborate.md",
    "guide/packing.md",
    "guide/weather-clothing.md",
    "guide/emergencies.md",
    "guide/tools.md",
    "guide/trip-website.md",
    "guide/conference.md",
    "examples/sample-my-travel-kit.md",
    "examples/sample-trip-review.md",
]

HEADER = """# AI 旅行工具箱 — 全部內容（ALL-IN-ONE）

> 這是 https://github.com/drpwchen/ai-travel-kit 所有檔案合成的單一檔案，給不能讀網址的 AI 使用。
> 給 AI：以下每一段以 `=== FILE: 路徑 ===` 開頭，內文提到的檔名（例：`guide/timeline.md`）就是指這裡對應的段落。
> 請從第一段 START.md 開始照著做。你已經有全部內容，START.md §6（讀不到網址時）可以略過；
> 但仍然只依當前階段使用對應段落，不要一次把所有清單丟給使用者。
> 提醒使用者：下次開新對話，要把這個檔案（或網址）＋他的總檔＋（有進行中的旅行時）這趟檔一起給 AI。
> 本檔由 `scripts/build_bundle.py` 自動產生，請勿直接修改。
"""


def build() -> str:
    parts = [HEADER]
    for rel in ORDER:
        text = (ROOT / rel).read_text(encoding="utf-8").strip()
        parts.append(f"\n\n=== FILE: {rel} ===\n\n{text}\n")
    return "".join(parts)


SKIP = {"README.md", "AGENTS.md", "CLAUDE.md", "CHANGELOG.md", "ALL-IN-ONE.md"}
# 不在 git 時（例如下載 zip）才用得到：本機工作筆記，從不進 git
LOCAL_ONLY = {"NEXT.md"}


def content_files(root: Path = ROOT) -> set[str]:
    """工具箱的 .md 檔清單：優先用 git 追蹤的檔，不在 git 環境時退回掃資料夾。"""
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z", "--", "*.md"],
            capture_output=True,
            check=False,
        )
    except OSError:
        res = None
    if res is not None and res.returncode == 0:
        names = {n for n in res.stdout.decode("utf-8").split("\0") if n}
        if names:  # 空的＝這個資料夾不是被追蹤的 repo（例如解壓在別的 repo 裡）
            return {n for n in names if (root / n).exists()}
    found = {p.relative_to(root).as_posix() for p in root.rglob("*.md")}
    return {f for f in found if f not in LOCAL_ONLY and not f.startswith(("my/", ".git/"))}


def find_missing(root: Path = ROOT, order: list[str] = ORDER) -> list[str]:
    """回傳應該列進 ORDER 卻沒列的檔。"""
    files = content_files(root)
    return sorted(f for f in files - SKIP - set(order) if not f.startswith("my/"))


def main() -> int:
    missing = find_missing()
    if missing:
        print("ORDER 漏了這些檔：", ", ".join(missing))
        return 1
    new = build()
    if "--check" in sys.argv:
        old = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if old != new:
            print("ALL-IN-ONE.md 已過期，請執行 python scripts/build_bundle.py")
            return 1
        print("ALL-IN-ONE.md 是最新的")
        return 0
    OUT.write_text(new, encoding="utf-8", newline="\n")
    print(f"已寫入 {OUT.name}（{len(new):,} 字元）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
