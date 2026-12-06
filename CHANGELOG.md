# Historia wydań

## v1.0.1 — 2026-12-06

- Natywne testy instalatora i DLL na WindowsServer2022/Python3.10 oraz WindowsServer2025/Python3.13.
- Ścieżki Unicode w odczycie INI i zapisie diagnostyki pluginów; brak cichego przełączenia na klawiaturę przez znaki spoza strony kodowej Windows.
- Odczyt niestandardowego katalogu modów z core.ini, poprawny odczyt listy procesów i wyjścieUTF8 dla agentów.
- Test realnej blokady DLL w Windows, zachowania kalibracji, rollbacku i wykrywania uruchomionego kart.exe.
- WINDOWS.md: instrukcja Codexa, PowerShell, Python, PitHouse i test gazu/A u odbiorcy.
- Moc, masa, geometria toru i budżet boosta zachowane. Przejazd w KRP z fizyczną MOZA na Windows10/11 nadal wymaga potwierdzenia.

## v1.0.0 — 2026-12-06

Pierwsze publiczne wydanie S8 Race V3 do Kart Racing Pro.

- Tor z nowym prawym parterem, dwoma poziomami, halą i wygładzonym zjazdem `descent-smooth-r2`.
- Samodzielna paczka toru oraz pełny zestaw z SODI RSX2/S8 Senior10KM i wariantem boost.
- Domyślna masa186kg gokarta +82kg kierowcy, zmienialna masa kierowcy.
- Boost5s/okrążenie, A na MOZA R5, ten sam ogranicznik; przyrost10→13KM jawnie oznaczony jako założenie.
- Poprawne przypisanie wirtualnego gazu, diagnostyka telemetryczna, kopie zapasowe i rollback instalatora.
- Instrukcje użytkownika i agentów, źródła danych, sumy SHA256, testy na kopii profilu.

Przetestowano przez Proton Experimental. Natywny Windows i multiplayer wymagają osobnej weryfikacji.
