from openai import OpenAI
from app.config import OPENAI_API_KEY
from app.supabase_client import supabase
from app.openfda_client import search_openfda_drug

client = OpenAI(api_key=OPENAI_API_KEY)


def get_all_drugs():
    response = supabase.table("drugs").select("*").execute()
    return response.data


def build_context(drugs):
    context = ""

    for drug in drugs:
        context += f"""
藥名：{drug.get("drug_name")}
用途：{drug.get("usage")}
副作用：{drug.get("side_effects")}
注意事項：{drug.get("warnings", "")}
禁忌症：{drug.get("contraindications", "")}
交互作用：{drug.get("interactions", "")}
劑量：{drug.get("dosage", "")}
來源：{drug.get("source", "")}
---
"""

    return context


def answer_question(user_question: str) -> str:
    drugs = get_all_drugs()
    context = build_context(drugs)

    prompt = f"""
你是一位專業 AI 藥師助理。

請用繁體中文回答。

回答規則：
1. 回答簡潔易懂。
2. 不要直接貼大量英文。
3. 可使用藥學常識回答。
4. 不可取代醫師或藥師建議。

藥品資料：
{context}

使用者問題：
{user_question}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


def summarize_openfda_answer(user_question: str, drug_data: dict) -> str:

    prompt = f"""
請根據以下資料整理成繁體中文。

藥名：
{drug_data.get("drug_name")}

用途：
{drug_data.get("usage")}

副作用：
{drug_data.get("side_effects")}

禁忌症：
{drug_data.get("contraindications")}

交互作用：
{drug_data.get("interactions")}

劑量：
{drug_data.get("dosage")}

注意事項：
{drug_data.get("warnings")}
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    return response.choices[0].message.content