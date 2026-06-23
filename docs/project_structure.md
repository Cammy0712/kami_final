# Project Structure

## Overview

本專案為 AI 藥品資訊查詢與用藥提醒 LINE Bot，整合 OpenFDA、健保署藥品資料、OpenAI 與 Supabase，提供藥品查詢、AI 問答及用藥提醒服務。

---

## Directory Structure

```text
drug-linebot-rag/

├─ app/
├─ docs/
├─ knowledge/
├─ scripts/
├─ supabase/
├─ tests/

├─ README.md
├─ requirements.txt
├─ .env.example
└─ .gitignore
```

---

## app/

系統核心程式碼。

主要功能：

* LINE Bot Webhook
* FastAPI API
* AI 問答
* OpenFDA 查詢
* 健保署藥品查詢
* 用藥提醒推播

主要檔案：

```text
main.py
openfda_client.py
rag_answer.py
supabase_client.py
config.py
```

---

## docs/

專案文件與說明文件。

內容包括：

* 專案介紹
* 系統架構
* 功能規劃
* 資料來源
* 測試說明

---

## knowledge/

RAG 知識庫內容。

目前包含：

```text
beginner/
glossary/
drug_faq/
concepts/
disease/
planning/
risk/
```

知識文件總數超過 140 篇。

---

## scripts/

資料匯入與維護工具。

例如：

```text
import_nhi.py
```

用於匯入健保署藥品資料。

---

## supabase/

資料庫結構與設定。

主要內容：

```text
schema.sql
```

資料表：

* drugs
* nhi_drugs
* reminders

---

## tests/

系統測試文件。

包含：

```text
test_plan.md
```

測試項目：

* 藥品查詢
* 副作用查詢
* 禁忌症查詢
* 交互作用查詢
* AI 問答
* 用藥提醒

---

## README.md

GitHub 專案首頁說明。

提供：

* 專案介紹
* 功能說明
* 技術架構
* 安裝方式
* 資料來源

---

## Future Structure

未來規劃新增：

```text
knowledge/
└─ medication_guides/

app/
└─ router/

app/
└─ rag/
```

支援：

* PDF 仿單 RAG
* Skill Router
* 家屬照護通知
* 健康管理分析

```
```
