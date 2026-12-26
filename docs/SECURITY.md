# Súkromie k rannej káve | Bezpečnosť

Pred prvým spustením musí recenzent overiť rozdiel oproti dôveryhodnej revízii. Ulož overené _checks/integrity.py a _checks/blobs.json mimo preverovanej kópie. Z jej koreňa spusti python3 -IB /cesta/k/overenemu/integrity.py /cesta/k/overenemu/blobs.json. Kontrola iba číta. Pri zmene odtlačku zastav prácu a skontroluj rozdiel. Neschvaľuj automaticky manifest z rovnakej neoverenej zmeny.

Pri oprávnenej zmene over Git blob príkazom git hash-object --no-filters súbor. Zmeň iba dotknuté položky a po samostatnej revízii aktualizuj dôveryhodnú kópiu. Zhoda súborov nepotvrdzuje správnosť právnych tvrdení. Zachovaj nezávislú kontrolu konečného obsahu.
