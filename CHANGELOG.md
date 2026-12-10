# Änderungen

## 1.1.0-beta.1 – OBS-Tracking

- Wählbarer Trackingmodus pro Datenpool/Lesesequenz, standardmäßig aus.
- Geerbte OBS-Zuordnung für Rückwärts und direkte Gotos; keine zusätzlichen Szenenaufrufe innerhalb eines Abschnitts.
- Unveränderte Notes, gemeinsame Fade-Zielwerte und Erhalt von IndivFades.
- Eigene OBS-Notes belegen die 1024 Positionen; Zwischen-Cues benötigen keine zusätzlichen Positionen.
- OBS:OFF, Herkunft in Status/Diagnose und per-sequenzbezogene Speicherung.
- Neue Regressionen einschließlich 1100 Cues und Kaltstart auf geerbter Cue.

## Version 1.0.0 – 7. Dezember 2026

- Erste reguläre Windows-x64-Version: OBS-Plugin 1.0.0 und grandMA3-Plugin 1.0.
- Loop-Änderungen werden nach dem Speichern auch für bereits laufende Medienregeln übernommen. Wiedergabeposition und manueller Pause-/Stop-Zustand bleiben erhalten.
- Gespeicherte Regeln werden in die laufende Mediensteuerung übernommen, ohne die Quelle oder den Startauslöser neu anzulegen. Nicht gespeicherte Entwürfe bleiben getrennt.
- Die Freigabe „Video- und Audiosteuerung für diese Szenensammlung“ wirkt jetzt unmittelbar auf die Ausführung. Ausschalten entfernt temporäre Audioregeln und gibt native Quelleneinstellungen zurück. Bearbeiten bleibt möglich; Abbrechen stellt den vorherigen Freigabezustand wieder her.
- Neue MA-Vorgaben ausschließlich für die Ersteinrichtung: Datenpool 1, Lesesequenz 1, Fade-Fixture 900, Steuerfixture 901, Steuersequenz 900. Gespeicherte Showwerte bleiben erhalten.
- Erweiterte Regressionstests und Upgradeprüfung von der veröffentlichten v0.46.0-beta.2.
- Bestehendes sACN-Protokoll und beide Fixtureprofile bleiben kompatibel.

## grandMA3 v0.43 BETA

- Direkte automatische Fade-Werte in allen gültigen OBS-Cues der Lesesequenz; keine Preset-Erzeugung oder Preset-Einstellungen mehr.
- Zunächst 10er-Abstände, freie Zwischenwerte beim Einfügen und vollständige Neuverteilung bei Platzmangel, doppelten oder vertauschten Werten.
- Unveränderte 1024 Positionen, 24-Bit-Skalierung und 3+7-Kanal-Übertragung.
- Entfernte OBS-Note entfernt den gespeicherten Wert; die Nummer ist wieder verfügbar.
- Fade-Fixture bleibt auswählbar; individuelle Fade-/Delay-Zeiten werden bei Wertänderungen erhalten und zurückgelesen.
- Alte Einstellungen werden übernommen und bestehende Referenzen in direkte Werte umgewandelt. Bestehende Poolobjekte werden nicht gelöscht.
- Automatische Regressionstests einschließlich 1024-Cue-Grenze, 600 Bearbeitungszyklen und Schreibfehlern bestanden.
- Erfolgreicher Funktionstest vom Anwender am 11. November 2026 bestätigt; keine zusätzlichen Versions-/Hardwarekombinationen daraus abgeleitet.
- OBS-Plugin bleibt v0.46. Bestehende Release-Entwürfe bleiben auf ihrem festgelegten Stand.

## OBS v0.46 BETA – Testbuild

- Neue Einrichtungen starten mit Universum 1. Gespeicherte Universen und IP-Adressen werden beim Update erhalten.
- Multicast verwendet als neue Vorgabe „Automatisch (Windows-Standard)“ statt einer festen persönlichen IP. Gefundene IPv4-Netzwerkkarten lassen sich auswählen; eigene IP-Eingaben bleiben möglich.
- Das Setup und das Windows-ZIP enthalten das lokale MA-Paket mit XML/Lua, beiden GDTF-Fixtures, Anleitungen und einer offline nutzbaren HTML-Startseite. Ein Button im Tab Allgemein öffnet den Ordner.
- Updates ersetzen die mitgelieferten MA-Dateien am gleichen Ort. Der Import in grandMA3 bleibt ein eigener Schritt; MA-Version v0.42 und Fixture-Belegung sind unverändert.
- Der Deinstaller fragt, ob die MediaLink-Einstellungen des angezeigten Windows-Kontos ebenfalls gelöscht werden sollen. Die Auswahl ist standardmäßig ausgeschaltet. Andere OBS-Einstellungen und Plugins bleiben erhalten.
- Finales Projektlogo im Über-Tab, Fenster und Windows-Setup/Deinstallationseintrag; direkter Link zum GitHub-Repository im Über-Tab.
- Erweiterte Tests für frische und bestehende Verbindungswerte, MA-Paket-Updates, Behalten/Löschen der Einstellungen und das Update von der veröffentlichten v0.45.
- Manuelle Installationstests und der Praxistest dieser Version stehen vor der Veröffentlichung noch an.

## Windows-Installer für OBS v0.45 / MA v0.42

- Setup für normale OBS-33-Installationen unter Windows x64 mit Erkennung des OBS-Ordners und Prüfung auf laufendes OBS.
- Aktualisierung einer vorhandenen Installation am gleichen Pluginpfad und Deinstaller; OBS-Konfiguration und MediaLink-Regeln bleiben erhalten.
- Inno-Setup-Compiler mit festgelegter Version und Downloadprüfsumme; Setup und Prüfsumme als zusätzliche GitHub-Buildausgabe.
- Automatisierter Installertest mit künstlichem OBS-Testprogramm. Reale Installation und Laufzeittests bleiben vor einer öffentlichen Beta erforderlich.
- Pluginfunktionen, Versionsnummern, Fixture-Typ-IDs und Kanalbelegung unverändert.

## Build-Infrastruktur für OBS v0.45 / MA v0.42

- GitHub Actions führt die mitgelieferten OBS-/MA-Tests aus und baut anschließend das Plugin für Windows x64 mit Visual Studio 2026.
- OBS 33.0.0 und die OBS-/Qt-Abhängigkeiten sind mit Archivprüfsummen festgelegt; feste lokale SDK-Pfade entfallen im normalen Build.
- Windows-ZIP und separates MA-/Fixture-Paket mit Buildinformationen und SHA256-Prüfsummen.
- Einheitliche Plugin-Ordnerstruktur im CMake-Installationsschritt und Anleitung für Build und ZIP-Installation.
- Pluginfunktionen, Versionsnummern, Fixture-Typ-IDs und Kanalbelegung unverändert.

## OBS v0.45 BETA

- Der frühere manuell platzierbare Crossfade-Quellentyp wird nicht mehr unter „Quelle hinzufügen“ angeboten.
- Der interne Renderer und das Laden vorhandener Altinstanzen bleiben erhalten.
- Die MA-Seite bleibt bei v0.42.

## OBS v0.44 BETA

- Szenenliste im Dock unabhängig von der Diagnose ein- und ausblenden.
- Sichtbarkeit von Diagnose und Szenenliste getrennt speichern und beim Start wiederherstellen.

## OBS v0.43 BETA

- Tonfades von Medienquellen folgen bei unterbrochenen Überblendungen den tatsächlichen Bildanteilen.
- Abhängige Einstellfelder werden passend zur Quellenart und Regel ausgegraut; gespeicherte Werte bleiben erhalten.

## grandMA3 v0.42 BETA

- Normale Schriftgröße für Feldbeschriftungen und passend bemessene Textfelder.
- UTF-8-fähiger Zeilenumbruch und überarbeitete Abstände in den nativen MA-Dialogen.
- Geschützter Import-Einstieg und vorhandene Einrichtung bleiben erhalten.
