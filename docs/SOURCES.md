# Źródła i założenia — wydanie v1.0.0

Sprawdzone 6 grudnia 2026 r. Linki wskazują źródła danych, nie poparcie ani współautorstwo projektu.

| Temat | Źródło | Wykorzystanie |
|---|---|---|
| Lokalizacja | https://s8race.pl/kontakt/ | Al. Katowicka68,05-830Nadarzyn, Polska |
| Obiekt i tor | https://s8race.pl/tor/ | Około600m, minimum6m, asfalt, most/drugi poziom. Strona nadal opisuje plan jakoS8V2. |
| Gokart Senior | https://s8race.pl/gokarty/ | Elektryczna flota SODI, Senior10KM. Nie publikuje pełnej krzywej momentu. |
| SODI RSX2 | https://www.sodikart.com/en-gb/karts/rental/rsx2-43.html | Masa186kg z bateriami; długość1,865m, szerokość1,35m. Nie oznacza identycznej geometrii modelu KRP. |
| Boost | https://s8race.pl/%E2%9A%A1-boost-extra-moc-%E2%9A%A1/ | 5s na okrążenie, przytrzymywany przycisk. Bez liczbowego przyrostu mocy. |
| Zakres kierownicy KRP | https://forum.kartracing-pro.com/index.php?topic=3596.0 | Dopasowanie zakresu w grze i bazie; 180° to konfiguracja treningowa, nie pomiar RSX2. |
| API dodatków KRP | https://www.kartracing-pro.com/?page=downloads | Oficjalny interfejs telemetrii DLO i kontrolerów DLI. |

## Założenia projektu

- V3 i zmiany prawego parteru odtworzono z dostarczonych szkiców i uwag. Nie potwierdzono operatorem aktualnej geometrii; nie publikujemy jego planu jako nowego własnego pomiaru.
- Oś modelu KRP595,66m, typowy przekrój7,39m, most3m, umowna hala9m. Zjazd34,72m z łagodnymi przejściami; wartości mają służyć modelowi i wymagają pomiarów do dalszej kalibracji.
- 82kg to zmienialna masa domyślna kierowcy. Masa186kg + kierowca jest odwzorowywana balastem na bazie KRP, bez dokładnego rozkładu masy RSX2.
- +30% mocy/momentu, nominalne60km/h, krzywa około42Nm i przełożenie18/64 są parametrami profilu. 13KM nie jest opublikowaną mocą boosta S8. Krzywa hamowania silnikiem, opony i podwozie pochodzą z KRP.
- Ten sam limiter w obu trybach odwzorowuje relację z jazdy, że boost nie zmienia prędkości maksymalnej; nie jest niezależnym pomiarem sterownika S8.
- Render w README pokazuje model źródłowy, nie rzeczywisty obiekt ani przejazd w silniku gry. Publiczna paczka nie zawiera referencyjnych filmów i zdjęć innych kierowców.

Raporty `installer-tests.json` i `runtime-validation.json` opisują wykonane kontrole. Raport windows-validation.json dokumentuje natywne testy instalatora na syntetycznych plikach oraz callbacków DLL (WindowsServer2022/2025). Przejazd w KRP z fizyczną MOZA na Windows10/11 oraz multiplayer pozostają nieweryfikowane.
