import requests


def search_openfda_drug(drug_name: str):
    url = "https://api.fda.gov/drug/label.json"

    params = {
        "search": f'openfda.generic_name:"{drug_name}"',
        "limit": 1
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    if response.status_code != 200:
        return None

    data = response.json()

    if "results" not in data:
        return None

    if len(data["results"]) == 0:
        return None

    result = data["results"][0]

    return {
        "drug_name": drug_name,

        "usage": result.get(
            "indications_and_usage",
            ["無資料"]
        )[0][:300],

        "side_effects": result.get(
            "adverse_reactions",
            ["無資料"]
        )[0][:300],

        "warnings": result.get(
            "warnings",
            ["無資料"]
        )[0][:300],

        "contraindications": result.get(
            "contraindications",
            ["無資料"]
        )[0][:300],

        "interactions": result.get(
            "drug_interactions",
            ["無資料"]
        )[0][:300],

        "dosage": result.get(
            "dosage_and_administration",
            ["無資料"]
        )[0][:300],

        "source": "openFDA"
    }