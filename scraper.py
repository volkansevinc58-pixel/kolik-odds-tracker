import sys
import json
import os
import requests
from datetime import datetime

def fetch_mackolik_data(date_str, mode):
    print(f"Maçkolik'ten veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    # Tarih formatını DD/MM/YYYY'ye çevir
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = dt.strftime("%d/%m/%Y")
    except:
        formatted_date = date_str 
    
    url = f"https://vd.mackolik.com/livedata?date={formatted_date}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.mackolik.com/"
    }

    try:
        response = requests.get(url, headers=headers, timeout=20)
        response.raise_for_status()
        
        raw_data = response.json()
        matches = []
        
        # "m" dizisi maçları içerir
        if isinstance(raw_data, dict) and "m" in raw_data:
            for row in raw_data["m"]:
                try:
                    # İndekslere göre veriyi ayıklıyoruz
                    ev_sahibi = row[2] if len(row) > 2 else None
                    misafir = row[4] if len(row) > 4 else None
                    
                    # Ertelenmiş maçları atla
                    if misafir == "Ert." or ev_sahibi is None or misafir is None:
                        continue
                    
                    # Durum kodunu kontrol et (0: Oynanmamış)
                    durum = row[5] if len(row) > 5 else 0
                    if durum == 9: # Ertelenmiş
                        continue

                    match_info = {
                        "mac_id": row[0] if len(row) > 0 else None,
                        "lig": row[26][1] if len(row) > 26 and isinstance(row[26], list) else None,
                        "lig_adi": row[26][3] if len(row) > 26 and isinstance(row[26], list) else None,
                        "saat": row[17] if len(row) > 17 else None,
                        "ev_sahibi": ev_sahibi,
                        "misafir": misafir,
                        "oran_1": row[19] if len(row) > 19 else None,
                        "oran_X": row[20] if len(row) > 20 else None,
                        "oran_2": row[21] if len(row) > 21 else None,
                    }
                    
                    if mode == 'closing' and len(row) > 7:
                        match_info["skor"] = f"{row[6]} - {row[7]}"
                    else:
                        match_info["skor"] = ""
                        
                    matches.append(match_info)
                except Exception as e:
                    continue
                
        final_data = {
            "date": date_str,
            "mode": mode,
            "status": "success",
            "match_count": len(matches),
            "matches": matches
        }

    except Exception as e:
        print(f"Hata oluştu: {e}")
        final_data = {
            "date": date_str,
            "mode": mode,
            "status": "error",
            "error_message": str(e),
            "matches": []
        }

    os.makedirs("data", exist_ok=True)
    filename = f"data/{date_str}_{mode}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    
    print(f"Başarıyla kaydedildi: {filename}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python scraper.py <TARIH> <MOD>")
        sys.exit(1)
        
    date_arg = sys.argv[1]
    mode_arg = sys.argv[2]
    
    fetch_mackolik_data(date_arg, mode_arg)
