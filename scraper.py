import sys
import json
import os
from curl_cffi import requests as cffi_requests
from bs4 import BeautifulSoup
from datetime import datetime

def fetch_mackolik_archive(date_str):
    print(f"Maçkolik Arşiv'den skorlar çekiliyor: Tarih={date_str}")
    
    # Tarih formatını Maçkolik arşivine uygun hale getir (GG/AA/YYYY)
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = dt.strftime("%d/%m/%Y")
    except:
        formatted_date = date_str

    # Maçkolik arşiv sayfası URL'si (bu URL değişebilir, kontrol edilmeli)
    url = f"https://arsiv.mackolik.com/Program/Default.aspx?date={formatted_date}"
    
    # Tarayıcı taklidi (Cloudflare engelini aşmak için)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
        "Referer": "https://www.mackolik.com/"
    }

    try:
        # curl_cffi ile istek at (bot korumasını aşma şansı daha yüksek)
        response = cffi_requests.get(url, headers=headers, impersonate="chrome120", timeout=30)
        response.raise_for_status()
        
        # HTML'i parse et
        soup = BeautifulSoup(response.text, 'lxml')
        
        matches = []
        
        # Maçkolik arşiv sayfasındaki tablo yapısını bul
        # NOT: Bu kısım sayfanın yapısına göre değişebilir. 
        # Şimdilik genel bir tablo arama yapıyoruz.
        tables = soup.find_all('table', class_='table')
        
        for table in tables:
            rows = table.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 5:
                    try:
                        # Sütunlardan takım isimlerini ve skoru çekmeye çalış
                        # Bu index'ler Maçkolik'in HTML yapısına göre değişebilir!
                        match_info = {
                            "ev_sahibi": cols[1].text.strip() if len(cols) > 1 else "",
                            "misafir": cols[2].text.strip() if len(cols) > 2 else "",
                            "skor": cols[3].text.strip() if len(cols) > 3 else "",
                            "saat": cols[0].text.strip() if len(cols) > 0 else ""
                        }
                        if match_info["ev_sahibi"]:
                            matches.append(match_info)
                    except:
                        continue

        final_data = {
            "date": date_str,
            "mode": "closing_archive",
            "status": "success",
            "match_count": len(matches),
            "matches": matches
        }

    except Exception as e:
        print(f"Hata: {e}")
        final_data = {
            "date": date_str,
            "mode": "closing_archive",
            "status": "error",
            "error_message": str(e),
            "matches": []
        }

    os.makedirs("data", exist_ok=True)
    filename = f"data/{date_str}_closing_archive.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    
    print(f"Kaydedildi: {filename}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python scraper.py <TARIH>")
        sys.exit(1)
        
    fetch_mackolik_archive(sys.argv[1])
