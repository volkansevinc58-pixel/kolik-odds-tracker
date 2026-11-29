
import os
import json
import glob
from datetime import datetime

def analyze_matches():
    print("Analiz Motoru Başlatılıyor...")
    
    # Data klasöründeki en son opening ve closing dosyalarını bul
    opening_files = sorted(glob.glob('data/*_opening.json'))
    closing_files = sorted(glob.glob('data/*_closing.json'))
    
    if not opening_files or not closing_files:
        print("HATA: Analiz için yeterli veri yok (opening veya closing dosyası bulunamadı).")
        return

    latest_opening_file = opening_files[-1]
    latest_closing_file = closing_files[-1]
    
    print(f"Kullanılan Açılış Dosyası: {latest_opening_file}")
    print(f"Kullanılan Kapanış Dosyası: {latest_closing_file}")

    # Dosyaları oku
    with open(latest_opening_file, 'r', encoding='utf-8') as f:
        opening_data = json.load(f)
        
    with open(latest_closing_file, 'r', encoding='utf-8') as f:
        closing_data = json.load(f)

    # Kapanış verilerini Mac ID'ye göre bir sözlüğe al (Hızlı arama için)
    closing_matches_dict = {}
    for match in closing_data.get('matches', []):
        if 'mac_id' in match:
            closing_matches_dict[match['mac_id']] = match

    value_bets = []

    # Açılış maçlarını dön ve kapanış ile karşılaştır
    for open_match in opening_data.get('matches', []):
        mac_id = open_match.get('mac_id')
        
        # Eğer bu maçın kapanış verisi varsa
        if mac_id in closing_matches_dict:
            close_match = closing_matches_dict[mac_id]
            
            try:
                # Oranları al
                o1 = float(open_match['oran_1']) if open_match['oran_1'] else 0
                oX = float(open_match['oran_X']) if open_match['oran_X'] else 0
                o2 = float(open_match['oran_2']) if open_match['oran_2'] else 0
                
                c1 = float(close_match['oran_1']) if close_match['oran_1'] else 0
                cX = float(close_match['oran_X']) if close_match['oran_X'] else 0
                c2 = float(close_match['oran_2']) if close_match['oran_2'] else 0

                if o1 == 0 or o2 == 0:
                    continue # Eksik oran varsa atla

                # Oran hareketi hesaplama (Örneğin açılış 2.00 -> kapanış 1.80, %10 düşüş var)
                drop_1 = ((o1 - c1) / o1) * 100 if o1 > 0 else 0
                drop_X = ((oX - cX) / oX) * 100 if oX > 0 else 0
                drop_2 = ((o2 - c2) / o2) * 100 if o2 > 0 else 0

                # Filtreleme: Sadece oranı %10'dan fazla düşenleri (yani güven kazananları) alalım
                # Bunu kendi stratejinize göre değiştirebilirsiniz (örneğin sadece MS-1 veya MS-2)
                
                best_value = None
                
                if drop_1 > 10:
                    best_value = {"tahmin": "MS-1 (Ev Sahibi)", "acilis": o1, "kapanis": c1, "dusus_yuzdesi": round(drop_1, 2)}
                elif drop_2 > 10:
                    best_value = {"tahmin": "MS-2 (Deplasman)", "acilis": o2, "kapanis": c2, "dusus_yuzdesi": round(drop_2, 2)}
                elif drop_X > 10 and cX < 3.50: # Beraberlik düşüşü (çok yüksek oranlılara bakmıyoruz)
                    best_value = {"tahmin": "MS-X (Beraberlik)", "acilis": oX, "kapanis": cX, "dusus_yuzdesi": round(drop_X, 2)}

                # Eğer değerli bir kupon adayı bulunduysa listeye ekle
                if best_value:
                    match_info = {
                        "mac_id": mac_id,
                        "lig": open_match.get('lig_adi'),
                        "saat": open_match.get('saat'),
                        "ev_sahibi": open_match.get('ev_sahibi'),
                        "misafir": open_match.get('misafir'),
                        "value_bet": best_value
                    }
                    value_bets.append(match_info)
            except Exception as e:
                continue

    # Bulunan değerli kuponları skorla (en yüksek düşüş en üstte)
    value_bets.sort(key=lambda x: x['value_bet']['dusus_yuzdesi'], reverse=True)

    # Sonuçları yeni bir JSON dosyasına kaydet
    output_data = {
        "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "success",
        "total_analyzed_matches": len(opening_data.get('matches', [])),
        "value_bets_found": len(value_bets),
        "top_bets": value_bets[:20] # En iyi 20 maçı kaydet
    }

    os.makedirs('data', exist_ok=True)
    with open('data/latest_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"Analiz tamamlandı! {len(value_bets)} adet değerli maç bulundu.")
    print("Sonuçlar 'data/latest_analysis.json' dosyasına kaydedildi.")

if __name__ == "__main__":
    analyze_matches()
