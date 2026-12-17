from fastapi import FastAPI, Request
from app.supabase_client import supabase
from app.rag_answer import answer_question, summarize_openfda_answer
from app.openfda_client import search_openfda_drug
from app.tools.drug_validator import validate_drug_name
from app.conversation_state import set_state, get_state, clear_state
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
