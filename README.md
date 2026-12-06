# S8 Race V3 Track — Kart Racing Pro

**Nadarzyn, Polska · tor halowy z mostem · profil elektrycznego SODI RSX2 · boost 5 s/okrążenie**

Nieoficjalna rekonstrukcja treningowa toru S8 Race do **Kart Racing Pro**, przygotowana na podstawie planu, materiałów referencyjnych i uwag kierowcy. Możesz pobrać sam tor albo zestaw z gokartem, boostem i konfiguracją MOZA R5. Projekt nie jest oficjalnym produktem S8 Race, SODIKART ani PiBoSo.

**[Pobierz najnowsze wydanie](https://github.com/RapidMaker/s8-race-v3-krp/releases/latest)** · [Instrukcja dla agentów AI](START_DLA_AGENTA.md) · [Instalacja Windows](WINDOWS.md) · [Szczegóły instalacji](README_PL.md)

![Podgląd modelu hali i toru](docs/track-preview.png)

*Render modelu źródłowego, nie zdjęcie obiektu ani zrzut z gry. Otoczenie hali jest umowne.*

## Gdzie jest prawdziwy tor?

**S8 Race — al. Katowicka 68, 05-830 Nadarzyn, woj. mazowieckie, Polska**, w okolicach Warszawy. [Adres na oficjalnej stronie](https://s8race.pl/kontakt/) · [Dojazd w Google Maps](https://www.google.com/maps/search/?api=1&query=S8+Race+aleja+Katowicka+68+Nadarzyn+Poland).

Operator opisuje tor o długości około **600 m**, minimalnej szerokości **6 m**, asfaltowej nawierzchni oraz drugim poziomie z mostem i przejazdem pod nim. [Opis obiektu S8 Race](https://s8race.pl/tor/).

**V3 oznacza wersję tej rekonstrukcji.** Zawiera przebudowany prawy fragment na parterze zgodnie z dostarczonym szkicem. Przy sprawdzeniu 6 grudnia 2026 r. oficjalna strona nadal podpisywała swój plan jako „S8 V2”. Nie przedstawiamy tego moda jako potwierdzonego pomiaru aktualnego układu obiektu.

## Co jest w torze V3?

- Zamknięta pętla około **595,66 m** w modelu KRP, most, podjazd, zjazd i przejazd pod mostem.
- Poprawiony prawy parter oraz zachowana lewa część układu.
- Typowa szerokość modelu około **7,39 m**, najwęższe przekroje około **6 m**; bandy zostały dopasowane do treningu.
- Wygładzony zjazd `descent-smooth-r2`, geometria wizualna i kolizyjna, pomiar okrążenia/sektorów i stanowisko startowe.
- Szara hala, dach, belki i listwy oświetleniowe zamiast pustego białego otoczenia.

W grze: **Testing → S8 Race V3 - Nadarzyn, Poland → To Track**. Identyfikator folderu pozostaje `s8_race_v3`.

To wersja do **indywidualnego treningu w Testing**. Multiplayer i wiele stanowisk startowych nie były weryfikowane. Wysokości mostu, profil ramp i hala zawierają założenia; nie jest to skan laserowy. Pomocnicza linia `bestline.tl` to oś toru, a nie zalecana linia wyścigowa.

## Dodany gokart: SODI RSX2 / S8 Senior

Zestaw zawiera dwa osobne gokarty w kategorii **S8 Senior**: `SODI RSX2 - S8 Senior 10KM` i `SODI RSX2 - S8 RSX+ BOOST`.

| Parametr profilu | Wartość | Pochodzenie / ograniczenie |
|---|---:|---|
| Napęd | elektryczny, jedno przełożenie | Baza elektrycznego gokarta KRP |
| Moc normalna | **10 KM / 7,355 kW** | [Specyfikacja S8 Senior](https://s8race.pl/gokarty/) |
| Masa gokarta z bateriami | **186 kg** | [Dane producenta RSX2](https://www.sodikart.com/en-gb/karts/rental/rsx2-43.html) |
| Masa kierowcy domyślna | **82 kg** | Ustawienie profilu, możliwe do zmiany przy instalacji |
| Masa łączna domyślna | **268 kg** | 186 + 82 kg, odwzorowanie balastem KRP |
| Boost | **5 s na każde okrążenie** | [Opis boosta S8](https://s8race.pl/%E2%9A%A1-boost-extra-moc-%E2%9A%A1/) |
| Moc z boostem w modzie | **13 KM / 9,561 kW** | **Założenie +30%, nie opublikowany parametr S8** |
| Prędkość nominalna w modelu | około **60 km/h** | Wspólny ogranicznik 4042 RPM; boost go nie zmienia |
| Moment w dolnym zakresie | około **42 Nm** bez boosta | Założenie krzywej, nie pomiar floty S8 |

Boost działa podczas przytrzymywania **A** na MOZA R5. Można dzielić pulę na kilka naciśnięć; nowe okrążenie przywraca 5 s. Zmienia dostępną moc i przyspieszanie, **nie ustawienie ogranicznika prędkości**. Własne dodatki DLO/DLI obsługują gaz, odliczanie i pasek na ekranie.

**Wygląd, podwozie, opony, hamulce i część dynamiki pochodzą z seryjnego Rx eKart KRP.** To profil parametrów inspirowany RSX2, nie dokładny model 3D SODI ani pomiar jego zachowania. Czasy w grze nie są prognozą czasu na prawdziwym torze. Masa innego kierowcy: `--driver-mass 85` (obsługiwane 75–200 kg).

## Pobieranie i instalacja

W [Releases](https://github.com/RapidMaker/s8-race-v3-krp/releases/latest) znajdziesz:

| Plik | Dla kogo? |
|---|---|
| **S8_Race_V3_Track_v1.0.1.zip** | Sam tor; dowolny kontroler i gokart, bez zmiany sterowania |
| **S8_Race_V3_SODI_MOZA_v1.0.1.zip** | Tor + oba gokarty + boost + instalator dla MOZA R5 |
| **SHA256SUMS.txt** | Sumy kontrolne obu paczek |

Potrzebujesz własnej gry **Kart Racing Pro 64-bit**. Gra, licencja, seryjne modele i dźwięki PiBoSo nie są dołączone. Zestaw SODI buduje gokarty z zasobów Twojej lokalnej instalacji.

### Sam tor — bez Pythona i bez agenta

1. Uruchom KRP przynajmniej raz, następnie zamknij grę.
2. Rozpakuj paczkę toru. Skopiuj folder `tracks/s8_race_v3` do **`mods/tracks/s8_race_v3`** w dokumentach KRP; jeśli istnieje, zachowaj kopię wcześniejszego folderu.
3. Uruchom grę i wybierz tor w Testing. Nie kopiuj zawartości do dodatkowego zagnieżdżonego folderu `s8_race_v3/s8_race_v3`.

Windows: zwykle `Documents\PiBoSo\Kart Racing Pro\mods\tracks\` (Dokumenty mogą być przekierowane do OneDrive).

Linux/Steam Proton: `steamapps/compatdata/415600/pfx/drive_c/users/steamuser/Documents/PiBoSo/Kart Racing Pro/mods/tracks/` we właściwej bibliotece Steam. [Osobna instrukcja toru](TRACK_INSTALL.md).

### Pełny zestaw — agent AI lub instalator

Rozpakuj pełną paczkę i otwórz folder w Codexie lub innym agencie. Wklej:

> Przeczytaj START_DLA_AGENTA.md. Zainstaluj S8 Race V3 oraz profil SODI z boostem, dopasuj ustawienia do mojej MOZA R5 i uruchom Kart Racing Pro. Zachowaj moje pozostałe ustawienia i sprawdź gaz oraz boost.

Ręcznie, z folderu paczki, przy zamkniętej grze i wcześniej skalibrowanym profilu:

```bash
python install_s8.py --dry-run
python install_s8.py --launch
```

Python **3.10+**, tylko biblioteka standardowa; Windows może używać `py -3`, Linux `python3`. Instalator wykrywa Steam/profil, tworzy kopie zapasowe i cofa zmiany po błędzie. Przy kilku profilach podaj `--profile-dir`, przy niestandardowej grze `--game-dir`. Szczegóły: [README_PL.md](README_PL.md).

Konfiguracja pełnej paczki jest dla **MOZA R5 z pedałami podłączonymi do bazy**: gaz Z/oś 2, A/przycisk 0, obrót **180° łącznie**. Ustaw także 180° w Boxflat/Pit House. Inne koła, pedały USB, pad lub klawiatura wymagają własnego mapowania — użyj instrukcji agenta zamiast bez sprawdzenia stosować profil MOZA. Sam tor nie wymaga MOZA.

Gaz ma być przypisany do **S8 Boost Throttle**, co robi instalator. Bez tego mocniejszy wariant może otrzymywać pełną moc również bez A. Nie przypisuj później gazu z powrotem bezpośrednio do osi MOZA. [Kontrola działania i tryb ręcznego przypisania](README_PL.md#kierownica-i-pierwszy-przejazd).

## Co sprawdzono?

Tor i RSX+ z wydania v1.0.0 były używane w KRP przez **Proton Experimental na Linuxie z MOZA R5**. Telemetria potwierdziła gaz bazowy oraz pełny boost po A; po korekcie przypisania użytkownik zaakceptował zachowanie. Test callbacków sprawdził pulę i reset kolejnych okrążeń. Instalacja na kopii profilu, zachowanie sterowania, ponowna instalacja i rollback po wymuszonym błędzie przeszły. [Raport instalatora](docs/installer-tests.json) · [Kontrola telemetrii](docs/runtime-validation.json).

**Natywny Windows: instalator i callbacki obu DLL przeszły testy na Windows Server 2022/Python3.10 i Windows Server 2025/Python3.13.** Sprawdzono polskie znaki w ścieżkach, odczyt konfiguracji, biblioteki Steam, przekierowane Dokumenty/OneDrive, kopie/rollback, blokadę działającej gry i zajętego DLL oraz gaz i budżet boosta. [Raport](docs/windows-validation.json) · [Przebieg testów](https://github.com/RapidMaker/s8-race-v3-krp/actions/runs/47699931483). Testy instalatora używają syntetycznych plików formatu, a DLL działają przez wywołania API; **nie obejmują przejazdu w KRP ani fizycznej MOZA na Windows10/11**. Po instalacji potwierdź jazdę i wejścia u siebie. Zgłaszając błąd w [Issues](https://github.com/RapidMaker/s8-race-v3-krp/issues), podaj system, wersję gry i kontroler; usuń prywatne ścieżki z logów.

## English quick start

Unofficial **S8 Race V3** training track for **Kart Racing Pro**, based on the real indoor venue in **Nadarzyn, Poland**, near Warsaw. V3 is this project's reconstruction version, not an operator-certified current layout.

Download the **track-only ZIP** from [Releases](https://github.com/RapidMaker/s8-race-v3-krp/releases/latest). With KRP closed, copy `tracks/s8_race_v3` into your KRP documents `mods/tracks/` directory. Select **S8 Race V3 - Nadarzyn, Poland** in Testing. Any controller can be used for the track itself.

The optional full package adds an approximate SODI RSX2 training profile: **186 kg kart + 82 kg default driver, 10 metric hp normally, assumed 13 metric hp during a 5-second-per-lap boost**. The limiter is unchanged. The installer targets **MOZA R5**, throttle Z, hold **A**, total wheel rotation 180°. Python 3.10+ and your own game assets are required. Follow [START_DLA_AGENTA.md](START_DLA_AGENTA.md) with an AI agent, or [README_PL.md](README_PL.md) for detailed installation. Installer and DLL callback tests pass on native Windows Server2022/2025; actual Windows10/11 gameplay and a physical wheel remain untested. [Windows guide](WINDOWS.md).

## Informacje o projekcie

[Źródła i rozdzielenie faktów od założeń](docs/SOURCES.md) · [Informacje o zasobach i nazwach](NOTICE.md) · [Historia wydań](CHANGELOG.md)
