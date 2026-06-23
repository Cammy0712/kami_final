import pandas as pd
from app.supabase_client import supabase

CSV_PATH = r"C:\Users\User\Downloads\A21030000I-E41001-001.csv"

df = pd.read_csv(CSV_PATH, encoding="utf-8-sig")

df = df.fillna("")

records = []

for _, row in df.iterrows():
    records.append({
        "drug_code": str(row.get("藥品代號", "")),
        "english_name": str(row.get("藥品英文名稱", "")),
        "chinese_name": str(row.get("藥品中文名稱", "")),
        "ingredient": str(row.get("成分", "")),
        "dosage_form": str(row.get("劑型", "")),
        "manufacturer": str(row.get("製造廠名稱", "")),
        "source": "NHI 健保署藥品資料"
    })

batch_size = 500

for i in range(0, len(records), batch_size):
    batch = records[i:i + batch_size]

    supabase.table("nhi_drugs").insert(batch).execute()

    print(f"已匯入 {i + len(batch)} / {len(records)} 筆")

print("✅ 健保藥品資料匯入完成")