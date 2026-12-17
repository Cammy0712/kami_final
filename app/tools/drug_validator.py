
from difflib import SequenceMatcher
from app.supabase_client import supabase


def normalize_name(name: str) -> str:
    return "".join(str(name or "").lower().split())


def get_drug_names():
    response = (
        supabase.table("drugs")
        .select("drug_name, aliases")
        .execute()
    )

    return response.data or []


def validate_drug_name(user_input: str) -> dict:
    query = normalize_name(user_input)

    if not query:
        return {
            "status": "invalid",
            "drug_name": None,
            "candidates": []
        }

    try:
        drugs = get_drug_names()

    except Exception as error:
        print(
            f"[Drug Validator] Database error: "
            f"{type(error).__name__}",
            flush=True
        )

        return {
            "status": "error",
            "drug_name": None,
            "candidates": []
        }

    exact_matches = set()
    candidates = {}

    for drug in drugs:
        drug_name = drug.get("drug_name")

        if not drug_name:
            continue

        aliases = drug.get("aliases") or []

        if isinstance(aliases, str):
            aliases = [aliases]

        names = [drug_name] + aliases

        for name in names:
            normalized = normalize_name(name)

            if not normalized:
                continue

            if query == normalized:
                exact_matches.add(drug_name)

            score = SequenceMatcher(
                None,
                query,
                normalized
            ).ratio()

            if score >= 0.5:
                candidates[drug_name] = max(
                    candidates.get(drug_name, 0),
                    score
                )

    if len(exact_matches) == 1:
        return {
            "status": "exact",
            "drug_name": next(iter(exact_matches)),
            "candidates": []
        }

    if len(exact_matches) > 1:
        return {
            "status": "ambiguous",
            "drug_name": None,
            "candidates": sorted(exact_matches)
        }

    ranked = sorted(
        candidates.items(),
        key=lambda item: item[1],
        reverse=True
    )

    if ranked:
        return {
            "status": "confirmation_required",
            "drug_name": None,
            "candidates": [
                name for name, score in ranked[:3]
            ]
        }

    return {
        "status": "not_found",
        "drug_name": None,
        "candidates": []
    }
