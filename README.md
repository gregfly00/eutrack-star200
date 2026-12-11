# EUTrack — Star 200 dla Euro Truck Simulator 2

Własny mod ciężarówki Star 200 (skrzyniowy, kabina 678) budowany od zera. Model powstaje ze skryptów Pythona dla Blendera, a paczkę do gry buduje jedno polecenie w przestrzeni roboczej w chmurze.

- `PLAN.md` — cel, etapy, ryzyka, decyzje
- `CLAUDE.md` — kontekst techniczny dla sesji developerskich
- `data/spec.yaml` — wymiary i dane techniczne ze statusem i źródłem
- `data/zrodla.md` — rejestr źródeł
- `tools/` — instalacja toru (`setup_cloud.sh`), test toru (`smoke/`), pomiar ze zdjęć (`pomiar_zdjecia/`)

Start pracy w świeżej przestrzeni roboczej:

```
bash tools/setup_cloud.sh
bash tools/smoke/run_smoke.sh
```

Stan: tor produkcyjny sprawdzony, dane zebrane. Następny krok to etap 0 z `PLAN.md` — pierwsza paczka wczytana przez grę.
