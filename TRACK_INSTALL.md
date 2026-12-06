# S8 Race V3 — instalacja samego toru

Tor halowy inspirowany S8 Race, al. Katowicka 68, 05-830 Nadarzyn, Polska. Nieoficjalna rekonstrukcja; V3 to nazwa wersji projektu. [S8 Race — lokalizacja](https://s8race.pl/kontakt/).

1. Potrzebujesz własnej gry Kart Racing Pro. Uruchom ją przynajmniej raz, aby utworzyła folder dokumentów, i zamknij przed kopiowaniem.
2. W paczce znajdź `tracks/s8_race_v3`. W pełnej paczce/repozytorium jest to `track/s8_race_v3`.
3. Skopiuj **cały folder s8_race_v3** do `mods/tracks/` w dokumentach KRP. Zachowaj wcześniejszy folder jako kopię, jeśli aktualizujesz tor. Nie usuwaj pozostałych modów.
4. Uruchom KRP → Testing → **S8 Race V3 - Nadarzyn, Poland** → To Track.

Typowe ścieżki:

```text
Windows:
Documents\PiBoSo\Kart Racing Pro\mods\tracks\s8_race_v3

Linux / Steam Proton, we właściwej bibliotece Steam:
steamapps/compatdata/415600/pfx/drive_c/users/steamuser/Documents/PiBoSo/Kart Racing Pro/mods/tracks/s8_race_v3
```

Folder Dokumenty może znajdować się w OneDrive lub innym miejscu. W razie wątpliwości użyj już istniejącego folderu PiBoSo z aktywnym profilem. W docelowym `s8_race_v3` bezpośrednio muszą leżeć `s8_race_v3.ini`, `.map` i `.trp`, bez drugiego folderu o tej samej nazwie w środku.

Sam tor nie zmienia kalibracji, skrętu, FFB ani gokartów. Nie wymaga Pythona, pluginów boosta ani MOZA. Użyj dowolnego gokarta ze swojej gry; opcjonalny profil SODI jest w osobnej pełnej paczce.

Zalecany tryb: jednoosobowe Testing. Multiplayer nie był weryfikowany. `bestline.tl` to pomocnicza oś, nie rekomendacja linii przejazdu. Około595,66m modelu; rampa, wysokości i hala są rekonstrukcją, nie pomiarem.

## Instrukcja dla agenta

Ustal właściwy folder dokumentów KRP odbiorcy, sprawdź sumy plików z SHA256_TRACK.json (sam tor) lub SHA256.json (pełna paczka), zachowaj kopię istniejącego `mods/tracks/s8_race_v3`, skopiuj wyłącznie ten tor i porównaj sumy plików po instalacji. Nie zamykaj działającej gry bez polecenia. Nie zmieniaj profilu ani kierownicy przy instalacji samego toru. Uruchom grę na prośbę użytkownika, a ładowanie toru potwierdź przez UI lub próbę użytkownika.

## English

With Kart Racing Pro closed, copy the complete `s8_race_v3` directory from the archive's `tracks/` into your KRP documents `mods/tracks/` folder. Back up an older version first. Select **S8 Race V3 - Nadarzyn, Poland** in Testing. No Python, wheel configuration or boost plugin is needed for the track alone. This is an unofficial reconstruction for single-player practice.
