import sys
import json
import os
import requests

def fetch_mackolik_data(date_str, mode):
    print(f"Maçkolik'ten veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    # Maçkolik'in güncel ve daha güvenilir veri sunucusu (API)
    # Tarih formatını Maçkolik'in istediği formata (YYYY-MM-DD) çeviriyoruz.
    url = f"https://sportsapi.mackolik.com/api/sports/football/match-list?date={date_str}"
    
    # Tarayıcı taklidi yapıyoruz ki GitHub engellenmesin
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Origin": "https://www.mackolik.com",
        "Referer": "https://www.mackolik.com/"
    }

    try:
        response = requests.get(url, headers=headers, timeout=20)
        
        # Eğer sunucu 200 (Başarılı) dışında bir kod dönerse hatayı fırlat
        response.raise_for_status() 
        
        raw_data = response.json()
        
        matches = []
        # Gelen verinin yapısını kontrol ediyoruz
        if isinstance(raw_data, list):
            match_list = raw_data
        elif isinstance(raw_data, dict) and "data" in raw_data:
            match_list = raw_data["data"]
        else:
            match_list = []

        for match in match_list:
            # Maçkolik veri yapısına göre filtreleme (Gerekirse güncellenecek)
            try:
                match_info = {
                    "mac_id": match.get("id") or match.get("matchId"),
                    "lig": match.get("leagueName") or match.get("league", {}).get("name"),
                    "ev_sahibi": match.get("homeTeamName") or match.get("homeTeam", {}).get("name"),
                    "misafir": match.get("awayTeamName") or match.get("awayTeam", {}).get("name"),
                    "mac_sonucu_oranlari": match.get("odds", {}),
                    "skor": f"{match.get('homeScore', '')} - {match.get('awayScore', '')}" if mode == 'closing' else ""
                }
                # Boş maçları listeye ekleme
                if match_info["ev_sahibi"]: 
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
