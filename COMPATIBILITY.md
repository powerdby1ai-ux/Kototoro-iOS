# Kompatibilität

Stand 24. November 2026. **Host-verifiziert** bezeichnet ausgeführten Code mit den Bibliotheken der gelieferten IPA auf Windows, Temurin 24 und `-Xint`. **Im Quellcode** bezeichnet einen nachvollzogenen App-Pfad. Für iPhone- und iPad-Ausführung liegt kein eigener Test vor.

| Format oder Funktion | Befund |
|---|---|
| Reale Mihon-APK | Komga 1.6.69 durch den Installationspfad konvertiert und ausgeführt. Drei Source-IDs, Filter und Einstellungsbaum bestätigt. Erneute Installation, Neustart, Ablehnung falscher Version/falschen Hashs und Deinstallation geprüft. Komga benötigt für seine eigentlichen Inhalte einen Komga-Dienst. Dieser diente hier ausschließlich als Extension-Typ. |
| APK-Korpus | 21 von 21 geprüften, hashgebundenen APKs lieferten ein JAR mit passender Paket-ID und Versionsnummer. Das ist eine statische Messung. Nur Komga wurde aus diesem Korpus als Quelle ausgeführt. Einzelbefunde in [COMPATIBILITY_RESULTS.json](COMPATIBILITY_RESULTS.json). |
| Native JVM-JARs | Die beiliegende Mihon-HttpSource `Studio.jar` lieferte offline Titel, Kapitel, zwei Seiten und zwei geprüfte PNG-Dateien. Textmanifest und passende Host-API sind erforderlich. |
| DEX | Roher DEX ist ein Konverter-Eingang. Der normale App-Installer erwartet ein Archiv mit Quellenmetadaten. Ein DEX-Plugin-JAR und eine Mihon-APK haben verschiedene Registrierungspfade. |
| Extension-lib | Der Inspector akzeptiert für Mihon die Familien 1.4, 1.5 und 1.6. API-Versionsprüfung, JVM-Verifikation und funktionsfähiger Quellenaufruf sind getrennte Prüfungen. |
| Android-Funktionen | JVM-Reflection und Kotlin laufen in der VM. Android-Dienste, Activities, native Android-Bibliotheken und individuelle WebView-/Preference-APIs sind nur so weit verfügbar, wie der Host sie nachbildet. Eine Android-.so ist auf iOS kein ladbares Geräteframework. |
| Netzwerk und Login | OkHttp, persistente Cookies und WebKit-Brücken im Quellcode. Cookies, Login, 403/429, Captchas und Bildanforderungen mit speziellen Headern benötigen je Quelle Geräteabnahme. Bei Komga 1.6.69 liefert der Host einzelne Einstellungen, darunter Adresse und API-Schlüssel, als `UNSUPPORTED`. Anmelden und Lesen über diese Konfiguration sind offen. |
| Repositories | Pfade für index.pb, JSON-Indizes, repo.json mit externer Liste, manuelle Dateien und Versionsvergleich vorhanden. Der Swift-Download wurde hier nicht ausgeführt. |
| Bibliothek | Favoriten, Kategorien, Mehrquellensuche, Filter, Sortierung, Verlauf, Duplikatgruppen, Fortschritt und Kapitelaktualisierung im Quellcode. Auf dem Gerät unbestätigt. |
| Reader | Vertikaler Webtoon- und horizontaler Modus, LTR/RTL, Zoom, ausblendbare Bedienelemente, Nachbarseiten, Cache, Wechsel des Kapitels, Download-Warteschlange und Wiederaufnahme im Quellcode. Zwei Seiten und Cache im Host bestätigt. Scrollen, Zoom und Offline-Neustart des iOS-Readers sind unbestätigt. |
| Backups | Import für Mihon/Tachiyomi-.tachibk über Gzip/Protobuf mit Vorschau und transaktionaler Zusammenführung. Kategorien, numerische Quellen-ID und Kapitel-/Seitenposition werden ausgewertet. Wiederherstellung aller einzelnen Lesemarkierungen, Einstellungen, Tracker oder unbekannter Felder ist nicht belegt. Export im nativen Kototoro-ZIP-Format. Ein zurück nach Mihon importierbarer .tachibk-Export ist offen. |
| Geräte und Darstellung | Bundle deklariert iPhone und iPad ab iOS/iPadOS 26.0. Systemdarstellung und adaptive Oberflächen im Code. Englischer Fallback und chinesische Sprachressourcen in Reader und Widget geprüft. Keine deutsche UI-Lokalisierung in dieser IPA. |
| Datenschutz | Lokaler Reader ohne Pflichtkonto. Kein hinzugefügtes Analyse- oder Werbe-SDK. Tracking- und Synchronisierungsfunktionen des Upstream sind vorhanden. Ein Netzwerkmitschnitt auf dem Gerät steht aus. |

`Studio.apk` enthält den DEX-Code derselben Offline-Quelle und ihre Testbilder als APK-Assets. Das Update von Version 1 (JAR) auf Version 2 (APK) und der Lesepfad nach einem Neustart wurden ebenfalls im Host ausgeführt.

Die Testquelle findet sich nach dem Dateiimport unter **Demo Library**. Sie enthält selbst erzeugte geometrische Testbilder. Das Paket enthält keine vorkonfigurierten Drittanbieter-Extensions.
