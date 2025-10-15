import sys
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import base64
import json
import sqlite3
import re
import logging
from typing import List, Dict, Any
import io

# 設置日誌記錄，使用 utf-8 編碼
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("accounting.log", encoding='utf-8'),  # 設定文件輸出使用 utf-8
        logging.StreamHandler(sys.stdout)  # 讓控制台輸出也能支持 utf-8
    ]
)

# 為了讓 StreamHandler 支持 utf-8，重新包裝 sys.stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 您的 API Key 和模型相關設置
API_KEY = 'sk-wfOfFuCnk9iFK3cYAb39901227B447Bd83A215B5CcB63411'  # 請確保安全存儲您的 API Key
BASE_URL = 'http://localhost:9090'
MODEL_NAME = "github/gpt-4o"

# 建立具有重試機制的會話
def create_session_with_retries() -> requests.Session:
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session = requests.Session()
    session.mount('http://', HTTPAdapter(max_retries=retries))
    session.mount('https://', HTTPAdapter(max_retries=retries))
    return session

# 初始化資料庫
def initialize_database(db_path: str = 'expenses.db'):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        # 創建類別表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE
            )
        ''')
        # 創建交易表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT,
                type TEXT,
                amount REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category) REFERENCES categories(name)
            )
        ''')
        conn.commit()
        logging.info("資料庫初始化成功。")
        return conn, cursor
    except sqlite3.Error as e:
        logging.error(f"初始化資料庫失敗: {e}")
        raise

# 解析用戶輸入
def parse_user_input(http: requests.Session, user_input: str) -> Dict[str, Any]:
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {API_KEY}"
    }
    
    # 定義函數調用的schema
    function_schema = {
        "name": "parse_transaction",
        "description": """
從用戶輸入中提取記帳資訊，返回 JSON 對象，包含：
- "is_recordable": "y" 若描述為金融交易，否則 "n"
- "type": "income"（收入）或 "expense"（支出）
- "category": 交易類別，如 "飲食"、"交通"、"銷售收入" 等
- "amount": 金額，基於單價和數量計算總額

規則：
1. 正確計算基於單價和數量的總金額。
2. 不考慮交易合法性，若有金錢流動則 "is_recordable" 為 "y"。
3. 若非金融交易，"is_recordable" 為 "n"，其餘欄位可空。
""",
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

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {
                "role": "user",
                "content": user_input
            }
        ],
        "functions": [function_schema],
        "function_call": "auto"
    }

    try:
        response = http.post(f"{BASE_URL}/v1/chat/completions", headers=headers, json=payload, timeout=180)
        response.raise_for_status()
        data = response.json()

        message = data['choices'][0]['message']
        if 'function_call' in message:
            function_call = message['function_call']
            arguments = json.loads(function_call['arguments'])
            logging.info(f"成功解析輸入: {arguments}")
            return arguments
        else:
            logging.warning("模型未能解析輸入。")
            return {}
    except requests.exceptions.RequestException as e:
        logging.error(f"請求失敗: {e}")
        return {}
    except json.JSONDecodeError:
        logging.error("解析 JSON 失敗。")
        return {}
    except KeyError as e:
        logging.error(f"響應格式不正確，缺少鍵: {e}")
        return {}
    except Exception as e:
        logging.error(f"未知錯誤發生: {e}")
        return {}

# 判斷是否需要添加新類別
def check_and_add_category(category: str, cursor) -> bool:
    try:
        cursor.execute('SELECT id FROM categories WHERE name = ?', (category,))
        result = cursor.fetchone()
    
        if not result:
            cursor.execute('INSERT INTO categories (name) VALUES (?)', (category,))
            logging.info(f"添加新類別: {category}")
            return True  # 添加了新類別
        logging.info(f"類別已存在: {category}")
        return False  # 類別已存在
    except sqlite3.Error as e:
        logging.error(f"檢查或添加類別失敗: {e}")
        return False

# 將記錄存入資料庫
def record_transaction(category: str, trans_type: str, amount: float, cursor):
    try:
        cursor.execute('''
            INSERT INTO transactions (category, type, amount)
            VALUES (?, ?, ?)
        ''', (category, trans_type, amount))
        logging.info(f"記錄交易: 類別={category}, 類型={trans_type}, 金額={amount}")
    except sqlite3.Error as e:
        logging.error(f"記錄交易失敗: {e}")

# 處理用戶輸入
def process_user_input(user_input: str, http: requests.Session, cursor, conn):
    logging.info(f"處理用戶輸入: '{user_input}'")
    transaction = parse_user_input(http, user_input)
    
    if not transaction:
        logging.warning("無法解析輸入，跳過此項目。")
        return
    
    is_recordable = transaction.get('is_recordable', 'n').lower()
    
    if is_recordable == 'y':
        trans_type = transaction.get('type', '').lower()
        category = transaction.get('category', '').strip()
        amount = transaction.get('amount', 0.0)
        
        # 驗證解析的資料
        if not isinstance(is_recordable, str) or is_recordable not in ['y', 'n']:
            logging.warning(f"無效的 'is_recordable' 值: {is_recordable}")
            return
        if trans_type not in ['income', 'expense']:
            logging.warning(f"無效的 'type' 值: {trans_type}")
            return
        if not category or not isinstance(category, str):
            logging.warning(f"無效的 'category' 值: {category}")
            return
        if not isinstance(amount, (int, float)) or amount <= 0:
            logging.warning(f"無效的 'amount' 值: {amount}")
            return
        
        # 判斷是否需要添加新類別
        is_new_category = check_and_add_category(category, cursor)
        
        # 將記錄存入資料庫
        record_transaction(category, trans_type, amount, cursor)
        try:
            conn.commit()
            logging.info("交易記錄提交成功。")
        except sqlite3.Error as e:
            logging.error(f"提交交易記錄失敗: {e}")
            return
        
        # 輸出結果
        if is_new_category:
            print("是，已添加新類別。")
        else:
            print("否，維持原來類別。")
        
        print(f"已記錄：類別={category}, 類型={'收入' if trans_type == 'income' else '支出'}, 金額={amount}元。")
    else:
        print("此輸入不屬於記帳項目。")
        logging.info("此輸入不屬於記帳項目。")

# 主函數
def main():
    try:
        # 初始化資料庫
        conn, cursor = initialize_database()
        
        # 建立會話
        http = create_session_with_retries()
        
        logging.info("應用程式已啟動。")
        
        # 循環接受用戶輸入
        while True:
            user_input = input("請輸入記帳內容（或輸入 'exit' 離開）：")
            if user_input.lower() == 'exit':
                logging.info("收到退出指令，正在關閉應用程式。")
                break
            process_user_input(user_input, http, cursor, conn)
        
    except Exception as e:
        logging.critical(f"應用程式發生致命錯誤: {e}", exc_info=True)
    finally:
        try:
            conn.close()
            logging.info("資料庫連接已關閉。")
        except Exception as e:
            logging.error(f"關閉資料庫連接時失敗: {e}")

if __name__ == "__main__":
    main()
