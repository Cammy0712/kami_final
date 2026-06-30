# 專案製作流程（Project Development Process）

## 一、專案發想

由於許多民眾面對藥品資訊、用藥方式及副作用時，常因資訊分散或專業術語而難以理解，因此希望建立一套結合 AI 與醫療知識的智慧用藥系統，提供更便利的查詢與提醒服務。

---

## 二、需求分析

主要功能：

- 藥品資訊查詢
- 副作用查詢
- 禁忌症查詢
- 藥物交互作用查詢
- AI 智慧問答
- 用藥提醒

---

## 三、系統架構設計

使用：

- LINE Messaging API
- FastAPI
- OpenAI API
- OpenFDA API
- Supabase
- Python

---

## 四、醫療知識庫建立

建立超過 140 篇醫療知識文件，包括：

- Beginner
- Drug FAQ
- Disease
- Medication Guides
- Glossary
- Care Planning
- Risk

---

## 五、AI 問答流程

使用者

↓

LINE Bot

↓

FastAPI

↓

OpenFDA / 知識庫

↓

OpenAI

↓

LINE 回覆

---

## 六、資料庫設計

Supabase 建立：

- 使用者資料
- 用藥提醒
- 提醒時間
- 藥品資訊

---

## 七、系統測試

完成：

- API 測試
- LINE Bot 測試
- AI 回答測試
- 用藥提醒測試

---

## 八、未來發展

- 藥品仿單 RAG
- Skill Router
- 智慧照護功能
- PDF 仿單知識庫