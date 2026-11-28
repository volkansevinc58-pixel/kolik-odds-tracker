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
    
    # Doğru API adresi (oranlar da burada)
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
        # Maçkolik verisi: {"m": [[...], [...], ...]} şeklinde gelir
        # Sütun sırası: id, takımlar, durum, skor, saat, 1/X/2 oranları, tarih, lig
        if isinstance(raw_data, dict) and "m" in raw_data:
            for row in raw_data["m"]:
                try:
                    # row[5] = ev sahibi, row[6] = misafir (önceki denemede 9 ve "Ert." gelmişti, 
                    # bu sefer doğru sütunları kullanıyoruz)
                    # Oranlar genellikle row[9], row[10], row[11] civarında olabilir.
                    # Şimdilik tüm row'u kaydedelim, sonra doğru sütunları buluruz.
                    match_info = {
                        "mac_id": row[0] if len(row) > 0 else None,
                        "ev_sahibi": row[5] if len(row) > 5 else None,
                        "misafir": row[6] if len(row) > 6 else None,
                        "skor": row[7] if mode == 'closing' and len(row) > 7 else "",
                        "ham_veri": row  # Tüm sütunları kaydet, doğru oranları sonra ayıklarız
                    }
                    if match_info["ev_sahibi"] and isinstance(match_info["ev_sahibi"], str) and match_info["ev_sahibi"] != "Ert.":
                        matches.append(match_info)
                except Exception as inner_e:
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
