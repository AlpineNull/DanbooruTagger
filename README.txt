DANBOORU TAGGER v0.7.4

PIERWSZA INSTALACJA
1. Rozpakuj FULL do wybranego folderu.
2. Uruchom 1_SETUP.cmd (Python, PyTorch CUDA, model, opcjonalna baza SQLite).
3. Uruchom DanbooruTagger.vbs.

AKTUALIZACJA
1. Zamknij aplikacje i zachowaj kopie ustawien oraz feedback/corrections.jsonl.
2. Rozpakuj UPDATE bezposrednio do istniejacego folderu programu.
3. Uruchom DanbooruTagger.vbs; nie uruchamiaj ponownie 1_SETUP.cmd.

Pakiety nie zawieraja settings.json, klucza API, cache, bazy SQLite, modelu,
obrazow, feedbacku ani srodowiska .venv. Wczesniejsze lokalne dane pozostaja.

LOCAL: sprawdzanie metadanych lokalnie. HYBRID: opcjonalne zapytania o brakujace
lub nieaktualne metadane. Reczna aktualizacja API i opcjonalny blocked artist
check dzialaja jak w poprzedniej wersji.

Zapis korekty jest lokalny i wymaga klikniecia przycisku. Schema v2 zapisuje
predykcje zwrocone przez model (rowniez ponizej LOWEST), etapy filtrowania,
sugestie i czasy. Nie zapisuje pikseli, sciezek obrazu ani ustawien konta.
Starsze rekordy schema v1 pozostaja w tym samym pliku JSONL.

Kod aplikacji: MIT (LICENSE). Model i dane zewnetrzne maja odrebne licencje.
