# Windows: S8 Race V3 + SODI + boost przez Codexa

## Najkrótsza droga

1. Zainstaluj własną grę **Kart Racing Pro 64-bit**, uruchom ją raz, utwórz profil i skalibruj MOZA R5: skręt, gaz i hamulec. Następnie zamknij grę.
2. Pobierz **pełną paczkę** `S8_Race_V3_SODI_MOZA_v1.0.1.zip` z [Releases](https://github.com/RapidMaker/s8-race-v3-krp/releases/latest). Rozpakuj całość, nie uruchamiaj instalatora wewnątrz podglądu ZIP.
3. Otwórz rozpakowany folder w Codexie i wklej:

> Przeczytaj WINDOWS.md oraz START_DLA_AGENTA.md. Sprawdź moją instalację Windows i aktywny profil Kart Racing Pro. Zainstaluj tor i SODI z boostem A dla MOZA R5, zachowując moje pozostałe ustawienia. Ustaw 180° w grze i dopasuj Pit House. Uruchom grę i zweryfikuj gaz oraz boost.

Codex powinien wykonać kontrolę i instalację. Nie potrzebujesz konta GitHub ani instalacji `git`/`gh` do korzystania z pobranego ZIP-a.

## Polecenia PowerShell dla agenta

Z folderu z `install_s8.py`:

```powershell
py -3 --version
py -3 .\install_s8.py --dry-run
py -3 .\install_s8.py --launch
```

Jeśli działa `python`, ale nie `py`, użyj `python` zamiast `py -3`. Potrzebny jest **Python 3.10+**; nie trzeba uruchamiać `pip install`. Jeżeli Python nie jest zainstalowany, agent powinien zainstalować go z oficjalnego źródła zgodnie z uprawnieniami użytkownika, a następnie sprawdzić jego wersję. [Python dla Windows](https://www.python.org/downloads/windows/).

Instalator wykrywa Steam, dodatkowe biblioteki i katalog Dokumenty z rejestru Windows, także przekierowany do OneDrive. Odczytuje również niestandardowy katalog modów z `[mods] folder` w `core.ini`. Przy wielu profilach nie wybiera losowego. Podaj wtedy właściwe ścieżki, np.:

```powershell
py -3 .\install_s8.py --game-dir "D:\SteamLibrary\steamapps\common\Kart Racing Pro" --profile-dir "C:\Users\NAZWA\OneDrive\Documents\PiBoSo\Kart Racing Pro\profiles\NAZWA_PROFILU" --driver-mass 82 --dry-run
```

Po pomyślnej kontroli powtórz z tymi samymi argumentami, zastępując `--dry-run` przez `--launch`. Ścieżki z przykładu trzeba dopasować do komputera. Masa 82 kg jest domyślna, nie jest automatycznie ustalana dla odbiorcy.

## Co sprawdzić po instalacji

- **Pit House: 180° łącznie**, po 90° na stronę. Instalator ustawia 180° w KRP, ale sam nie steruje Pit House.
- **Testing → S8 Race V3 - Nadarzyn, Poland**. Kategoria **S8 Senior**, gokart **SODI RSX2 - S8 RSX+ BOOST**.
- Gaz przypisany do **S8 Boost Throttle**. Fizyczny pedał nadal działa przez dodatek. Pozostaw liniową krzywą bez dodatkowej martwej strefy.
- Przytrzymanie **A** zużywa pulę boosta; puszczenie zatrzymuje zużywanie; przekroczenie mety na nowym okrążeniu odnawia 5 s.

Agent uruchamia poniższy odczyt, a kierowca na prostej daje pełny gaz bez A przez 2–3 s, potem z A przez 2 s:

```powershell
py -3 .\check_boost.py --game-dir "D:\SteamLibrary\steamapps\common\Kart Racing Pro" --seconds 60
```

W normalnym trybie gra celowo otrzymuje mniej niż 100% osi, aby uzyskać bazową krzywą 10 KM. Z boostem przy pełnym pedale otrzymuje 100%. Sam widok paska nie dowodzi poprawnego przypisania.

## Typowe przeszkody

| Objaw | Co ma zrobić agent |
|---|---|
| Instalator prosi o zamknięcie KRP | Poczekać na zamknięcie przez użytkownika; nie podmieniać używanych DLL |
| Brak profilu albo nieznany format gazu | Uruchomić zwykłą grę, utworzyć profil i przypisać pedał w Settings/Input, potem ponowić |
| Kilka profili lub brak wykrytej gry | Ustalić aktywny profil i podać jawne `--profile-dir`/`--game-dir` |
| Tor nie pojawia się | Sprawdzić katalog modów, brak podwójnego zagnieżdżenia folderu, komplet plików i ponownie uruchomić grę |
| Brak uprawnień lub plik jest zajęty | Odczytać konkretną ścieżkę błędu; zamknąć program używający pliku albo uzyskać dostęp do folderu. Nie usuwać profilu ani innych modów |
| Boost jest stale aktywny / brak różnicy | Sprawdzić wirtualne przypisanie gazu, obecność obu DLL i raport `runtime-check.json` |
| Pedały podłączone osobno USB lub inna obręcz | Dopasować urządzenie/oś/przycisk; domyślna konfiguracja zakłada pedały przez bazę R5 i A jako przycisk 0 |

Przy aktualizacji użyj nowej rozpakowanej paczki i tego samego instalatora. Kopie są opisane w `s8-installation.json` w dokumentach KRP. Nie zmieniaj siły FFB ani środka osi na podstawie ustawień innej osoby.

## Granice weryfikacji

Testy instalacji i callbacków przeszły na WindowsServer2022/Python3.10 i WindowsServer2025/Python3.13; [raport](docs/windows-validation.json).

[Testy Windows](https://github.com/RapidMaker/s8-race-v3-krp/actions/workflows/windows.yml) sprawdzają instalator na testowych plikach oraz rzeczywiste binaria dodatku przez jego callbacki. Nie rozpowszechniają gry i nie mają podłączonej MOZA. Ostateczne potwierdzenie ładowania toru, kierowania, pedałów i przejazdu wykonuje odbiorca w swojej grze.
