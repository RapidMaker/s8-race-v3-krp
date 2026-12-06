# S8 Race V3 · SODI · MOZA R5

Szczegółowa instrukcja pełnego zestawu z MOZA R5. [Opis publicznego wydania i pobieranie](README.md). [Instalacja samego toru](TRACK_INSTALL.md).

Paczka do lokalnego treningu w Kart Racing Pro. Otwórz rozpakowany folder w Codexie i wklej:

> Przeczytaj START_DLA_AGENTA.md. Zainstaluj tor S8 i SODI z boostem A, skonfiguruj moją MOZA R5 i uruchom grę. Zachowaj moje pozostałe ustawienia i sprawdź działanie gazu oraz boosta.

## Co zawiera

- Tor **S8 Race V3 - Nadarzyn, Poland**, rewizja `descent-smooth-r2`: nowy prawy parter, most, zwężona jezdnia, łagodniejszy zjazd i umowna hala.
- **SODI RSX2 - S8 RSX+ BOOST**: bazowe 10 KM, boost pod przytrzymywanym **A**, 5 s na okrążenie, wspólny ogranicznik prędkości. Dostępny również osobny wariant 10 KM.
- Pluginy Win64 DLO/DLI, wskaźnik boosta, automatyczne przypisanie wirtualnego gazu, odczyt diagnostyczny i instalator z kopiami zapasowymi.
- **180° łącznie, ±90°**, w KRP. Zakres w Boxflat/Pit House trzeba również ustawić na 180°. Instalator nie zmienia siły FFB ani kalibracji sprzętu.

Domyślna masa kierowcy wynosi **82 kg**. Inna masa: `--driver-mass 85`. Zakres generatora 75–200 kg; poniżej 75 kg potrzebny jest inny model kierowcy, a nie ujemny balast.

## Instalacja

Wymagane: własna zainstalowana gra KRP 64-bit, Python 3.10+ oraz MOZA R5 z pedałami podłączonymi do bazy. Najpierw uruchom zwykłą grę, utwórz profil i skalibruj skręt, gaz i hamulec. Podczas kalibracji wycentruj kierownicę. Następnie zamknij grę.

Windows: zamiast `python` można użyć `py -3`. Linux/Steam Proton: `python3`.

```text
python install_s8.py --dry-run
python install_s8.py --launch
```

Pierwsze polecenie sprawdza paczkę, buduje gokarty tymczasowo i weryfikuje profil bez zmian w grze. Drugie instaluje i uruchamia Steam. Przy wielu profilach lub niestandardowej instalacji podaj ścieżki:

```text
python install_s8.py --game-dir "FOLDER GRY" --profile-dir "FOLDER DOKUMENTÓW/PiBoSo/Kart Racing Pro/profiles/TWÓJ PROFIL" --driver-mass 82 --launch
```

Niestandardowy folder modów można podać przez `--mods-dir`. Nie wybieraj innego profilu tylko po to, żeby ominąć błąd.

Instalator podmienia wyłącznie własne dodatki S8, wybór toru/gokarta, przypisanie gazu oraz ustawienia zakresu skrętu. Pozostałe przyciski, hamulec, siła FFB i `calib.txt` zostają zachowane. Pliki `.pkz` gry są tylko odczytywane. Raport `s8-installation.json` w katalogu dokumentów KRP wymienia każdy cel i jego kopię zapasową. Po błędzie instalacji dotychczasowe cele są przywracane. Instalator nie zamyka działającej gry.

Modele i dźwięki seryjnego Rx eKart są pobierane z **własnej instalacji** odbiorcy podczas budowania; paczka ich nie rozpowszechnia.

## Kierownica i pierwszy przejazd

1. Ustaw **180° całkowitego obrotu** w Boxflat (Linux) lub MOZA Pit House (Windows). To nie jest 180° na każdą stronę. Na Linuxie z działającym Boxflat Flatpak jest też pomocniczy `sodi/boost/set_moza_rotation.py`; wymaga PyYAML, podłączonego R5 i zamkniętej gry. Nie zmieniaj siły FFB na podstawie ustawień innej osoby.
2. KRP → Testing → **S8 Race V3 - Nadarzyn, Poland**. Kategoria **S8 Senior**, gokart **SODI RSX2 - S8 RSX+ BOOST** → To Track.
3. Przetestuj pełny gaz bez A, następnie z A. Pasek powinien się zużywać tylko podczas boosta, zatrzymywać po puszczeniu A i wracać do 5 s po okrążeniu.
4. Codex może równolegle sprawdzić rzeczywisty odczyt gazu:

```text
python check_boost.py --game-dir "FOLDER GRY" --seconds 60
```

Gaz w menu ma być przypisany do **S8 Boost Throttle**. Bez tego mocniejszy wariant może dostawać pełne 13 KM również bez A. Nie przypisuj później gazu bezpośrednio do osi MOZA. Jeśli trzeba przypisać go ręcznie: w menu Settings/Input naciśnij F8, wybierz przypisanie gazu, pozwól wykryć ruch wirtualnej osi, ponownie F8, zapisz. Zachowaj liniową krzywą bez dodatkowej martwej strefy. Pomoc F8 działa tylko w menu.

Układ domyślny: `source=dinput`, VID/PID `346e:0004`, gaz Z/oś 2, A/przycisk 0. Pedały podłączone osobno przez USB lub inna obręcz wymagają sprawdzenia mapowania. Plik: `plugins/s8_boost.ini` w grze. Po zmianie INI lub pluginów ponownie uruchom grę. Jeśli nakładka zgłasza brak gazu, sprawdź fokus okna i odczyt w `runtime-check.json`; sam widok paska nie dowodzi poprawnego przypisania.

## Co jest potwierdzone, a co przybliżone

U autora potwierdzono w działającej grze: zwykły gaz przechodzi przez regulator bazowej krzywej, A włącza pełną krzywą boosta i zużywa pulę. Po poprawce użytkownik zaakceptował zachowanie gokarta. Test callbacków potwierdził 5 s i reset kolejnych okrążeń. Instalator oraz rollback sprawdzono na odrębnych folderach pod Linuxem. **Instalator i callbacki pluginów sprawdzono również na natywnym Windows Server2022/2025**: ścieżkiUnicode, bibliotekiSteam/OneDrive, cofanie zmian po błędzie, blokada zajętegoDLL i logika boosta. [Raport Windows](docs/windows-validation.json). Pliki gry w teście instalatora są syntetyczne; przejazd w KRP i fizyczne urządzenia na Windows10/11 wymagają próby odbiorcy. [Instrukcja Windows/Codex](WINDOWS.md).

10 KM i dane floty: [S8 Race](https://s8race.pl/gokarty/). 186 kg gokarta i wymiary RSX2: [SODIKART](https://www.sodikart.com/en-gb/karts/rental/rsx2-43.html). 5 s boosta na okrążenie: [opis S8](https://s8race.pl/%E2%9A%A1-boost-extra-moc-%E2%9A%A1/). **Przyrost +30%, czyli 13 KM, jest założeniem**, nie opublikowanym pomiarem S8. Ogranicznik pozostaje 4042 RPM, nominalnie około 60 km/h; boost go nie zmienia.

To profil treningowy na seryjnym podwoziu, oponach i modelu wizualnym KRP, nie dokładny CAD ani zmierzona dynamika RSX2. Geometria toru jest rekonstrukcją; wysokości, hala i wygładzenie rampy zawierają założenia. Czasy z gry nie są prognozą prawdziwego okrążenia. Nie zwiększano arbitralnie przyczepności tyłu po zgłoszeniu poślizgu: usunięto błędne podawanie pełnej mocy bez boosta.

## Przywrócenie poprzednich ustawień

Zamknij KRP. W raporcie `s8-installation.json` każdy wpis `installed` ma `target` i `backup`. Przywróć cel z podanej kopii; jeśli `backup` jest pusty, cel został utworzony przez instalator. Zrób kopię swoich późniejszych zmian przed przywracaniem profilu. Nie usuwaj całego folderu `mods` ani `plugins`. Dalszą reinstalację wykonuj tym samym instalatorem, który zachowa kolejne kopie.
