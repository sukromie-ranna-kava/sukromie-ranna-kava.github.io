---
name: verify
description: Over zmeny v projekte Súkromie k rannej káve pred odovzdaním, pri audite a pri regresii. Spusti miestne kontroly z koreňa pracovnej kópie bez publikovania.
---

Najprv použi postup v docs/SECURITY.md. V samostatnej kópii s Python 3.11+, PyYAML a Pillow spusti `python3 -B _build.py` a `python3 -B _regression.py`. Druhý príkaz zahŕňa aj _checks/test_dates.py. Očakávaj kontrolu celého archívu a všetkých dátumových prípadov.

Pri jednotlivom vydaní vytvor iba novú šablónu cez `python3 -B _quality.py D /sukromna/cesta/review.json --template`. Vyplnený záznam over rovnakým príkazom bez --template. Kód 2 znamená nedokončenú kontrolu, 1 zamietnutie, 0 úspech technickej kontroly. Bez nezávislého overenia dátumu prvého zverejnenia a výnimiek nedávaj redakčný súhlas.

Pri chybe zaznamenaj presnú fázu a vstup, oprav príčinu v rozsahu zadania a zopakuj kontrolu. Pri chýbajúcej závislosti označ kontrolu za nevykonanú. Odovzdaj výsledok a zostávajúce riziká. Nevolaj publikačné nástroje.
