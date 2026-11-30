import sys
import json
import os
import requests
from datetime import datetime

def fetch_mackolik_data(date_str):
    print(f"Teşhis modu: Tarih={date_str}")
    
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = dt.strftime("%d/%m/%Y")
    except:
        formatted_date = date_str 
    
    url = f"https://vd.mackolik.com/livedata?date={formatted_date}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.mackolik.com/"
    }

    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        raw_data = response.json()
        
        # Sadece Fenerbahçe maçını bul
        target_match = None
        for row in raw_data.get("m", []):
            if len(row) > 2 and row[2] == "Fenerbahçe":
                target_match = row
                break
        
        if not target_match:
            print("Fenerbahçe maçı bulunamadı!")
            return

        # Tüm sütunları yazdır
        debug_data = {}
        for i, item in enumerate(target_match):
            debug_data[str(i)] = item
            
        final_data = {
            "date": date_str,
            "status": "debug",
            "fenerbahce_columns": debug_data
        }

    except Exception as e:
        final_data = {"status": "error", "error_message": str(e)}

    os.makedirs('data', exist_ok=True)
    filename = f"data/{date_str}_DEBUG_ALL.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    
    print(f"Kaydedildi: {filename}")

if __name__ == "__main__":
    fetch_mackolik_data(sys.argv[1])
