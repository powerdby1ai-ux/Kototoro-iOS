# Testbericht vom 24. November 2026

Der separate [iOS-Testbericht für Phase 2](IOS_TEST_REPORT.md) beschreibt die vorbereiteten nativen Simulatorprüfungen und ihren noch offenen Ausführungsstatus.

**Getestet wurde der tatsächlich ausgelieferte JVM-Code.** Die lokale Prüfung lief auf Windows x64 mit Python 3.14.5, Temurin 24.0.2+12, Kotlin 2.4.0 und für Android-Fixtures Build Tools 35.0.0 / Plattform 35. Die Hosttests starteten mit `-Xint` gegen die aus der fertigen IPA extrahierten JARs. Dabei wurden weder die ARM64-Zero-VM noch UIKit, SwiftUI, die iOS-Datenbank oder der System-Signer ausgeführt.

## Ausgeführte Prüfungen

| Status | Durchführung | Ergebnis |
|---|---|---|
| PASS | Basis-IPA mit dem veröffentlichten GitHub-Digest verglichen | SHA-256 `178aea73183dcfd7eb45ff0c7d5bdd5eddd5cea7e0bc436c072eb892fba70ab5`. |
| PASS | Modul zweimal aus Quellcode kompiliert, IPA separat paketiert, jedes der 137 ZIP-Mitglieder mit dem erwarteten Inhalt verglichen | Beide Ausgaben hatten denselben Hash. App und Widget besitzen ihre Info.plist. Gerätefamilien 1 und 2, Mindestversion 26.0, arm64-Mach-O, leere Extension-Startliste. |
| PASS | APK-Stichprobe, festgelegte Hashes, DEX-Konvertierung und Inspektion durch den verpackten Host | 21/21 korrekte Paket-/Versionsidentitäten. [Ergebnisse](COMPATIBILITY_RESULTS.json) |
| PASS | Komga-APK 1.6.69 über das Verwaltungsprotokoll installiert | Die Factory erzeugte `MIHON_4508733312114627536`, `MIHON_8074481155021144106` und `MIHON_5132811728275817394`. Die Extension lieferte unter anderem den Filter „Unread“. |
| PASS | Reproduktion mit dem Upstream-Konverter und Gegenprobe mit Version 8 | Beim Aufbau der Komga-Einstellungen trat ursprünglich ein JVM-VerifyError in `a.<init>([C)V` auf. Der reparierte Build liefert den Einstellungsbaum samt Feld „Address“. Das Feld wird durch den Android-Dialogadapter als nicht editierbar gemeldet. Kein Login getestet. |
| PASS | Installation wiederholt, dann falsche Versionsnummer und falschen Hash übergeben | Ein Paket nach Wiederholung. Die zwei ungültigen Updates wurden abgewiesen. In einer frischen VM waren alle drei ursprünglichen Quellen verfügbar. |
| PASS | Kontrollierte HttpSource-JAR-Version 1 installiert, ein echtes APK-Update mit AXML und classes.dex als Version 2 erstellt und installiert | Die Testquelle erschien genau einmal als Version 2. Der neue Hostprozess lieferte den Titel „Studio“, das Kapitel und zwei Seiten. Bei beiden Seiten stimmten Länge und gespeicherte PNG-Bytes mit der erzeugten Vorlage überein. Der Inhalt kam aus der Extension. |
| PASS | Komga entfernt, danach VM neu geöffnet | Die verbleibende Testquelle war weiterhin registriert. |
| PASS / teilweise nicht ausgeführt | Kotlin-Konvertertests mit JUnit Platform, kompiliert gegen die ausgelieferte Konverterbibliothek | 24 Tests entdeckt, 19 bestanden, 5 über vorhandene JUnit-Annahmen abgebrochen, 0 fehlgeschlagen. Die fünf optionalen Tests benötigen weitere benannte externe Artefakte (vier RealApkTest-Fälle und ein großes Plugin). Keine Tests entfernt oder als bestanden gezählt. |
| PASS | Grenzen und Regressionen unter den obigen Kotlin-Tests | Roher DEX über 128 MiB abgewiesen, 33 Segmente abgewiesen, mehr als 64 MiB übernommene Ressourcen abgewiesen. Vorhandene Ausgabe blieb erhalten. Konstruktorreparatur auch mit breitem Parameterregister verifiziert. |
| PASS | Fünf vorhandene Python-Tests des Reader-Zoom-Prüfwerkzeugs | 5/5 bestanden. Getestet wurde die Erkennung von Bildaussetzern auf Testframes. |
| PASS | Sprachprüfung der aus dem IPA extrahierten App- und Widget-Ressourcen | Entwicklungssprache Englisch, lokalisierte Ressourcen en, zh-Hans, zh-Hant. |
| PASS | Abgleich der externen Verträge | Sieben beobachtete Git-Blob-IDs entsprachen den dokumentierten Upstream-Verträgen. |
| PASS / UNVERIFIED | Workflow-Lint und CI | actionlint lief mit dem von GitHub dokumentierten zusätzlichen Runnerlabel `xcode-27` fehlerfrei. Der native GitHub-Build der unveränderten 2.5.2-Basis ist extern belegt. Für diesen Fork wurde kein GitHub-Run gestartet. |

Die erste Offline-Bildprüfung verglich das Protokollfeld `byteSize` als Ganzzahl. Der Host serialisiert Long-Werte als Dezimalstrings. Der Test prüft jetzt den tatsächlichen Vertrag sowie die Bildbytes an genau dem zurückgegebenen Cache-Pfad.

## Artefakte des geprüften Laufs

| Datei | SHA-256 |
|---|---|
| Kototoro-iOS-2.5.2-local.ipa | `c6e18f6152259e86feb9520b02c6810994cd1a55707489ad276b77515d5a6a6d` |
| Studio.jar | `658b4cf6b6f913dae4028add4d5769138815ff8fd8b7cac778f762468cf0a475` |
| Studio.apk | `ea2cff8c98dd08195e8922a87a4160798eaa72329926e1544fa8270795f1c7d7` |

Das kleine Studio-APK ist eine **unsignierte Test-Extension für den lokalen Dateiimport**. Es wird nicht als Android-App installiert. Die gelieferten Test-Extension-Hashes gehören zu diesem Lauf, da ihre Archivzeitstempel bei der Erzeugung variieren können. Der separat gelieferte Reader benötigt die persönliche iOS-Signierung über SideStore.

## Noch ausstehende Abnahme

| Status | Szenario | Erfolgskriterium |
|---|---|---|
| UNVERIFIED | SideStore auf iPhone und iPad ab 26.0, älteste unterstützte und neuere verfügbare OS-Version | Installation, Start, Widget optional, Neustart, Erneuerung ohne PC und Ablauf/Wiederherstellung mit entbehrlichen Testdaten. |
| UNVERIFIED | iOS-Quelle mit Netzwerk und Cookies | Kontrollierte HTTPS-Quelle, Erfolg, Timeout, Netzwerkwechsel, offline, 403, 429 und beschädigtes Bild. Fehler auf betroffene Quelle begrenzt, keine sensiblen Header im Log. |
| UNVERIFIED | Große Bibliothek / viele Quellen | Beispielsweise 10.000 Titel und 100 installierte Quellen. Kaltstart, Suche und Speicher-Spitze auf realer Hardware messen, doppelte IDs zurückweisen, Installation abbrechen und erneut starten. |
| UNVERIFIED | Reader und Offline-Warteschlange | Lange Streifen, 1.000 Seiten, LTR/RTL, Drehung, iPad Split View, Zoom, Vorspulen und Kapitelwechsel. Nach Prozessende die gespeicherte Seite und fertig geladene Bilder kontrollieren. |
| UNVERIFIED | Backup | Kleines bekanntes .tachibk, fehlende Quelle, unbekannte Felder, abgeschnittene Gzip-/Protobuf-Daten, zweiter Import, native ZIP-Rundreise. Bei Fehlern Bibliothek vor und nach Import vergleichen. |
| UNVERIFIED | Sicherheit und Absturz | Fehler im Klassenkonstruktor, blockierter Quellenaufruf, Speicherwarnung während Konvertierung, Unterbrechung vor/nach Veröffentlichung. Wiederherstellbarkeit und Zugriff auf die restliche Bibliothek messen. |
| UNVERIFIED | iOS-Hintergrundarbeit, Netzwerk- und Datenschutzprüfung | BGProcessingTask auf echtem Gerät beobachten, Adapter bei Systemabbruch prüfen, ausgehende Verbindungen bei deaktivierten optionalen Diensten erfassen. |

Für Wiederholungen dienen [Buildanleitung](BUILD_GUIDE.md), [Pakettest](iosApp/Scripts/test-packaged-extensions.py), [Korpustest](iosApp/Scripts/corpus-report.py) sowie die vorhandenen XCTest-/Kotlin-Suiten. Die Simulator-Smokes im nativen Workflow sind für einen verfügbaren iOS-Simulator eingerichtet. Laufzeiten und Kompatibilitätsquoten für beliebige Drittanbieterquellen lassen sich aus diesen Ergebnissen nicht ableiten.
