# Bankroll-virtuale-

## Riprodurre il backtest virtuale

Dalla radice del progetto, con Python 3.10 o successivo:

```sh
python -m unittest discover -v
python bankroll.py storico_serie_a.csv --min-train 100 --output report.json
python verify_history.py report.json
```

Il CSV contiene 1.520 incontri di Serie A, 380 per stagione dal 2021/22 al 2024/25. È una proiezione delle otto colonne utilizzate dal modello dal file `data/processed/development_validation.csv` dell'archivio di progetto `Bankroll_archivio_verificato_2021_2026.zip`. Fonte immediata: CSV forniti dall'utente, in formato Football-Data. Provenienza esterna e orario delle quote non verificati indipendentemente. Il test riservato 2025/26 è escluso.

Il report completo comprende le singole previsioni. Il riepilogo in `reports/reference.json` fissa impronta SHA-256, parametri e metriche arrotondate a nove decimali. Solo unità virtuali. Per i dettagli del modello consultare [GUIDA.md](GUIDA.md).

## Confronto appaiato tra modello e mercato

`paired_metrics` include solo le previsioni fuori campione con tutte e tre le quote. Le probabilità di mercato si ottengono normalizzando i reciproci delle quote. Il Brier multicategoria somma gli errori quadratici dei tre esiti e la log loss usa il logaritmo naturale della probabilità dell'esito osservato, con minimo `1e-15`. Entrambi sono mediati sugli stessi incontri e valori più bassi indicano risultati migliori. I campi `brier` e `log_loss` alla radice continuano a riassumere tutte le previsioni del modello.

La calibrazione riporta, per ciascun esito 1/X/2, il conteggio, la probabilità media e la frequenza osservata in dieci intervalli di ampiezza 0,1. Ogni intervallo include il limite inferiore e l'ultimo include anche 1. I due previsori usano gli stessi incontri e gli stessi limiti. L'assegnazione ai singoli intervalli dipende dalle probabilità di ciascun previsore. Gli intervalli vuoti hanno conteggio zero e valori medi `null`.

Il backtest storico ha prodotto 1.420 previsioni, di cui 1.419 appaiate.

| Metrica appaiata | Poisson | Mercato |
| --- | ---: | ---: |
| Brier | 0,601330584 | 0,581112812 |
| Log loss | 1,005228916 | 0,974594328 |

Per il pareggio nella fascia [0,2, 0,3), il modello assegna in media il 24,72% e osserva il 28,65% su 1.145 partite. Il mercato assegna in media il 26,25% e osserva il 28,88% su 1.094 partite.
