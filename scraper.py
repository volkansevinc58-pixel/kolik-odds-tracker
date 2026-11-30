import sys
import json
import os
import requests
import pandas as pd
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
                    ev_sahibi = row[2] if len(row) > 2 else None
                    misafir = row[4] if len(row) > 4 else None
                    
                    # Ertelenmiş veya hatalı maçları atla
                    if not ev_sahibi or not misafir or misafir == "Ert.":
                        continue
                    
                    lig_adi = None
                    lig_kodu = None
                    ulke = None
                    
                    for item in row:
                        if isinstance(item, list):
                            if len(item) > 3 and isinstance(item[3], str) and ("Lig" in item[3] or "Kupa" in item[3] or "Süper" in item[3]):
                                ulke = item[1] 
                                lig_adi = item[3] 
                                lig_kodu = item[9] if len(item) > 9 else None 
                                break
                    
                    if not lig_adi:
                        continue

                    # Skor çekme (Sadece kapanış modunda)
                    skor = ""
                    if mode == 'closing':
                        # Skor genellikle row[7]'de "3-0" gibi metin olarak durur
                        skor = row[7] if len(row) > 7 else ""
                        # Eğer boşsa veya tuhafsa, 8 ve 9'u birleştirmeyi dene
                        if not skor or "-" not in skor:
                            s_ev = str(row[8]) if len(row) > 8 and row[8] is not None else "0"
                            s_dep = str(row[9]) if len(row) > 9 and row[9] is not None else "0"
                            skor = f"{s_ev}-{s_dep}"

                    match_info = {
                        "Tarih": date_str,
                        "Saat": row[16] if len(row) > 16 else "",
                        "EventID": row[0],
                        "Organizasyon": lig_adi,
                        "Kodu": lig_kodu,
                        "Ev": ev_sahibi,
                        "Deplasman": misafir,
                        "1": row[18] if len(row) > 18 else "",
                        "X": row[19] if len(row) > 19 else "",
                        "2": row[20] if len(row) > 20 else "",
                        "Skor": skor if mode == 'closing' else ""
                    }
                    matches.append(match_info)
                except Exception as e:
                    continue
                
        # DataFrame oluştur ve CSV olarak kaydet
        df = pd.DataFrame(matches)
        
        os.makedirs("data", exist_ok=True)
        
        if mode == 'opening':
            filename = f"data/orani_{date_str}_ACILIS.csv"
        else:
            filename = f"data/orani_{date_str}_SONUC.csv"
            
        # Noktalı virgül (;) ile ayırarak kaydet (Excel uyumlu)
        df.to_csv(filename, index=False, sep=';', encoding='utf-8-sig')
        
        print(f"Başarıyla kaydedildi: {filename}")

    except Exception as e:
        print(f"Hata oluştu: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python scraper.py <TARIH> <MOD>")
        sys.exit(1)
        
    date_arg = sys.argv[1]
    mode_arg = sys.argv[2]
    
    fetch_mackolik_data(date_arg, mode_arg)
