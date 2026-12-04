# isiBalik – Freigabe

Steuert, **welche Rechner isiBalik starten dürfen** (Verwendungsschutz). isiBalik
prüft beim Start online diese Liste; nur freigegebene Rechner laufen.

> Dieses Repo enthält **nichts Vertrauliches**: nur pseudonyme Rechner-Kennungen
> (Hashes) und eine Signatur. Das Hauptprojekt bleibt privat.

## Am einfachsten: Handy-Seite
**https://byi77.github.io/isiBalik-freigabe/** — Rechner per Knopfdruck freigeben
oder sperren (auch vom Handy). Einmalig einen GitHub-Token hinterlegen (bleibt nur
im Browser); die Seite ändert nur `erlaubt.txt`, signiert wird automatisch.

## Rechner freischalten (von Hand)
1. Rechner-Kennung besorgen: isiBalik zeigt sie an, wenn der Start verweigert wird
   (sie wird dir bei einem nicht freigegebenen Start auch automatisch als Push gemeldet – ntfy).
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
- **Ablauf & Schutz gegen Zurückspielen:** Die Action signiert die Liste zusätzlich
  **täglich** neu (Cron); jede Liste gilt **7 Tage** (`gueltig_bis`) und trägt ihren
  Ausstellungszeitpunkt (`issued_ts`). isiBalik (ab 1.5.0) lehnt abgelaufene Listen ab
  und solche, die älter sind als eine dort schon gesehene – eine Sperre lässt sich nicht
  mit einer alten Liste umgehen. Fällt die Action länger aus: unter *Actions →
  Freigabeliste signieren → Run workflow* von Hand starten.
- Signierte Inhalte tragen ihren `typ` (`freigabe` bzw. `update`), und ab 1.6.0 hat jeder
  Typ seinen eigenen Schlüssel.
- **Ausfall-Alarm:** Schlägt die Action fehl, schickt sie selbst eine Push (ntfy, Thema
  als Secret `NTFY_TOPIC`). Zusätzlich meldet isiBalik (ab 1.6.1) 1x am Tag, wenn die Liste
  nur noch < 3 Tage gilt oder abgelaufen ist.
- **Nutzungsstatistik (ab 1.6.1/1.6.2):** isiBalik schickt über dasselbe ntfy-Thema beim
  Stoppen eine kurze Sitzungs-Zusammenfassung (Kennung, Laufzeit, Fänge, Tasten, Fehler, Grund).
  Keine Tonaufnahmen; im Programm abschaltbar.
- **Härtung der Action:** Actions auf Commit-SHA gepinnt, nur GitHub-eigene Actions
  erlaubt (Repo-Einstellung, SHA-Pins Pflicht), `ecdsa` aus `signier-pakete.txt` nur mit
  festen Hashes (`--require-hashes --only-binary :all:`), Standardrechte nur lesen,
  `main` ohne Force-Push und Löschen.
- **Push-Links prüfen:** Rechnername und Kennung in der Push stammen vom anfragenden
  Rechner. Die Freigabeseite warnt bei vorausgefüllten Werten; nur erwartete Kennungen
  freigeben und die Seite sonst nur über das eigene Lesezeichen öffnen.

## Updates
`update2.json` (ab isiBalik 1.6.0) zeigt auf ein eigenes Release **vX.Y.Z** dieses
Repos mit der `isiBalik.exe` (feste URL je Version) und ist mit dem
**Update-Schlüssel** signiert. Der liegt nur auf dem Build-PC (DPAPI, plus
passwortgeschützte Sicherung) – **nie** hier oder als GitHub-Secret. Die Signier-Action
kann deshalb kein Update unterschreiben, auch wenn ihr Secret abhandenkäme.
`min_version` erzwingt ein Update älterer Versionen (`publish.bat --pflicht`).

`update.json` (alter Schlüssel = Freigabe-Schlüssel) lesen nur Versionen bis 1.5.5.
Sie zeigt fest per Pflicht-Update auf 1.6.0 und wird nicht mehr geändert.

Öffentlich liegen nur die aktuelle Version und das Release v1.6.0 (Ziel für alte
Versionen); ältere Releases löscht `publish.bat` automatisch. Die exe ist öffentlich
ladbar, läuft aber nur auf freigegebenen Rechnern.

Der **geheime** Freigabe-Schlüssel liegt nur als GitHub-Secret und lokal auf dem
Build-PC (DPAPI, plus passwortgeschützte Sicherung) – niemals in diesem Repo.
