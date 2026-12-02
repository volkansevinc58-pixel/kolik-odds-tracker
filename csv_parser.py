import csv
import json
import os
import sys

def parse_csv(file_path, date_str):
    print(f"CSV dosyası işleniyor: {file_path}")
    
    matches = []
    
    with open(file_path, mode='r', encoding='utf-8-sig') as f:
        reader = csv.reader(f, delimiter=';')
        rows = list(reader)
        
        # İlk 3 satırı atla (başlık ve boş satırlar)
        # 4. satırdan itibaren maçlar başlıyor
        for row in rows[3:]:
            # Eğer satır çok kısaysa veya boşsa atla
            if len(row) < 7:
                continue
                
            try:
                saat = row[0].strip()
                lig = row[1].strip()
                ev_sahibi = row[4].strip()
                misafir = row[5].strip()
                
                # Oranlar (Sütun indekslerine göre)
                # CSV'de 8. indeks 1, 9. indeks X, 10. indeks 2
                oran_1 = row[8].strip() if len(row) > 8 else ""
                oran_X = row[9].strip() if len(row) > 9 else ""
                oran_2 = row[10].strip() if len(row) > 10 else ""
                
                # Boş maç isimlerini atla
                if not ev_sahibi or not misafir:
                    continue
                
                match_info = {
                    "Tarih": date_str,
                    "Saat": saat,
                    "Lig": lig,
                    "Ev": ev_sahibi,
                    "Deplasman": misafir,
                    "Oran_1": oran_1,
                    "Oran_X": oran_X,
                    "Oran_2": oran_2,
                    "Skor": "" # Skor API-Football'dan gelecek
                }
                matches.append(match_info)
            except Exception as e:
                continue
    
    final_data = {
        "date": date_str,
        "mode": "opening",
        "status": "success",
        "match_count": len(matches),
        "matches": matches
    }
    
    os.makedirs('data', exist_ok=True)
    output_file = f"data/{date_str}_opening_manual.json"
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_data, f, ensure_ascii=False, indent=2)
    
    print(f"Başarıyla kaydedildi: {output_file} ({len(matches)} maç)")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Kullanım: python csv_parser.py <CSV_DOSYASI> <TARIH>")
        sys.exit(1)
    
    parse_csv(sys.argv[1], sys.argv[2])
