
import re
import unicodedata


INGREDIENT_ALIASES = {
    "amoxicillin": "amoxicillin",
    "amoxycillin": "amoxicillin",
    "amoxicillin trihydrate": "amoxicillin",
    "amoxycillin trihydrate": "amoxicillin",
    "阿莫西林": "amoxicillin",

    "clavulanate potassium": "clavulanic acid",
    "potassium clavulanate": "clavulanic acid",
    "clavulanic acid": "clavulanic acid",
    "克拉維酸鉀": "clavulanic acid",

    "acetaminophen": "acetaminophen",
    "paracetamol": "acetaminophen",
    "乙醯胺酚": "acetaminophen",

    "aspirin": "aspirin",
    "acetylsalicylic acid": "aspirin",
    "阿斯匹靈": "aspirin",

    "ibuprofen": "ibuprofen",
    "布洛芬": "ibuprofen",

    "metformin": "metformin",
    "metformin hydrochloride": "metformin",
    "metformin hcl": "metformin"
}


def normalize_ingredient(name: str) -> str:
    if not isinstance(name, str):
        return ""

    text = unicodedata.normalize("NFKC", name)
    text = text.lower().strip()

    text = re.sub(r"[()]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return INGREDIENT_ALIASES.get(text, text)


def normalize_ingredients(ingredients) -> set:
    if not isinstance(ingredients, (list, tuple)):
        return set()

    if not ingredients:
        return set()

    if any(
        not isinstance(item, str) or not item.strip()
        for item in ingredients
    ):
        return set()

    return {
        normalize_ingredient(item)
        for item in ingredients
    }


def validate_ingredients(
    expected_ingredients,
    source_ingredients
) -> dict:

    expected = normalize_ingredients(
        expected_ingredients
    )

    actual = normalize_ingredients(
        source_ingredients
    )

    result = {
        "status": "unverified",
        "safe_to_use": False,
        "expected": sorted(expected),
        "actual": sorted(actual),
        "missing": sorted(expected - actual),
        "unexpected": sorted(actual - expected),
        "reason": ""
    }

    if not expected or not actual:
        result["reason"] = (
            "缺少完整成分資料，無法驗證。"
        )

    elif expected == actual:
        result["status"] = "matched"
        result["safe_to_use"] = True
        result["reason"] = "有效成分一致。"

    elif expected < actual:
        result["status"] = "combination_mismatch"
        result["reason"] = (
            "來源含有額外有效成分，"
            "不可混用單方與複方藥品資訊。"
        )

    else:
        result["status"] = "ingredient_mismatch"
        result["reason"] = "有效成分不一致。"

    print(
        f"[Drug Safety Validator] "
        f"Status: {result['status']}",
        flush=True
    )

    return result

