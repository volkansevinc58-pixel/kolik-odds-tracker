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
        print("HATA: Analiz için yeterli veri yok.")
        return

    latest_opening_file = opening_files[-1]
    latest_closing_file = closing_files[-1]
    
    print(f"Açılış Dosyası: {latest_opening_file}")
    print(f"Kapanış Dosyası: {latest_closing_file}")

    with open(latest_opening_file, 'r', encoding='utf-8') as f:
        opening_data = json.load(f)
        
    with open(latest_closing_file, 'r', encoding='utf-8') as f:
        closing_data = json.load(f)

    # Açılış maçlarını dön
    top_bets = []
    for open_match in opening_data.get('matches', []):
        try:
            o1 = float(open_match['oran_1']) if open_match['oran_1'] else 0
            oX = float(open_match['oran_X']) if open_match['oran_X'] else 0
            o2 = float(open_match['oran_2']) if open_match['oran_2'] else 0
            
            if o1 == 0 or oX == 0 or o2 == 0:
                continue

            # En düşük oranı bul (Bahisçinin en çok güvendiği)
            min_oran = min(o1, oX, o2)
            
            tahmin = ""
            if min_oran == o1:
                tahmin = "MS-1"
            elif min_oran == oX:
                tahmin = "MS-X"
            else:
                tahmin = "MS-2"

            # Eğer oran 1.80'in altındaysa (yüksek ihtimal), listeye ekle
            if min_oran < 1.80:
                match_info = {
                    "mac_id": open_match.get('mac_id'),
                    "lig": open_match.get('lig_adi'),
                    "saat": open_match.get('saat'),
                    "ev_sahibi": open_match.get('ev_sahibi'),
                    "misafir": open_match.get('misafir'),
                    "tahmin": tahmin,
                    "oran": min_oran,
                    "guven_skoru": round((1 / min_oran) * 100, 2) # Oranı %'ye çevir
                }
                top_bets.append(match_info)
        except Exception as e:
            continue

    # En yüksek güven skoruna göre sırala
    top_bets.sort(key=lambda x: x['guven_skoru'], reverse=True)

    output_data = {
        "analysis_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "success",
        "total_analyzed_matches": len(opening_data.get('matches', [])),
        "value_bets_found": len(top_bets),
        "top_bets": top_bets[:20]
    }

    os.makedirs('data', exist_ok=True)
    with open('data/latest_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(output_data, f, ensure_ascii=False, indent=2)

    print(f"Analiz tamamlandı! {len(top_bets)} adet yüksek ihtimalli maç bulundu.")

if __name__ == "__main__":
    analyze_matches()
