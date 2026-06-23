# RAG System Design

## Purpose

本系統透過 Retrieval-Augmented Generation（RAG）技術提升 AI 回答品質。

避免大型語言模型產生錯誤資訊（Hallucination）。

---

## Knowledge Sources

目前知識庫包含：

* Beginner
* Glossary
* Drug FAQ
* Concepts
* Disease
* Care Planning
* Risk
* Medication Guides

總計超過 140 篇醫療知識文件。

---

## Current Workflow

使用者問題

↓

OpenFDA

↓

健保署藥品資料

↓

OpenAI

↓

產生回答

---

## Future RAG Workflow

使用者問題

↓

Query Processing

↓

Knowledge Retrieval

↓

Relevant Documents

↓

OpenAI

↓

Grounded Answer

---

## Future PDF RAG

PDF 仿單

↓

Text Extraction

↓

Chunking

↓

Embedding

↓

Vector Database

↓

Similarity Search

↓

OpenAI

↓

Answer Generation

---

## Expected Benefits

* 提高回答準確率
* 降低 AI 幻覺問題
* 提供可追溯資訊來源
* 強化藥品查詢功能

---

## Future Development

* PDF Package Insert RAG
* Medical Guideline RAG
* Skill Router
* Multi-Agent Healthcare Assistant
