Do zastosowania metod usuwania anomalii - VPT1 czy innych - trzeba najpierw przeprowadzić wstępne usunięcie trendu i sezonowości, żeby w sposób bardziej wiarygodny wyznaczyć anomalie z reszt.


Całkowity proces łączący dekompozycję trendu+sezonowości i wyznaczenie anomalii będzie wyglądał w taki sposób: (tak było w pracy dr Janczury (chyba))

            1. Odjęcie trendu i sezonowości
Nasze dane --------------> Reszty 

            2. Metoda usuwania outlierów
Reszty ------------------> Reszty bez outlierów

            3. Dodanie z powrotem trendu i sezonowości - działanie odwrotne do 1. 
Reszty bez outlierów ----> Dane bez outlierów

            4. jeszcze raz od nowa 1.
Dane bez outlierów ------> trend, sezonowość, reszty

---
**Realizacja:** opis zaimplementowanego pipeline'u (dekompozytory, filtry, pętla, wyniki) – [pipeline_iteracyjny.md](pipeline_iteracyjny.md).
