
from app.skill_loader import load_skill


SKILL_REGISTRY = {
    "drug_query": [
        "藥品", "藥物", "用途", "功效", "藥名"
    ],
    "side_effect": [
        "副作用", "不良反應", "過敏"
    ],
    "contraindication": [
        "禁忌", "禁忌症", "不能吃", "孕婦"
    ],
    "interaction": [
        "交互作用", "一起吃", "混合服用", "併用"
    ],
    "medication_reminder": [
        "提醒", "吃藥時間", "用藥提醒"
    ],
    "ai_consultation": [
        "諮詢", "健康問題", "問藥"
    ]
}


def select_skill(user_question: str) -> str:
    text = user_question.strip().lower()

    priority = [
        "medication_reminder",
        "interaction",
        "contraindication",
        "side_effect",
        "ai_consultation",
        "drug_query"
    ]

    for skill_name in priority:
        keywords = SKILL_REGISTRY[skill_name]

        if any(keyword in text for keyword in keywords):
            return skill_name

    return "drug_query"


def get_skill(user_question: str):
    skill_name = select_skill(user_question)

    try:
        skill_content = load_skill(skill_name)

        if not skill_content:
            raise ValueError("Skill is empty")

    except FileNotFoundError:
        skill_name = "drug_query"
        skill_content = load_skill(skill_name)

    return skill_name, skill_content
