# Verifica esterna dello storico — 18 dicembre 2026

CSV esaminato: `storico_serie_a.csv`, SHA-256 `9c4e218bce7a8a280cbc58d4cb5b4a1f15f876a0a746bc441c10059e220a085c`.
La copia locale coincide con il blob GitHub `2a905977f1cef0657fa4f0c178cdeb134d71ed4d` su main. Nessun dato originale modificato.

| Controllo | Esito |
| --- | --- |
| Football-Data, 2021/22–2024/25 | 1.520 date, abbinamenti e risultati coincidenti su 1.520 |
| Quote Bet365 B365H/D/A | 1.519 terne coincidenti; zero differenze numeriche |
| Duplicati / incontri assenti o aggiuntivi | Zero in entrambi gli archivi confrontati |
| OpenFootball, stessi anni | 1.510 risultati coincidenti; 10 punteggi non compilati; tutte le date e squadre coincidenti |
| Ultimi 10 risultati, controllo documentale supplementare | Coincidenti con Datasport, giornata 38 2024/25 |

## Lacune che rimangono

Torino–Fiorentina, 10 gennaio 2022: B365H, B365D, B365A sono vuote sia nel CSV del progetto sia nel download Football-Data. Non sono state sostituite con quote di altri bookmaker o momenti diversi. La partita resta utilizzabile per il risultato, non per una simulazione con quelle quote.

La documentazione Football-Data definisce B365H/D/A come quote Bet365 precedenti alla chiusura; quelle di chiusura usano B365CH/CD/CA. Questo chiarisce la categoria, ma non fornisce il timestamp esatto di ogni osservazione. Il rendimento virtuale resta esplorativo: la corrispondenza dei valori non certifica la loro disponibilità a una determinata ora né la redditività del modello.

La concordanza tra archivi non dimostra l'indipendenza dei rispettivi fornitori a monte.

## Fonti e riscontro supplementare

- https://www.football-data.co.uk/italym.php
- https://www.football-data.co.uk/notes.txt
- https://github.com/openfootball/football.json
- https://www.datasport.it/calcio/serie-a2024-2025/risultati.html

Punteggi mancanti su OpenFootball e riscontrati nella tabella Datasport (lettura web del 18 dicembre 2026):

| Data | Partita | Risultato |
| --- | --- | --- |
| 2025-05-23 | Como–Inter | 0–2 |
| 2025-05-23 | Napoli–Cagliari | 2–0 |
| 2025-05-24 | Bologna–Genoa | 1–3 |
| 2025-05-24 | Milan–Monza | 2–0 |
| 2025-05-25 | Atalanta–Parma | 2–3 |
| 2025-05-25 | Empoli–Verona | 1–2 |
| 2025-05-25 | Lazio–Lecce | 0–1 |
| 2025-05-25 | Torino–Roma | 0–2 |
| 2025-05-25 | Udinese–Fiorentina | 2–3 |
| 2025-05-25 | Venezia–Juventus | 2–3 |

## Ripetere il controllo automatico

Dalla radice del repository:

```sh
python -m unittest test_external_audit -v
python audit_external.py --download
```

Il comando scarica soltanto le stagioni presenti nel CSV, conserva le copie in `.external-cache` e produce `reports/external_audit.json` con URL, hash SHA-256, conteggi e anomalie. Per ripetere sulle copie già scaricate omettere `--download`.

Il codice d'uscita è 1 quando ci sono lacune, differenze o errori: nell'esecuzione documentata è atteso per le quote e i punteggi mancanti. Non equivale a una differenza dei risultati disponibili. Il riscontro documentale Datasport è separato e non viene automaticamente ripetuto dallo script. Nessun processo periodico è stato attivato.

Verifica tecnica: quattro test mirati superati (formati numerici equivalenti, risultato/quota alterati, valori mancanti su entrambe le fonti, duplicati e date diverse). Anche la suite locale completa ha superato tutti i 19 test; la copia locale comprende modifiche precedenti non presenti su main, che non fanno parte di questo intervento.
