import sys
import json
import os
import requests
from datetime import datetime

def fetch_mackolik_data(date_str, mode):
    print(f"Maçkolik'ten veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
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
        
        if isinstance(raw_data, dict) and "m" in raw_data:
            for row in raw_data["m"]:
                try:
                    # Takım isimleri
                    ev_sahibi = row[2] if len(row) > 2 else None
                    misafir = row[4] if len(row) > 4 else None
                    
                    # Ertelenmiş veya hatalı maçları atla
                    if not ev_sahibi or not misafir or misafir == "Ert.":
                        continue
                    
                    # Lig bilgisini bulmak için satır içindeki tüm listeleri (dizileri) tara
                    lig_adi = None
                    lig_kodu = None
                    ulke = None
                    
                    for item in row:
                        if isinstance(item, list):
                            # İçinde "Lig" kelimesi geçen bir metin var mı? (örneğin "Süper Lig", "1. Lig")
                            if len(item) > 3 and isinstance(item[3], str) and ("Lig" in item[3] or "Kupa" in item[3] or "Süper" in item[3]):
                                ulke = item[1] # "Türkiye"
                                lig_adi = item[3] # "Süper Lig"
                                lig_kodu = item[9] if len(item) > 9 else None # "TSL"
                                break
                    
                    # Eğer lig bulunamadıysa atla (istenmeyen maçları filtrelemek için)
                    if not lig_adi:
                        continue
                        
                    # Sadece Türkiye liglerini almak isterseniz burayı açabilirsiniz:
                    # if ulke != "Türkiye":
                    #     continue

                    match_info = {
                        "mac_id": row[0],
                        "saat": row[16] if len(row) > 16 else None,
                        "ev_sahibi": ev_sahibi,
                        "misafir": misafir,
                        "lig_ulke": ulke,
                        "lig_adi": lig_adi,
                        "lig_kodu": lig_kodu,
                        "oran_1": row[18] if len(row) > 18 else None,
                        "oran_X": row[19] if len(row) > 19 else None,
                        "oran_2": row[20] if len(row) > 20 else None,
                    }
                    
                    # Skor bilgisi (Kapanış modu için)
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
