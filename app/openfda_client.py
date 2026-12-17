
import requests

from app.tools.drug_safety_validator import (
    validate_ingredients
)


OPENFDA_URL = "https://api.fda.gov/drug/label.json"


def extract_text(result, field):
    values = result.get(field, [])

    if not isinstance(values, list):
        return "無資料"

    texts = [
        value.strip()
        for value in values
        if isinstance(value, str) and value.strip()
    ]

    return "\n".join(texts) if texts else "無資料"


def search_openfda_drug(
    drug_name: str,
    expected_ingredients=None
):
    drug_name = drug_name.strip()

    if not drug_name:
        return None

    if expected_ingredients is None:
        expected_ingredients = [drug_name]

    escaped_name = (
        drug_name
        .replace("\\", "\\\\")
        .replace('"', '\\"')
    )

    params = {
        "search": (
            f'openfda.generic_name:"{escaped_name}"'
            f' OR openfda.substance_name:"{escaped_name}"'
        ),
        "limit": 20
    }

    try:
        response = requests.get(
            OPENFDA_URL,
            params=params,
            timeout=10
        )

        if response.status_code == 404:
            print(
                "[OpenFDA] No results found",
                flush=True
            )
            return None

        response.raise_for_status()
        data = response.json()

    except (requests.RequestException, ValueError) as error:
        print(
            f"[OpenFDA] Error: {type(error).__name__}",
            flush=True
        )
        return None

    results = data.get("results", [])

    if not isinstance(results, list):
        return None

    print(
        f"[OpenFDA] Retrieved: {len(results)} records",
        flush=True
    )

    for index, result in enumerate(results, start=1):

        if not isinstance(result, dict):
            continue

        metadata = result.get("openfda") or {}

        if not isinstance(metadata, dict):
            continue

        ingredients = metadata.get(
            "substance_name", []
        )

        validation = validate_ingredients(
            expected_ingredients,
            ingredients
        )

        if not validation["safe_to_use"]:
            print(
                f"[OpenFDA] Rejected record {index}: "
                f"{validation['status']}",
                flush=True
            )
            continue

        generic_names = metadata.get(
            "generic_name", []
        )

        brand_names = metadata.get(
            "brand_name", []
        )

        label_id = result.get("set_id", "")

        source_url = (
            "https://dailymed.nlm.nih.gov/"
            f"dailymed/drugInfo.cfm?setid={label_id}"
            if label_id else OPENFDA_URL
        )

        print(
            f"[OpenFDA] Accepted record {index}",
            flush=True
        )

        return {
            "drug_name": (
                ", ".join(generic_names)
                if generic_names else drug_name
            ),

            "brand_names": brand_names,

            "active_ingredients": ingredients,

            "usage": extract_text(
                result, "indications_and_usage"
            ),

            "side_effects": extract_text(
                result, "adverse_reactions"
            ),

            "warnings": extract_text(
                result, "warnings"
            ),

            "contraindications": extract_text(
                result, "contraindications"
            ),

            "interactions": extract_text(
                result, "drug_interactions"
            ),

            "dosage": extract_text(
                result, "dosage_and_administration"
            ),

            "boxed_warning": extract_text(
                result, "boxed_warning"
            ),

            "validation": validation,

            "label_id": label_id,

            "effective_time": result.get(
                "effective_time", ""
            ),

            "source": "openFDA",

            "source_url": source_url
        }

    print(
        "[OpenFDA] No ingredient-matched records",
        flush=True
    )

    return None
