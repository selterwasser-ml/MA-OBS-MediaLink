# MA OBS MediaLink – grandMA3 1.1 BETA

Tracking-Testversion: MA-Plugin 1.1 BETA zusammen mit OBS-Paket 1.1.0.
Die automatische Cue-Wertvergabe aus MA v0.43 bleibt erhalten. Das bestehende
3+7-Kanal-Protokoll und die beiden Fixtureprofile bleiben kompatibel.

## Import und Einrichtung

1. Die neue Version zunächst in einer Showkopie prüfen.
2. `MA3/MA_OBS_MediaLink.xml` und die gleichnamige Lua-Datei gemeinsam
   in den MA-Plugin-Importordner legen. XML importieren; beide Komponenten
   (Bedienung und Autostart) gehören zu demselben Plugin.
3. Unter Einrichtung Datenpool, auszulesende Sequenz, Fade-Fixture,
   Steuer-Fixture, Steuersequenz und Startverhalten festlegen.
   Beim ersten Öffnen ohne gespeicherte Konfiguration gelten: Datenpool 1, Lesesequenz 1, Fade-Fixture 900, Steuerfixture 901, Steuersequenz 900.
   Bestehende Einstellungen werden übernommen; frühere Vergabeeinstellungen entfallen.
4. Fixtures wie bisher patchen, siehe `fixtures/README.md`. Diagnose prüfen.
5. An den gewünschten Cues eine Note wie `OBS:1` oder `OBS:12` eintragen.
   Die Zahl bezeichnet weiterhin die Position in der OBS-Szenenliste.
6. Bridge starten. Beim ersten Timerlauf und danach ungefähr einmal pro
   Sekunde werden direkte Fade-Werte in Cue Part 0 abgeglichen.

## OBS-Tracking in 1.1 BETA

Tracking ist zunächst ausgeschaltet. **Bridge stoppen → OBS-Tracking → Tracking → Speichern → Bridge starten.** Die Einstellung wird für die gewählte Kombination aus Datenpool und Lesesequenz gespeichert. Unter „Nur eigene Notes“ bleibt das bisherige Verhalten erhalten.

Eine `OBS:`-Note gilt ab ihrer Cue bis zur nächsten eigenen OBS-Note. Beispiel: Cue 1 `OBS:1`, Cue 4 `OBS:2`; Cue 2/3 erben Szene 1, Cue 5 und folgende Szene 2. Rückwärts und direkte Gotos werden anhand der Cue-Reihenfolge aufgelöst. Innerhalb desselben Abschnitts wird kein neuer OBS-Aufruf geschickt, damit ein laufendes Video weiterläuft. Eine erneut ausdrücklich gesetzte OBS-Note beginnt einen neuen Abschnitt, auch bei gleicher Szenennummer.

Die Notes bleiben unverändert. Geerbte Cues erhalten denselben direkten Fade-Zielwert wie ihre Ursprungs-Cue; bestehende IndivFades bleiben beim Schreiben erhalten. Nur eigene OBS-Szenen-Notes benötigen eine der 1024 logischen Positionen. Beim Abschalten des Trackingmodus entfernt der nächste Abgleich die automatisch geschriebenen Werte der Cues ohne eigene OBS-Note.

Vor der ersten OBS-Note erfolgt kein automatischer Szenenaufruf. `OBS:OFF` unterbricht die Vererbung bis zur nächsten gültigen OBS-Szenen-Note und lässt die aktuelle OBS-Szene stehen. Eine ungültige OBS-Note unterbricht die Vererbung ebenfalls und wird in der Diagnose angezeigt. Normale Notes unterbrechen Tracking nicht. Wird eine Szenen-Note gelöscht oder eine Cue verschoben, wird die Zuordnung neu aus der Reihenfolge berechnet.

Status und Diagnose zeigen beispielsweise **„Cue 3 → OBS:1 · geerbt aus Cue 1“**.

Zum Testen: Vorwärts und rückwärts durch Cue 1–5 gehen, direkt auf Cue 3 springen, innerhalb Cue 1–3 ein Video weiterlaufen lassen, eine Zwischen-Cue einfügen, eine OBS-Note entfernen und individuelle Fadezeiten prüfen. Die automatischen Tests ersetzen den Praxistest auf grandMA3/OBS nicht.

## Automatische Werte

Eine neue Sequenz erhält zunächst 10, 20, 30 usw. Zwischen vorhandenen
Werten werden freie Ganzzahlen genutzt: Zwischen 10 und 20 zuerst 15.
Mehrere gleichzeitig eingefügte Cues werden in ihrer Cue-Reihenfolge verteilt.
Bestehende Werte bleiben erhalten, solange sie eindeutig und aufsteigend sind.
Beim Anhängen wird zunächst mit Abstand 10 weitergearbeitet.

Ist die benötigte Lücke voll, reicht der Bereich am Ende nicht mehr oder
sind durch Kopieren/Verschieben doppelte bzw. vertauschte Werte entstanden,
wird die gesamte Lesesequenz neu verteilt. Bis 102 Cues sind Abstände von 10
möglich; danach verwendet die Neuverteilung kleinere Abstände. Es stehen
weiterhin genau 1024 logische Positionen (0–1023) mit der bisherigen
24-Bit-Skalierung zur Verfügung. Bei 1024 Cues werden alle Positionen benutzt.
Mehr als 1024 gültige eigene OBS-Szenen-Notes werden vor dem Schreiben abgewiesen. Geerbte Cues verbrauchen keine weiteren Positionen.
Die logischen Zahlen sind keine Prozentwerte und keine Fadezeiten.

Im Trackingmodus wird nach dem Entfernen einer OBS-Note die vorherige Zuordnung übernommen, sofern vorhanden. Der eigene Platz wird wieder frei.

Ohne geerbte Zuordnung wird beim nächsten Abgleich der ausdrücklich
gespeicherte VideoCrossfade-Wert des eingerichteten Fade-Fixtures aus Part 0
entfernt. Die Nummer ist anschließend wieder frei. Ohne ausdrücklich
gespeicherten Wert gilt das normale MA-Tracking weiter; das Entfernen
speichert also keinen Null- oder Release-Wert. Eine ungültige OBS-Note wird
als Diagnoseproblem behandelt und ist keine Löschanforderung.

Das Fade-Fixture ist in dieser Lesesequenz für MediaLink reserviert. Seine
Werte werden vom Plugin verwaltet, auch wenn sie zuvor manuell angelegt wurden.
Die direkte Zuordnung in den Cues bleibt beim Neustart erhalten.

## IndivFades und vorhandene Shows

Das Fade-Fixture bleibt normal auswählbar. IndivFades und individuelle Delays
können in den Cues bearbeitet werden. Neue Werte werden gezielt mit Merge
gespeichert; das Plugin aktiviert nur den absoluten Wert, keine Zeitschicht.
Vorhandene Fade-/Delay-Felder werden nach dem Schreiben auf Erhalt geprüft.
Cue-Namen, Notes, allgemeine Cue-Zeiten und andere Fixtures werden nicht
bearbeitet. Das Fade-Fixture gehört in Part 0; Daten dieses Fixtures in
weiteren Parts führen zu einer Meldung statt einer stillen Änderung.

Solange das Fade-Fixture Programmer-Daten enthält, wartet ein erforderlicher
Abgleich. Das Plugin leert keinen fremden Programmer und stellt die Auswahl
über eine temporäre Gruppe wieder her. Für einen automatischen Abgleich die
Bearbeitung des Fade-Fixtures im Programmer abschließen und freigeben.

Alte Referenzen werden in direkte Werte umgewandelt. Vorhandene Poolobjekte
werden dabei nicht gelöscht, da sie auch außerhalb der Lesesequenz verwendet
sein können. Der neue Betrieb erzeugt, benötigt und verwaltet keine solchen
Poolobjekte mehr; die frühere Bedienseite und ihre Einstellungen entfallen.

Quellwerte werden vor dem Versand der passenden Steuerdaten abgeglichen.
Bei einem Schreib- oder Rücklesefehler stoppt die Bridge; es gibt keine
automatische Wiederholung des fehlgeschlagenen Schreibvorgangs. Bereits
ausgeführte Änderungen werden bei einem späteren Fehler nicht automatisch
zurückgerollt. Ursache prüfen, dann die Bridge gezielt neu starten.
Eine Neuverteilung ändert nicht durch sich selbst die bereits aktive Szene.

## Teststand und Praxistest

Automatische Tests unter Lua 5.4 bestanden: Vergabe, Zwischenwerte, volle
Lücken, Neuverteilung, Löschen/Wiederverwenden, Kopieren/Verschieben,
Neustart, Umstieg, IndivFades im Testadapter, andere Fixture-Daten,
1024 Cues und Überlauf, 600 Bearbeitungszyklen, Schreib-/Rücklesefehler,
Sender-Sperre, Steuerdaten, Startverhalten und Oberfläche. Die importierbare
Lua-Datei enthält nachweislich genau den aktuellen Kern.

Der Anwender hat v0.43 am 11. November 2026 ausprobiert und die Funktion
mit „funktioniert top“ bestätigt. Der genaue Testumfang und die verwendeten
Versionen wurden für diesen Durchlauf nicht gesondert dokumentiert.
Der Adapter bildet weder den MA-Store-/Tracking-Mechanismus noch physische
DMX-Ausgabe oder zeitgleiche Änderungen anderer Stationen vollständig ab.
Vor allem Merge mit bestehenden IndivFades und das Entfernen in einer
getrackten Sequenz müssen auf der eingesetzten MA-Version geprüft werden.

Für weitere gezielte Praxistests: OBS-Cues mit verschiedenen IndivFades anlegen,
Bridge starten, Cue zwischen 10 und 20 einfügen, Note entfernen und wieder
setzen, eine Lücke ausschöpfen und anschließend neu starten. Werte,
IndivFades, Tracking und Szenenaufrufe dabei kontrollieren. Änderungen und
Neuverteilungen zunächst außerhalb laufender Übergänge prüfen.

## Quellcode und Tests

Kern: `source/medialink_core.lua`.
Erzeugen: `python grandMA3/tools/build_plugin.py`.
Konsistenz: `python grandMA3/tools/build_plugin.py --check`.
Regressionen: im Ordner `grandMA3` mit Lua 5.4 oder neuer
`lua tests/test_medialink.lua` ausführen.

Copyright © 2026 Oliver Cassel. Für Farin und Bela.
GPL-2.0-or-later, siehe LICENSE.
