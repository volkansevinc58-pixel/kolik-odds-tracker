import sys
import json
import os
import requests
from datetime import datetime, timedelta

def fetch_api_football(date_str, mode):
    print(f"API-Football'dan veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    api_key = os.environ.get("API_FOOTBALL_KEY")
    if not api_key:
        print("HATA: API_FOOTBALL_KEY bulunamadı!")
        return

    # API-Football'da tarih formatı YYYY-MM-DD
    # Ligleri ve maçları çekmek için önce fikstürleri alalım
    # Not: Ücretsiz plan sadece belirli ligleri kapsar, tümünü çekmek için parametreleri değiştirebiliriz.
    # Şimdilik sadece o günün tüm maçlarını çekmeye çalışalım.
    url = "https://v3.football.api-sports.io/fixtures"
    
    headers = {
        "x-rapidapi-host": "v3.football.api-sports.io",
        "x-rapidapi-key": api_key
    }
    
    params = {
        "date": date_str
    }

    try:
        response = requests.get(url, headers=headers, params=params, timeout=20)
        response.raise_for_status()
        data = response.json()
        
        matches = []
        
        # API-Football'dan gelen veriyi işle
        if "response" in data:
            for match in data["response"]:
                try:
                    fixture = match.get("fixture", {})
                    teams = match.get("teams", {})
                    goals = match.get("goals", {})
                    
                    # Takım isimleri
                    ev_sahibi = teams.get("home", {}).get("name")
                    misafir = teams.get("away", {}).get("name")
                    
                    # Skor (Eğer maç bittiyse)
                    skor_ev = goals.get("home")
                    skor_dep = goals.get("away")
                    skor = f"{skor_ev} - {skor_dep}" if skor_ev is not None and skor_dep is not None else ""
                    
                    match_info = {
                        "mac_id": fixture.get("id"),
                        "tarih": date_str,
                        "saat": fixture.get("date", "").split("T")[1][:5] if fixture.get("date") else "",
                        "ev_sahibi": ev_sahibi,
                        "misafir": misafir,
                        "lig": match.get("league", {}).get("name"),
                        "skor": skor
                    }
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
    filename = f"data/{date_str}_{mode}_api_football.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    
    print(f"Başarıyla kaydedildi: {filename}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python scraper.py <TARIH> <MOD>")
        sys.exit(1)
        
    date_arg = sys.argv[1]
    mode_arg = sys.argv[2]
    
    fetch_api_football(date_arg, mode_arg)
