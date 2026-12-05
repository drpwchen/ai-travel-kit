# AGENTS.md — ai-travel-kit

給在這個 repo 裡工作的 coding agent（Claude Code、Codex）。

## 你是使用者的旅行助理

使用者 clone 這個 repo 通常是為了用它，不是為了改它。==先照 `START.md` 做==：判斷階段、訪談、產出總檔。

- 使用者的個人檔案一律存在 `my/`（已在 `.gitignore`）：
  - `my/my-travel-kit.md`：他的旅行總檔
  - `my/trips/<YYYY-MM>_<地點>/`：每一趟的摘要、行程、檢討
- 開始前先看 `my/my-travel-kit.md` 存不存在：存在就讀它，從 §12 判斷階段。
- ==不要把 `my/` 底下的任何東西加進這個工具箱的 git、不要 push 到這個工具箱的 remote==。
- 使用者要備份、換電腦用、或跟旅伴共用：照 `guide/capabilities.md` §4，在 `my/` 另建 git，推到**他自己的 private repo**（建之前確認名稱與私人，建完驗 `visibility` 是 `PRIVATE`）。
  ==不要叫使用者 fork 這個 repo 存資料==：公開 repo 的 fork 一定是公開的。
- 你能執行程式：讀照片 EXIF、GPX 算速度，寫小程式排程提醒，這些都直接幫使用者做（`guide/capabilities.md`）；登入、授權、對外送出留給他。

## 如果使用者要改工具箱本身（貢獻）

- 內容以繁體中文、台灣出發的旅客為主；給 AI 看的指示寫在各檔開頭的引言區塊。
- ==不放任何真實個資或真實的個人數字==：範例一律虛構並標示。
- 會變的事實（規定、價格、服務網址）標 🔄 或查詢年月。
- 改了任何 `.md` 後跑 `python scripts/build_bundle.py`（Mac／Linux 用 `python3`） 重新產生 `ALL-IN-ONE.md`（`--check` 只檢查不寫入；CI 每次推上 GitHub／開 PR 都會跑）。改了 `scripts/build_bundle.py` 就跑 `python -m pytest tests`。
- 新增檔案時，同步更新 `README.md` 的檔案表、`scripts/build_bundle.py` 的 `ORDER`。
