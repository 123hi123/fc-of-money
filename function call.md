# function call

## 運作邏輯

```mermaid
flowchart TD
    B["輸入內容(圖片+文字)"]
    B --> C["大型語言模型 (LLM)"]
    C --> D["初步分析和理解"]
    D --> E{"工具選擇過程"}
    E -->|auto| F["分析工具列表"]
    F --> G["考慮工具名稱和描述"]
    G --> H["選擇合適工具"]
    E -->|指定工具| H
    H --> I["格式化輸出"]

    style C fill:#f9f,stroke:#333,stroke-width:4px
```

## 實際 curl 應用 

前言: 這部分很重要，有了基礎調用的方法可以放置在各種代碼中運行而不依賴代碼語言是否有支援的庫

### 完整範例

```bash
curl -X POST "http://localhost:9090/v1/chat/completions" \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411" \
     -d '{
  "model": "github/gpt-4o",
  "messages": [
    ...
  ],
  "tools": [
    ...
  ],
  "tool_choice": {
    ...
  },
  "max_tokens": 4096
}'
```

### 分解說明

1. curl 命令和 HTTP 頭：

   ```bash
   curl -X POST "http://localhost:9090/v1/chat/completions" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411" \
   ```
   - 這部分指定了 HTTP 方法（POST）、API 端點、內容類型和授權信息。

2. 模型指定：
   ```json
   "model": "github/gpt-4o",
   ```
   - 指定使用的 AI 模型。

3. 消息部分：
   ```json
   "messages": [
     ...
   ],
   ```
   - 包含用戶輸入的消息，可包括文本指令和圖像數據。

4. 工具定義：
   ```json
   "tools": [
     ...
   ],
   ```
   - 定義可用的函數工具，包括它們的名稱、描述和參數結構。

5. 工具選擇：
   ```json
   "tool_choice": {
     ...
   },
   ```
   - 指定使用哪個工具。可以設置爲 "auto" 或指定特定工具。

6. 最大令牌數：
   ```json
   "max_tokens": 4096
   ```
   - 設置響應的最大長度。

### 具體案例展示 

#### 透過輸入格式化輸出用戶當前心情、時間、天氣

- curl

  ```bash
  curl -X POST "http://localhost:9090/v1/chat/completions" \
       -H "Content-Type: application/json" \
       -H "Authorization: Bearer sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411" \
       -d '{
    "model": "github/gpt-4o",
    "messages": [
      {
        "role": "user",
        "content": "" //自由填入內容測試測試
      }
    ],
    "tools": [
      {
        "type": "function",
        "function": {
          "name": "get_weather",
          "description": "獲取用戶天氣訊息",
          "parameters": {
            "type": "object",
            "properties": {
              "weather": {
                "type": "string",
                "description": "當前天氣狀況"
              }
            },
            "required": ["weather"]
          }
        }
      },
      {
        "type": "function",
        "function": {
          "name": "get_time",
          "description": "獲取用戶時間訊息",
          "parameters": {
            "type": "object",
            "properties": {
              "time": {
                "type": "string",
                "description": "當前時間"
              }
            },
            "required": ["time"]
          }
        }
      },
      {
        "type": "function",
        "function": {
          "name": "get_mood",
          "description": "獲取用戶心情訊息",
          "parameters": {
            "type": "object",
            "properties": {
              "mood": {
                "type": "string",
                "description": "當前心情"
              }
            },
            "required": ["mood"]
          }
        }
      }
    ],
    "tool_choice": "auto",
    "max_tokens": 4096
  }'
  ```

  

- 測試訊息1

  ![image-20241226183405676](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226183405676.png)

  **在這一處替換:** 

  ```bash
  "content": "今天天氣如何？sunny 現在幾點了？pm7. 我的心情怎麼樣？ angry"
  ```

  **得到:**

  ![image-20241226182406310](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226182406310.png)

- 測試訊息2(complex)

  ![image-20241226183407698](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226183407698.png)

  **在這一處替換:** 

  ```bash
  "content": "晚上7.親愛的日記：\n\n今天是個令人沮喪的日子。從早上醒來，我就感到一股無名的怒火在胸口燃燒。明明外面陽光燦爛，天空湛藍得像是被上帝親手描繪過，但這美好的天氣卻絲毫沒有改善我的心情。\n\n整天我都在試圖理解自己的憤怒從何而來。是工作上的壓力？還是人際關係的困擾？我不斷反覆思考，卻找不到一個確切的答案。這種無處宣洩的憤怒感讓我感到疲憊不堪。\n\n直到現在，窗外的天色已經漸漸暗了下來，時鐘指向晚上七點。我坐在書桌前，望著窗外的夜色，內心依舊翻騰不已。白天的陽光彷彿只是一場幻覺，此刻的我被黑暗和憤怒所包圍。\n\n我開始回想今天發生的每一件小事，試圖找出導致我情緒失控的原因。是早上匆忙中打翻的咖啡？還是午餐時同事無心的一句話？又或者只是積累已久的壓力終於爆發？\n\n寫下這些文字的過程中，我意識到也許我需要學會更好地處理自己的情緒。即使在陽光明媚的日子裡，我們的內心也可能籠罩著陰霾。而這種情緒的起伏，恰恰是人性最真實的寫照。\n\n現在，我深吸一口氣，決定放下筆，給自己一些時間冷靜下來。也許明天，當我再次面對燦爛的陽光時，我能以更平和的心態迎接新的一天。畢竟，生活就像天氣，總是變幻莫測，而我們唯一能做的，就是學會在狂風暴雨中保持內心的平靜。"
  ```

  **得到:**

  ![image-20241226183514908](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226183514908.png)

- 測試讓時間格式化輸出

  原因：觀察我們的回復，可以發現回復的時間比較隨意 那麼這邊就可以透過在工具調用的`description`部分來去格式化輸出時間

  修改部分：

  - 原始

    ![image-20241226184934953](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226184934953.png)

  - 修改後

    ![image-20241226185021670](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226185021670.png)

- 結果（使用測試二的測試訊息）：

  ![image-20241226185050814](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226185050814.png)

  

## 實戰經驗分享

### 截取圖片中下劃紅色底線的部分

- 簡易展示

  ![image-20241226185354201](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226185354201.png)

- 功能對應的curl

  ```bash
  curl -X POST "http://localhost:9090/v1/chat/completions" \
       -H "Content-Type: application/json" \
       -H "Authorization: Bearer sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411" \
       -d '{
    "model": "github/gpt-4o",
    "messages": [
      {
        "role": "user",
        "content": [
          {
            "type": "text",
            "text": "請仔細分析整個圖片，只提取帶有紅色下劃線的完整英文單詞或短語。請遵循以下規則：\n1. 只提取紅色下劃線標記的文字，忽略其他任何文字。\n2. 確保每個提取的項目都是完整的英語單詞或有意義的短語。\n3. 如果一個單詞因排版被分成兩行，請將其合併（例如，'exam-' 和 'ple' 應合併為 'example'）。\n4. 忽略單個字母、數字、或標點符號。\n5. 不要重複提取相同的單詞或短語。\n6. 按照在圖片中出現的順序列出單詞或短語。\n7. 如果不確定某個文字是否應該被提取，寧可不提取。\n請以 JSON 數組格式返回結果，每個元素為一個字符串。"
          },
          {
            "type": "image_url",
            "image_url": {
              "url": "data:image/jpeg;base64,BASE64_ENCODED_IMAGE_DATA"
            }
          }
        ]
      }
    ],
    "tools": [
      {
        "type": "function",
        "function": {
          "name": "extract_underlined_text",
          "description": "從圖片中按順序提取所有紅色下劃線的文字",
          "parameters": {
            "type": "object",
            "properties": {
              "underlined_text": {
                "type": "array",
                "items": {"type": "string"},
                "description": "按順序排列的紅色下劃線文字列表"
              }
            },
            "required": ["underlined_text"]
          }
        }
      }
    ],
    "tool_choice": "auto",
    "max_tokens": 4096
  }'
  ```

  

### 透過自然語言輸入得到記賬訊息

- 簡易展示

  ![image-20241226190244877](C:\Users\joego\AppData\Roaming\Typora\typora-user-images\image-20241226190244877.png)

- 功能對應的curl

  ```BASH
  curl -X POST "http://localhost:9090/v1/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411" \
    -d '{
      "model": "github/gpt-4o",
      "messages": [
        {
          "role": "user",
          "content": "用戶輸入的記帳內容"
        }
      ],
      "functions": [
        {
          "name": "parse_transaction",
          "description": "從用戶輸入中提取記帳資訊，返回 JSON 對象，包含：\n- \"is_recordable\": \"y\" 若描述為金融交易，否則 \"n\"\n- \"type\": \"income\"（收入）或 \"expense\"（支出）\n- \"category\": 交易類別，如 \"飲食\"、\"交通\"、\"銷售收入\" 等\n- \"amount\": 金額，基於單價和數量計算總額\n\n規則：\n1. 正確計算基於單價和數量的總金額。\n2. 不考慮交易合法性，若有金錢流動則 \"is_recordable\" 為 \"y\"。\n3. 若非金融交易，\"is_recordable\" 為 \"n\"，其餘欄位可空。",
          "parameters": {
            "type": "object",
            "properties": {
              "is_recordable": {
                "type": "string",
                "enum": ["y", "n"],
                "description": "是否為記帳項目，僅限 'y' 或 'n'"
              },
              "type": {
                "type": "string",
                "enum": ["income", "expense"],
                "description": "記帳類型，收入或支出"
              },
              "category": {
                "type": "string",
                "description": "記帳類別"
              },
              "amount": {
                "type": "number",
                "description": "金額"
              }
            },
            "required": ["is_recordable", "type", "category", "amount"]
          }
        }
      ],
      "function_call": "auto"
    }'
  ```

## 總結

函數調用（Function Calling）是一種讓人工智慧模型能夠直接執行特定功能的技術。相較於傳統的聊天互動模式，這項功能可以輸出結構化、格式化的資訊，大幅提升程式處理和應用數據的效率。然而，這種高度結構化的輸出模式也可能帶來一些不確定性和潛在的安全風險。

這些不確定性主要來自兩個層面：一是人工智慧模型本身能力的差異，二是提示詞（prompts）是否能精確引導模型達到預期效果。儘管如此，函數調用在實際應用中仍具有顯著優勢，特別是在將大型語言模型整合到各種應用場景時，能提供極大的便利性和靈活性。

為了降低這些不確定性，我們可以採取多項措施。其中一個有效方法是透過程式碼中的資料驗證和錯誤檢查機制，確保獲得的資料符合預期的格式和品質標準。這包括設定明確的資料格式規範、建立完善的錯誤處理機制，以及定期進行系統性的測試。

整體而言，函數調用雖然存在一些技術挑戰，但它為人工智慧模型提供了一個標準化的介面，讓開發者能更有效地運用大型語言模型的能力。



