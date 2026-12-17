from fastapi import FastAPI, Request
from app.supabase_client import supabase
from app.rag_answer import answer_question, summarize_openfda_answer
from app.openfda_client import search_openfda_drug
from app.tools.drug_validator import validate_drug_name
from app.conversation_state import set_state, get_state, clear_state
from app.task_workflow import task_workflow
import threading
import time
from datetime import datetime
from zoneinfo import ZoneInfo

from linebot.v3 import WebhookHandler
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    PushMessageRequest,
    TextMessage
)
from linebot.v3.webhooks import MessageEvent, TextMessageContent

from app.config import LINE_CHANNEL_ACCESS_TOKEN, LINE_CHANNEL_SECRET

app = FastAPI()

configuration = Configuration(access_token=LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

user_modes = {}

sent_reminders = set()

def reminder_worker():
    print("✅ reminder_worker 已啟動")

    while True:
        try:
            now = datetime.now(ZoneInfo("Asia/Taipei"))
            current_time = now.strftime("%H:%M")
            today = now.strftime("%Y-%m-%d")

            response = supabase.table("reminders").select("*").execute()
            reminders = response.data

            for reminder in reminders:
                reminder_time = str(reminder.get("reminder_time", ""))[:5]
                
                reminder_id = reminder.get("id")

                sent_key = f"{reminder_id}-{today}-{current_time}"

                if reminder_time == current_time and sent_key not in sent_reminders:
                    
                    print("開始推播")
                     
                    user_id = reminder.get("user_id")
                    drug_name = reminder.get("drug_name")
                    dosage = reminder.get("dosage")

                    msg = (
                        "⏰ 用藥提醒\n\n"
                        f"💊 藥品：{drug_name}\n"
                        f"💉 劑量：{dosage}\n"
                        f"🕒 時間：{current_time}\n\n"
                        "請依醫師或藥師指示服用。"
                    )

                    with ApiClient(configuration) as api_client:
                        line_bot_api = MessagingApi(api_client)

                        line_bot_api.push_message(
                            PushMessageRequest(
                                to=user_id,
                                messages=[
                                    TextMessage(text=msg)
                                ]
                            )
                        )
                        
                        print("✅ 已發送提醒")

                    sent_reminders.add(sent_key)

        except Exception as e:
            print("Reminder error:", e)

        time.sleep(30)


@app.on_event("startup")
def start_reminder_worker():
    thread = threading.Thread(target=reminder_worker, daemon=True)
    thread.start()
    
@app.get("/")
def home():
    return {"message": "Drug LINE Bot API is running"}


#@app.get("/drugs")
def get_drugs():
    response = supabase.table("drugs").select("*").execute()
    return response.data


#@app.get("/search/{drug_name}")
def search_drug(drug_name: str):
    data = search_drug_from_supabase(drug_name)

    if len(data) > 0:
        return data

    openfda_data = search_openfda_drug(drug_name)

    if openfda_data:
        return [openfda_data]

    return []


#@app.get("/ask")
def ask(q: str):
    answer = answer_question(q)
    return {"question": q, "answer": answer}


#@app.get("/reminders")
def get_reminders():
    response = supabase.table("reminders").select("*").execute()
    return response.data


#@app.get("/debug")
def debug():
    import os
    return {"supabase_url": os.getenv("SUPABASE_URL")}


#@app.post("/add_reminder")
def add_reminder(
    user_id: str,
    drug_name: str,
    dosage: str,
    reminder_time: str
):
    response = (
        supabase.table("reminders")
        .insert({
            "user_id": user_id,
            "drug_name": drug_name,
            "dosage": dosage,
            "reminder_time": reminder_time,
            "frequency": "Daily"
        })
        .execute()
    )

    return {"message": "提醒已新增", "data": response.data}


@app.post("/callback")
async def callback(request: Request):
    body = await request.body()
    signature = request.headers["X-Line-Signature"]

    handler.handle(body.decode(), signature)

    return "OK"

def search_drug_from_supabase(name: str):
    response = (
        supabase.table("drugs")
        .select("*")
        .or_(f"drug_name.eq.{name},aliases.ov.{{{name}}}")
        .execute()
    )

    return response.data

def search_nhi_drug(name: str):
    response = (
        supabase.table("nhi_drugs")
        .select("*")
        .or_(
            f"chinese_name.ilike.%{name}%,"
            f"english_name.ilike.%{name}%,"
            f"ingredient.ilike.%{name}%"
        )
        .limit(10)
        .execute()
    )

    return response.data


def insert_reminder(user_id: str, drug_name: str, reminder_time: str, dosage: str):
    response = (
        supabase.table("reminders")
        .insert({
            "user_id": user_id,
            "drug_name": drug_name,
            "dosage": dosage,
            "reminder_time": reminder_time,
            "frequency": "Daily"
        })
        .execute()
    )

    return response.data

def get_user_reminders(user_id: str):
    response = (
        supabase.table("reminders")
        .select("*")
        .eq("user_id", user_id)
        .order("reminder_time")
        .execute()
    )

    return response.data


def delete_reminder(user_id: str, reminder_id: int):

    if not user_id:
        raise ValueError("Missing user_id")

    response = (
        supabase.table("reminders")
        .delete()
        .eq("id", reminder_id)
        .eq("user_id", user_id)
        .execute()
    )

    return response.data


def format_drug_reply(drug: dict):
    return (
        f"💊 藥名：{drug.get('drug_name', '無資料')}\n\n"
        f"📌 用途：\n{drug.get('usage', '無資料')}\n\n"
        f"⚠️ 副作用：\n{drug.get('side_effects', '無資料')}\n\n"
        f"🚫 禁忌症：\n{drug.get('contraindications', '無資料')}\n\n"
        f"🔄 藥物交互作用：\n{drug.get('interactions', '無資料')}\n\n"
        f"💉 劑量建議：\n{drug.get('dosage', '無資料')}\n\n"
        f"📍 注意事項：\n{drug.get('warnings', '無資料')}\n\n"
        f"📚 資料來源：\n{drug.get('source', 'Supabase')}"
    )

def format_nhi_reply(drugs: list):
    replies = []
    seen = set()

    for drug in drugs:
        key = (
            drug.get("chinese_name", ""),
            drug.get("english_name", ""),
            drug.get("ingredient", "")
        )

        if key in seen:
            continue

        seen.add(key)

        replies.append(
            f"💊 健保署藥品資料\n\n"
            f"中文名稱：{drug.get('chinese_name', '無資料')}\n\n"
            f"英文名稱：{drug.get('english_name', '無資料')}\n\n"
            f"成分：{drug.get('ingredient', '無資料')}\n\n"
            f"劑型：{drug.get('dosage_form', '無資料')}\n\n"
            f"製造廠：{drug.get('manufacturer', '無資料')}"
        )

        if len(replies) >= 3:
            break

    return "\n\n──────────\n\n".join(replies)



def build_integrated_drug_reply(result: dict):

    status = result.get("status")
    data = result.get("data") or {}

    if status == "unverified":
        return (
            "🛡️ 藥品安全驗證\n\n"
            "目前未取得通過有效成分驗證的 "
            "OpenFDA 藥品資料。\n\n"
            "為避免提供錯誤資訊，"
            "小幫熊暫不產生 AI 藥品摘要。\n\n"
            "這不代表該藥品不存在，"
            "建議確認完整藥名及有效成分，"
            "或向醫師、藥師詢問。"
        )

    if status != "completed":
        return "目前無法完成藥品查詢，請稍後再試。"

    drug_name = data.get("drug_name")
    openfda_data = data.get("drug_data") or {}
    validation = openfda_data.get("validation") or {}

    if (
        not drug_name
        or validation.get("status") != "matched"
        or validation.get("safe_to_use") is not True
        or not openfda_data.get("active_ingredients")
    ):
        return (
            "🛡️ 藥品資料未通過安全驗證，"
            "暫不提供 AI 藥品摘要。"
        )

    reply_parts = []

    try:
        nhi_data = search_nhi_drug(drug_name) or []

        if nhi_data:
            reply_parts.append(
                format_nhi_reply(nhi_data)
            )

    except Exception as error:
        print(
            f"[NHI Query] {type(error).__name__}",
            flush=True
        )

    print(
        "[Drug Query] Workflow verified source accepted",
        flush=True
    )

    ai_summary = summarize_openfda_answer(
        drug_name,
        openfda_data
    )

    reply_parts.append(
        "🤖 AI 藥品摘要\n\n"
        f"{ai_summary}"
    )

    return "\n\n====================\n\n".join(
        reply_parts
    )




    nhi_data = search_nhi_drug(user_text) or []

    reply_parts = []

    if nhi_data:
        reply_parts.append(
            format_nhi_reply(nhi_data)
        )

    openfda_data = search_openfda_drug(user_text)

    validation = (
        openfda_data.get("validation") or {}
        if openfda_data else {}
    )

    if (
        openfda_data
        and validation.get("status") == "matched"
        and validation.get("safe_to_use") is True
    ):

        print(
            "[Drug Query] Verified source accepted",
            flush=True
        )

        ai_summary = summarize_openfda_answer(
            user_text,
            openfda_data
        )

        reply_parts.append(
            "🤖 AI 藥品摘要\n\n"
            f"{ai_summary}"
        )

    else:

        print(
            "[Drug Query] No verified source",
            flush=True
        )

        reply_parts.append(
            "🛡️ 藥品安全驗證\n\n"
            "目前未取得通過有效成分驗證的 "
            "OpenFDA 藥品資料。\n\n"
            "為避免提供錯誤資訊，"
            "小幫熊暫不產生 AI 藥品摘要。\n\n"
            "這不代表該藥品不存在，"
            "建議確認完整藥名及有效成分，"
            "或向醫師、藥師詢問。"
        )

    return (
        "\n\n====================\n\n"
        .join(reply_parts)
    )

def candidate_message(candidates):
    lines = ["🐻 找到相似藥品，請確認：", ""]
    lines.extend(f"{i}. {name}" for i, name in enumerate(candidates, 1))
    lines.append(f"{len(candidates) + 1}. 以上皆非")
    lines.append("\n請輸入編號，或輸入「取消」。")
    return "\n".join(lines)


def confirmed_drug_reply(name):

    try:

        result = task_workflow.execute_drug_query(name)

        if result.get("status") in (
            "completed",
            "unverified"
        ):
            return build_integrated_drug_reply(result)

        return (
            "目前無法確認所選藥品，"
            "請重新輸入完整藥名。"
        )

    except Exception as error:

        print(
            f"[Drug Query] {type(error).__name__}",
            flush=True
        )

        return "目前無法完成藥品查詢，請稍後再試。"

    try:
        return build_integrated_drug_reply(name)
    except Exception as error:
        print(f"[Drug Query] {type(error).__name__}", flush=True)
        return "目前無法完成藥品查詢，請稍後再試。"


def handle_drug_query(user_id, user_text):

    try:

        result = task_workflow.execute_drug_query(
            user_text
        )

        status = result.get("status")
        data = result.get("data") or {}

        print(
            f"[Drug Query] Workflow status: {status}",
            flush=True
        )

        if status in ("completed", "unverified"):
            return build_integrated_drug_reply(result)

        if status == "confirmation_required":

            candidates = data.get("candidates") or []

            if candidates:

                set_state(
                    user_id,
                    "drug_query",
                    "awaiting_confirmation",
                    {"candidates": candidates}
                )

                return candidate_message(candidates)

            return "請重新輸入完整藥品名稱。"

        if status == "not_found":

            return (
                "目前藥名驗證資料庫找不到符合的藥品。"
                "請確認藥袋上的名稱或英文成分後重新輸入。"
                "這不代表該藥品不存在。"
            )

        if not user_text.strip():
            return "請輸入藥品名稱。"

        return (
            "目前無法完成藥品驗證或查詢，"
            "請稍後再試。"
        )

    except Exception as error:

        print(
            f"[Drug Query] {type(error).__name__}",
            flush=True
        )

        return "目前無法完成藥品查詢，請稍後再試。"

    result = validate_drug_name(user_text)
    status = result["status"]
    print(f"[Drug Validator] Status: {status}", flush=True)
    if status == "exact":
        return confirmed_drug_reply(result["drug_name"])
    if status in ("ambiguous", "confirmation_required"):
        candidates = result["candidates"]
        if candidates:
            set_state(user_id, "drug_query", "awaiting_confirmation",
                      {"candidates": candidates})
            return candidate_message(candidates)
    if status == "error":
        return "目前無法驗證藥品名稱，請稍後再試。"
    return "目前藥名驗證資料庫找不到符合的藥品。請確認藥袋上的名稱或英文成分後重新輸入。這不代表該藥品不存在。"


def handle_drug_confirmation(user_id, user_text, state):
    candidates = state["data"]["candidates"]
    if user_text == "取消":
        clear_state(user_id)
        return "已取消查詢。"
    if user_text == str(len(candidates) + 1):
        clear_state(user_id)
        return "請重新輸入藥袋上的藥品名稱。"
    for i, name in enumerate(candidates, 1):
        if user_text == str(i):
            clear_state(user_id)
            return confirmed_drug_reply(name)
    return candidate_message(candidates)


@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    user_text = event.message.text.strip()
    user_id = event.source.user_id
    parts = user_text.split()

    menu_commands = {
        "🔍藥品查詢", "⚠️副作用查詢", "🚫禁忌症查詢",
        "🔄交互作用查詢", "⏰用藥提醒", "🤖AI藥師問答"
    }
    if user_text in menu_commands:
        clear_state(user_id)

    state = get_state(user_id)

    if user_text == "取消":
        clear_state(user_id)
        msg = "已取消目前的查詢。"

    elif state and state["task"] == "drug_query" and state["step"] == "awaiting_confirmation":
        msg = handle_drug_confirmation(user_id, user_text, state)

    elif user_text == "🔍藥品查詢":
        user_modes[user_id] = "drug"

        msg = (
            "🔍 藥品查詢\n\n"
            "請輸入藥品名稱\n\n"
            "例如：\n"
            "阿莫西林\n"
            "Metformin\n"
            "Ibuprofen"
        )

    elif user_text == "⚠️副作用查詢":
        user_modes[user_id] = "side_effect"

        msg = (
            "⚠️ 副作用查詢\n\n"
            "請輸入藥品名稱\n\n"
            "例如：\n"
            "布洛芬\n"
            "Metformin"
        )

    elif user_text == "🚫禁忌症查詢":
        user_modes[user_id] = "contra"

        msg = (
            "🚫 禁忌症查詢\n\n"
            "請輸入藥品名稱\n\n"
            "例如：\n"
            "Metformin"
        )

    elif user_text == "🔄交互作用查詢":
        user_modes[user_id] = "interaction"

        msg = (
            "🔄 藥物交互作用查詢\n\n"
            "請輸入兩種藥品\n\n"
            "例如：\n"
            "Warfarin Aspirin"
        )

    elif user_text == "⏰用藥提醒":
        user_modes[user_id] = "reminder"

        msg = (
            "⏰ 用藥提醒設定\n\n"
            "請輸入：\n"
            "藥名 時間 劑量\n\n"
            "例如：\n"
            "阿莫西林 20:00 500mg\n\n"
            "查看已設定提醒請輸入：\n"
            "📋我的提醒"
        )

    elif user_text == "🤖AI藥師問答":
        user_modes[user_id] = "ai"

        msg = (
            "🤖 AI藥師問答\n\n"
            "請直接輸入問題\n\n"
            "例如：\n"
            "Metformin是什麼？\n"
            "布洛芬有什麼副作用？\n"
            "阿莫西林可以治感冒嗎？"
        )
        
    elif user_text in ["我的提醒", "📋我的提醒", "📋 我的提醒"]:
        reminders = get_user_reminders(user_id)

        if len(reminders) == 0:
            msg = (
                "📋 我的用藥提醒\n\n"
                "目前沒有設定提醒。"
            )
        else:
            lines = ["📋 我的用藥提醒\n"]

            for index, reminder in enumerate(reminders, start=1):
                lines.append(
                    f"{index}. 💊 {reminder.get('drug_name')}\n"
                    f"   💉 劑量：{reminder.get('dosage')}\n"
                    f"   ⏰ 時間：{str(reminder.get('reminder_time'))[:5]}\n"
                )

            msg = (
                "\n".join(lines)
                + "\n\n🗑️ 刪除提醒請輸入：\n刪除提醒 編號"
            )

    elif user_text.startswith("刪除提醒"):

        reminders = get_user_reminders(user_id)

        try:
            delete_number = user_text.replace("刪除提醒", "").strip()
            index = int(delete_number) - 1

            if index < 0 or index >= len(reminders):
                msg = "❌ 找不到該提醒編號"

            else:
                reminder_id = reminders[index]["id"]

                                                deleted = delete_reminder(user_id, reminder_id)
                if not deleted:
                    raise ValueError("Reminder not deleted")
                if not deleted:
                    raise ValueError("Reminder not deleted")

                remain = get_user_reminders(user_id)

                if len(remain) == 0:
                    msg = (
                        "✅ 提醒已刪除\n\n"
                        "目前已沒有任何提醒。"
                    )
                else:
                    lines = [
                        "✅ 提醒已刪除\n",
                        "📋 目前剩餘提醒：\n"
                    ]

                    for i, r in enumerate(remain, start=1):
                        lines.append(
                            f"{i}. 💊 {r.get('drug_name')} "
                            f"{str(r.get('reminder_time'))[:5]}"
                        )

                    msg = "\n".join(lines)

        except:
            msg = (
                "請輸入正確格式\n\n"
                "例如：\n"
                "刪除提醒 1\n"
                "或：\n"
                "刪除提醒1"
            )
            
    elif user_modes.get(user_id, "ai") == "reminder" and len(parts) == 3 and ":" in parts[1]:
        drug_input = parts[0]
        reminder_time = parts[1]
        dosage = parts[2]

        drug_data = search_drug_from_supabase(drug_input)

        if len(drug_data) > 0:
            drug_name = drug_data[0]["drug_name"]
        else:
            openfda_data = search_openfda_drug(drug_input)

            if openfda_data:
                drug_name = openfda_data["drug_name"]
            else:
                drug_name = drug_input

        insert_reminder(
            user_id=user_id,
            drug_name=drug_name,
            reminder_time=reminder_time,
            dosage=dosage
        )

        msg = (
            "✅ 已設定提醒\n\n"
            f"💊 藥品：{drug_name}\n"
            f"💉 劑量：{dosage}\n"
            f"⏰ 時間：{reminder_time}\n"
            "📅 頻率：每天\n\n"
            "提醒：請依醫師或藥師指示服用。"
        )

    else:
        current_mode = user_modes.get(user_id, "ai")

        if current_mode == "drug":
            msg = handle_drug_query(user_id, user_text)

        elif current_mode == "side_effect":
            msg = answer_question(
                f"請只回答 {user_text} 的常見副作用，請用條列式簡短回答。"
            )

        elif current_mode == "contra":
            msg = answer_question(
                f"請只回答 {user_text} 的禁忌症與哪些人不適合使用，請用條列式簡短回答。"
            )

        elif current_mode == "interaction":
            msg = answer_question(
                f"請分析以下藥物是否可能有交互作用：{user_text}。請用繁體中文簡短回答。"
            )

        elif current_mode == "reminder":
            msg = (
                "請用以下格式輸入：\n\n"
                "藥名 時間 劑量\n\n"
                "例如：\n"
                "阿莫西林 20:00 500mg"
            )

        else:
            msg = answer_question(user_text)

    with ApiClient(configuration) as api_client:
        line_bot_api = MessagingApi(api_client)

        line_bot_api.reply_message(
            ReplyMessageRequest(
                reply_token=event.reply_token,
                messages=[
                    TextMessage(text=msg)
                ]
            )
        )
