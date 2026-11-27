import sys
import json
import os
import datetime
import subprocess

def fetch_data(date_str, mode):
    # mackolik-mcp komut satırı aracını çağırıyoruz
    # Not: Bu araç, komut satırından çalıştırıldığında JSON çıktısı verir.
    # Gerçek kullanımda mackolik-mcp'nin argümanlarını kendi dokümantasyonuna göre kontrol etmek gerekebilir.
    
    print(f"Veri çekiliyor: Tarih={date_str}, Mod={mode}")
    
    # Örnek bir alt süreç (subprocess) çağrısı (varsayımsal komut)
    # Siz burayı mackolik-mcp'nin gerçek komut yapısına göre düzenleyeceksiniz.
    try:
        # Örnek: uvx mackolik-mcp fixtures --date 2026-11-28
        # Şimdilik test için sahte bir veri yapısı oluşturuyoruz.
        data = {
            "date": date_str,
            "mode": mode,
            "status": "success",
            "matches": []
        }
        
        # Eğer gerçekten çekmek isterseniz subprocess kullanabilirsiniz:
        # result = subprocess.run(["uvx", "mackolik-mcp", "fixtures", "--date", date_str], capture_output=True, text=True)
        # data = json.loads(result.stdout)
        
    except Exception as e:
        data = {"error": str(e)}

    # Klasör yoksa oluştur
    os.makedirs("data", exist_ok=True)
    
    filename = f"data/{date_str}_{mode}.json"
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"Başarıyla kaydedildi: {filename}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python scraper.py <TARIH> <MOD>")
        sys.exit(1)
        
    date_arg = sys.argv[1]
    mode_arg = sys.argv[2]
    
    fetch_data(date_arg, mode_arg)
