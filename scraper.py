import sys
import json
import os
import requests
from datetime import datetime, timedelta

def fetch_mackolik_data(date_str, mode):
    print(f"Maçkolik'ten veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    # Maçkolik'in arka plan veri sunucusu (Günlük maç listesi)
    # Bu adres, o günün tüm maçlarını ve oranlarını JSON olarak döndürür.
    url = f"https://vd.mackolik.com/livedata?date={date_str}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://www.mackolik.com/"
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status() # Hata varsa yakala
        
        raw_data = response.json()
        
        # Maçkolik'ten gelen devasa veriyi sadeleştiriyoruz
        matches = []
        # Gelen verinin yapısına göre (genelde 'data' veya 'matches' anahtarı altındadır)
        # burada gerekli filtrelemeyi yapacağız. Şimdilik ham veriyi alalım.
        
        if "data" in raw_data:
            for match in raw_data["data"]:
                # Sadece gerekli alanları çekelim
                match_info = {
                    "mac_id": match.get("id"),
                    "lig": match.get("leagueName"),
                    "ev_sahibi": match.get("homeTeamName"),
                    "misafir": match.get("awayTeamName"),
                    "mac_sonucu_oranlari": match.get("odds", {}).get("1x2", {}),
                    "skor": f"{match.get('homeScore', '')} - {match.get('awayScore', '')}" if mode == 'closing' else ""
                }
                matches.append(match_info)
                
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

    # Klasör yoksa oluştur ve dosyayı kaydet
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
