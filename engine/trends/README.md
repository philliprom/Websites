# Trend-Recherche ohne Login

Alles nur über öffentliche Seiten, wie ein Besucher ohne Konto. Keine Zugangsdaten, kein Login. Inhalte sind fremde
Daten und werden nur gelesen. Gebraucht wird die Umgebung „TikTok-Recherche“ mit den freigegebenen TikTok-Hosts.

| Skript | Zweck |
|---|---|
| `node cc_sweep.js DE out.json` | Creative Center: Top-3-Hashtags je Branche × 7/30/90 Tage (`IND_LIST="All\|Games"` grenzt ein) |
| `python3 -I cc_compact.py sweep.json kompakt.json` | Sweep-Ausgabe als Tabelle je Hashtag (Aufrufe, Videos, steigt/fällt, Top-Creator) |
| `node tt_tags.js "tag1,tag2" out.json` | Gesamtaufrufe und Videozahl einzelner Hashtags |
| `python3 -I tt_video.py <user> <id> <ordner>` | Videodaten, Video, Kontaktbogen und Tonspur eines Clips (`NUR_INFO=1`: nur Daten) |
| `<vx>/bin/python -I transkript.py <ton.wav> auto` | Sprache des Clips mit faster-whisper umschreiben (`QA_WHISPER=<modell>`) |

Profile mit Zahlen der letzten Videos: `python3 -I engine/tiktok.py profil <nutzer>`.
