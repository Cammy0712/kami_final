# Drug LINE Bot RAG

藥品資訊查詢 LINE Bot，使用 FastAPI、Supabase、LINE Bot 與 OpenAI。

## Features

- LINE Bot 查詢藥品
- Supabase 儲存藥品資料
- 支援中文別名查詢
- 支援多筆藥品查詢
- 使用 OpenAI 做簡易 RAG 問答

## Run

```powershell
pip install -r requirements.txt
python -m uvicorn app.main:app --reload