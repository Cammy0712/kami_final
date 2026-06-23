# System Architecture

## Overall Architecture

```text
User
 ↓
LINE Bot
 ↓
FastAPI Backend
 ↓
Query Processing
 ↓
Knowledge Retrieval
 ↓
AI Response Generation
 ↓
LINE Reply
```

---

## System Components

### LINE Bot

負責接收使用者訊息與傳送回覆。

功能：

* Rich Menu
* 用藥提醒
* 查詢介面

---

### FastAPI Backend

系統核心服務。

負責：

* Webhook 處理
* API 管理
* 資料查詢

---

### OpenFDA Service

提供：

* 藥品資訊
* 副作用資料
* 用藥警示

---

### Taiwan NHI Database

提供：

* 健保藥品資料
* 藥品代碼
* 成分資訊

---

### AI Service

使用 OpenAI API。

功能：

* AI 問答
* 藥品摘要生成
* 用藥建議

---

### Supabase

儲存：

* 用藥提醒
* 使用者設定
* 藥品資料

---

### Knowledge Base

知識庫包含：

* Beginner
* Glossary
* Drug FAQ
* Concepts
* Disease
* Care Planning
* Risk
* Medication Guides

總計超過 140 篇知識文件。

---

## Future Architecture

規劃新增：

### PDF Package Insert RAG

PDF 仿單

↓

Text Extraction

↓

Chunking

↓

Embedding

↓

Vector Search

↓

AI Answer

---

### Skill Router

使用者問題

↓

Intent Classification

↓

Drug Query

Side Effect Query

Interaction Query

AI Q&A

---

### Family Care Mode

長者

↓

用藥提醒

↓

家屬通知

↓

健康追蹤
