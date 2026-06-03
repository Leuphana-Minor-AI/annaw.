# Leuphana News Scraper — README

## Quelle
**URL:** https://www.leuphana.de/universitaet/aktuelles/neuigkeiten.html  
**Datum des Scrapings:** *(wird beim Ausführen des Skripts angezeigt)*  
**robots.txt geprüft:** https://www.leuphana.de/robots.txt

---

## Gesammelte Daten

| Spalte   | Beschreibung                                         |
|----------|------------------------------------------------------|
| `title`  | Überschrift des Nachrichtenartikels                  |
| `date`   | Veröffentlichungsdatum (Rohtext oder ISO-Format)     |
| `teaser` | Kurzbeschreibung / Teasertext des Artikels           |
| `url`    | Vollständiger Link zum Artikel                       |

---

## Ausgabedateien

| Datei                  | Format | Verwendungszweck                          |
|------------------------|--------|-------------------------------------------|
| `leuphana_news.csv`    | CSV    | Tabellenkalkulation, pandas, Excel        |
| `leuphana_news.json`   | JSON   | APIs, JavaScript, weitere Verarbeitung    |

---

## Installation & Ausführung

```bash
# Abhängigkeiten installieren
pip install requests beautifulsoup4 pandas

# Skript ausführen
python leuphana_scraper.py
```

---

## Bereinigung der Daten

- Duplikate werden anhand der URL entfernt
- Artikel ohne Titel (`N/A`) werden gefiltert
- CSV-Kodierung: `utf-8-sig` (kompatibel mit Microsoft Excel)

---

## Bekannte Einschränkungen

- Es werden standardmäßig nur die ersten **5 Seiten** gescrapt (`MAX_PAGES = 5`).  
  Für mehr Artikel den Wert in `leuphana_scraper.py` erhöhen.
- Die HTML-Selektoren basieren auf dem TYPO3 EXT:news-Standard.  
  Sollte die Seite umgestaltet werden, müssen die Selektoren in `parse_articles()` angepasst werden.
- Dynamisch geladene Inhalte (JavaScript) werden **nicht** erfasst.  
  Falls nötig: Selenium einsetzen (siehe Kommentar im Skript).
- Nur öffentlich zugängliche Seiten ohne Login-Schranke.

---

## Ethischer Hinweis

> Daten wurden ausschließlich zu **Bildungszwecken** im Rahmen eines Universitätsseminars erhoben.  
> Es werden keine personenbezogenen Daten gespeichert. Das Scraping erfolgt mit Verzögerungen zwischen den Anfragen (1,5 Sek.), um den Server nicht zu belasten.
