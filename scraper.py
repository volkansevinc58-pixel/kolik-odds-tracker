import sys
import json
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup

def fetch_mackolik_data_selenium(date_str, mode):
    print(f"Selenium ile Maçkolik'ten veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    # Tarih formatını Maçkolik'in istediği formata çevir (GG/AA/YYYY)
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        formatted_date = dt.strftime("%d/%m/%Y")
    except:
        formatted_date = date_str

    # Maçkolik'in ilgili sayfası (Örneğin: İddaa bülteni veya sonuçlar sayfası)
    # Bu URL'nin doğru olduğundan emin olmak için manuel kontrol edilmeli.
    # Şimdilik genel bir arama URL'si kullanıyoruz.
    url = f"https://www.mackolik.com/canli-sonuclar?date={formatted_date}"

    # Chrome ayarları (Headless mod, yani arka planda çalışır)
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = None
    try:
        # WebDriver'ı başlat
        driver = webdriver.Chrome(options=chrome_options)
        driver.get(url)

        # Sayfanın yüklenmesini bekle (örneğin, maç listesinin gelmesini)
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CLASS_NAME, "match-list"))
        )

        # Sayfa kaynağını al ve BeautifulSoup ile parse et
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        matches = []
        
        # Maçkolik'in HTML yapısına göre veriyi ayıkla
        # NOT: Bu kısım Maçkolik'in mevcut HTML yapısına göre güncellenmelidir!
        # Örnek olarak, maç satırlarını temsil eden bir class olduğunu varsayalım.
        match_rows = soup.find_all('div', class_='match-row') 

        for row in match_rows:
            try:
                # Buradaki seçiciler (class isimleri) Maçkolik'in gerçek yapısına göre değiştirilmeli
                home_team = row.find('span', class_='home-team').text.strip()
                away_team = row.find('span', class_='away-team').text.strip()
                score = row.find('span', class_='score').text.strip()
                # Oranlar için de benzer şekilde seçiciler eklenmeli
                # ...
                
                match_info = {
                    "Tarih": date_str,
                    "Ev": home_team,
                    "Deplasman": away_team,
                    "Skor": score,
                    # Oranlar buraya eklenecek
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
    finally:
        if driver:
            driver.quit()

    os.makedirs("data", exist_ok=True)
    filename = f"data/{date_str}_{mode}_selenium.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    print(f"Kaydedildi: {filename}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python scraper.py <TARIH> <MOD>")
        sys.exit(1)
    fetch_mackolik_data_selenium(sys.argv[1], sys.argv[2])
