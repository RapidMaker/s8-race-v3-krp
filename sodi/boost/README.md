# Dodatek boosta

Instrukcja użytkownika: `../../README_PL.md`. Instalację obu wariantów, własnych pluginów i przypisania gazu wykonuje `../../install_s8.py`.

Binaria w `bin` to Win64 DLO (telemetria/HUD) oraz DLI (wirtualny gaz). Źródła C służą inspekcji działania; krzywe muszą odpowiadać sumom w `plugin-manifest.json`. Gaz: MOZA R5 oś Z, boost: przytrzymanie A. Czas 5 s/okrążenie, przyrost mocy +30% to założenie. Ogranicznik obrotów bez zmian.

`configure_profile.py` potrafi osobno przypisać wirtualny gaz i ustawić 180° w profilu KRP, zachowując inne kontrolery. `set_moza_rotation.py` dotyczy Linux/Boxflat Flatpak i ma oddzielne wymagania sprzętowe. Nie uruchamiaj go na Windows.
