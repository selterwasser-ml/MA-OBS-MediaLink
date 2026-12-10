# MA OBS MediaLink 1.1 BETA

MediaLink verbindet grandMA3 mit OBS Studio. Szenenwechsel, Bildüberblendung sowie Video- und Audioregeln folgen den OBS-Cues einer festgelegten grandMA3-Sequenz über sACN.

Copyright © 2026 Oliver Cassel · Für Farin und Bela.

## OBS-Tracking in 1.1 BETA

Tracking ist zunächst ausgeschaltet. **Bridge stoppen → OBS-Tracking → Tracking → Speichern → Bridge starten.** Die Einstellung wird für die gewählte Kombination aus Datenpool und Lesesequenz gespeichert. Unter „Nur eigene Notes“ bleibt das bisherige Verhalten erhalten.

Eine `OBS:`-Note gilt ab ihrer Cue bis zur nächsten eigenen OBS-Note. Beispiel: Cue 1 `OBS:1`, Cue 4 `OBS:2`; Cue 2/3 erben Szene 1, Cue 5 und folgende Szene 2. Rückwärts und direkte Gotos werden anhand der Cue-Reihenfolge aufgelöst. Innerhalb desselben Abschnitts wird kein neuer OBS-Aufruf geschickt, damit ein laufendes Video weiterläuft. Eine erneut ausdrücklich gesetzte OBS-Note beginnt einen neuen Abschnitt, auch bei gleicher Szenennummer.

Die Notes bleiben unverändert. Geerbte Cues erhalten denselben direkten Fade-Zielwert wie ihre Ursprungs-Cue; bestehende IndivFades bleiben beim Schreiben erhalten. Nur eigene OBS-Szenen-Notes benötigen eine der 1024 logischen Positionen. Beim Abschalten des Trackingmodus entfernt der nächste Abgleich die automatisch geschriebenen Werte der Cues ohne eigene OBS-Note.

Vor der ersten OBS-Note erfolgt kein automatischer Szenenaufruf. `OBS:OFF` unterbricht die Vererbung bis zur nächsten gültigen OBS-Szenen-Note und lässt die aktuelle OBS-Szene stehen. Eine ungültige OBS-Note unterbricht die Vererbung ebenfalls und wird in der Diagnose angezeigt. Normale Notes unterbrechen Tracking nicht. Wird eine Szenen-Note gelöscht oder eine Cue verschoben, wird die Zuordnung neu aus der Reihenfolge berechnet.

Status und Diagnose zeigen beispielsweise **„Cue 3 → OBS:1 · geerbt aus Cue 1“**.

Zum Testen: Vorwärts und rückwärts durch Cue 1–5 gehen, direkt auf Cue 3 springen, innerhalb Cue 1–3 ein Video weiterlaufen lassen, eine Zwischen-Cue einfügen, eine OBS-Note entfernen und individuelle Fadezeiten prüfen. Die automatischen Tests ersetzen den Praxistest auf grandMA3/OBS nicht.

## Version und Download

Tracking-Testversion: **OBS-Plugin 1.1.0 / grandMA3-Plugin 1.1 BETA**, Windows x64, OBS 33.
Der bisherige Aufbau wurde vom Anwender mit OBS 33.0.1 und grandMA3 2.5.0.3 getestet. Die neuen Korrekturen werden zusätzlich durch automatische Regressionstests und den Windows-/Installertest geprüft. Ein zusätzlicher manueller End-to-End-Test der neuen Binärdatei wird dadurch nicht behauptet.

Downloads stehen unter [GitHub Releases](https://github.com/selterwasser-ml/MA-OBS-MediaLink/releases).

- `MA_OBS_MediaLink_v101_Setup_x64.exe`: Windows-Installer mit Update und Deinstallation.
- `MA_OBS_MediaLink_v101_Windows_x64.zip`: manuelle Windows-Installation.
- `MA_OBS_MediaLink_MA101.zip`: MA-Importdateien, Fixtureprofile und Anleitungen.
- Quellcodepaket und `SHA256SUMS.txt`: Herkunft und Prüfsummen.

Die macOS-Version ist geplant und nicht Bestandteil dieser Windows-Veröffentlichung.

## Einrichtung und Bedienung

1. [Setup installieren](docs/WINDOWS_INSTALLER.md) oder das [Windows-ZIP](docs/WINDOWS_ZIP.md) verwenden. OBS vor dem Update schließen; bestehende Einstellungen bleiben erhalten.
2. Beide [Fixtureprofile](fixtures/README.md) importieren und als zusammenhängenden Zehn-Kanal-Block patchen. Fade-Fixture: drei Kanäle; Steuerfixture: sieben Kanäle direkt dahinter.
3. XML und Lua aus `grandMA3/MA3/` gemeinsam bereitstellen und das [MA-Plugin importieren](grandMA3/README_START_HIER.md).
4. Bei einer frischen Einrichtung stehen Datenpool **1**, Lesesequenz **1**, Fade-Fixture **900**, Steuerfixture **901** und Steuersequenz **900** bereit. An die eigene Show anpassen; bestehende Einstellungen werden übernommen.
5. In der Lesesequenz Cue-Notes wie `OBS:1` oder `OBS:6` setzen und die Bridge starten. Fade-Werte werden automatisch direkt in Part 0 gespeichert: zunächst 10, 20, 30; zwischen 10 und 20 erhält eine neue Cue 15. Bei Platzmangel wird neu verteilt. Alle 1024 Positionen bleiben verfügbar.
6. Im OBS-Dock oder unter **Werkzeuge → MA OBS MediaLink** Universum, Startadresse und Quellenregeln einrichten. Eine zusätzliche Crossfade-Quelle ist nicht erforderlich.

Die OBS-Nummer entspricht der Szenenreihenfolge. Wird eine OBS-Note entfernt, wird ihr eigener Platz wieder frei: Im Trackingmodus übernimmt die Cue die vorherige Zuordnung; ohne geerbte Zuordnung entfernt der nächste Abgleich ihren gespeicherten Fade-Wert. Das Fade-Fixture bleibt auswählbar und kann IndivFades erhalten.

## Korrekturen in 1.0

**Loop während laufender Wiedergabe:** Eine gespeicherte Änderung wird in die laufende Regel übernommen. Bei vorbereiteten lokalen FFmpeg-Quellen wird das Endverhalten des vorhandenen Decoders angepasst; die Wiedergabeposition bleibt erhalten. Bei VLC und unvorbereiteten Quellen erfolgt das Wiederholen am Medienende über die Mediensteuerung.

**Szenensammlungs-Freigabe:** Ausschalten der Checkbox wirkt sofort auf Video- und Audioregeln. Die Einstellungen bleiben bearbeitbar. Speichern übernimmt den Zustand dauerhaft; Abbrechen stellt den vorherigen Freigabezustand wieder her. Normale OBS-Wiedergabe und eigene OBS-Lautstärkeregler bleiben Sache von OBS.

Details: [Änderungen](CHANGELOG.md), [OBS-Anleitung](OBS/README.md), [MA-Anleitung](grandMA3/README_START_HIER.md).

## Entwicklung

[Build und Tests](docs/BUILD.md) · [Lizenz](LICENSE) · [Drittanbieter](THIRD_PARTY.md).
Quellcode und Fixtures: GPL-2.0-or-later. Das Foto „Farin und Bela“ stammt von Oliver Cassel; siehe Lizenzhinweise.
