# isiBalik – Freigabe

Steuert, **welche Rechner isiBalik starten dürfen** (Verwendungsschutz). isiBalik
prüft beim Start online diese Liste; nur freigegebene Rechner laufen.

> Dieses Repo enthält **nichts Vertrauliches**: nur pseudonyme Rechner-Kennungen
> (Hashes) und eine Signatur. Das Hauptprojekt bleibt privat.

## Rechner freischalten
1. Rechner-Kennung besorgen: isiBalik zeigt sie an, wenn der Start verweigert wird
   (sie wird dir bei einem nicht freigegebenen Start auch automatisch per Mail gemeldet).
2. In [`erlaubt.txt`](erlaubt.txt) eine Zeile mit der Kennung hinzufügen, committen.
3. Fertig – nach wenigen Minuten (CDN-Zwischenspeicher) läuft isiBalik dort.

## Rechner sperren
Die Zeile in `erlaubt.txt` entfernen oder mit `#` auskommentieren, committen.
Die Sperre greift beim nächsten Start dieses Rechners.

## Wie es funktioniert
- Nach jedem Commit signiert die GitHub-Action (`.github/workflows/signieren.yml`)
  die Liste mit dem geheimen Schlüssel (GitHub-Secret `FREIGABE_PRIVATE_KEY`) zu
  `freigabe.json`.
- isiBalik lädt `freigabe.json`, prüft die Signatur mit dem eingebauten öffentlichen
  Schlüssel (Fälschen unmöglich) und ob die eigene Kennung drinsteht.
- Ohne Internet startet isiBalik nicht (harte Prüfung).

Der **geheime** Schlüssel liegt nur als GitHub-Secret und als lokale Sicherung –
niemals in diesem Repo.
