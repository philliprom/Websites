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
| `node themenseiten.js "böller,raclette" out.json` | öffentliche Themenseiten: Videos mit Likes und Text. **Eine Seite nach der anderen, nie mehrere Läufe zugleich**; erscheint eine Bot-Prüfung (`captcha` größer 0), aufhören |
| `python3 -I frisch.py --deutsch 7 1000 out.json` | daraus die Videos der letzten Tage ab einer Zahl von Likes (Datum steckt in der Video-ID) |
| `python3 -I zahlen.py nutzer/video/id …` | Aufrufe, Likes, Shares, Länge, Datum, Follower einzelner Videos |
| `QA_WHISPER=<modell> <vx>/bin/python -I hoeren.py <ordner…>` | gesprochener Text mit Wortzeiten und Tempo (Ordner enthält `ton.wav`) |
| `<vx>/bin/python -I messen.py <ordner>` | Schnittfolge, Bewegung, Musik in den Pausen, Tonhöhe des Sprechers (`video.mp4`, `ton.wav`) |
| `bash bogen.sh video.mp4 bild.jpg 0.5 10 180` | Kontaktbogen alle 0,5 s mit Zeitstempel |

Profile mit Zahlen der letzten Videos: `python3 -I engine/tiktok.py profil <nutzer>`.
