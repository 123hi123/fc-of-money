FC of Money

一個用自然語言快速記帳的小工具。你可以直接輸入像「我今天吃麥當勞花了100元」這樣的句子，程式會透過函數呼叫（Function Calling）解析出「是否為記帳項目、收入/支出、類別、金額」，並寫入 SQLite 資料庫，過程會記錄到 `accounting.log`。

- 專案目標：用最自然的方式記帳，免去手動填欄位。
- 技術重點：OpenAI 相容 API 的函數呼叫解析、SQLite 持久化、基本日誌記錄。
- 學習筆記：請見「Function Calling」學習與實作心得（連結見下方）。

如何驗證這個專案

1) 環境需求
- 安裝 Python 3.9 以上
- 安裝套件：`pip install requests urllib3`
- 啟動一個 OpenAI 相容的本地/遠端推理服務，且支援 Chat Completions + 函數呼叫
  - 預設程式連到 `http://localhost:9090/v1/chat/completions`
  - 預設模型名稱：`github/gpt-4o`（可依你的服務修改）
  - 若服務需要金鑰，請在 `test.py` 內調整 `API_KEY`（目前以程式內的變數為準）

2) 執行方式
- 在專案根目錄執行：
  - `python test.py`
- 看到提示後，輸入一段自然語言記帳文字，例如：
  - `我今天吃麥當勞花了100元`
  - `午餐便當 85 元`
  - `收到薪水 30000`
- 程式會輸出是否新增了新類別，以及記錄的類別/類型/金額，並寫入資料庫 `expenses.db`

3) 驗證結果
- 資料庫：`expenses.db`（SQLite），可用任何 SQLite 工具開啟檢查（或用 Python 讀取）
- 日誌：`accounting.log`，可查看解析與寫入過程
- 範例輸入：`輸入 我今天吃麥當佬花了100元.md`

重要檔案

- `test.py`：主要程式，處理輸入、呼叫 API、解析結果並寫入資料庫
- `expenses.db`：SQLite 資料庫（執行後自動建立/更新）
- `accounting.log`：執行過程與解析的日誌檔
- `function call.md`：Function Calling 的學習與實作整理

學習筆記連結

- Function Calling（學習與實作心得）：
  - https://github.com/123hi123/fc-of-money/blob/main/function%20call.md

—

若你想切換 API 端點或模型，請在 `test.py` 內調整 `BASE_URL` 與 `MODEL_NAME`。本專案僅作為入門範例，實務上建議將金鑰改為從環境變數讀取並避免硬編碼。
