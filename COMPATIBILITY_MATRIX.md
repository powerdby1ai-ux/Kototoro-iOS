# Kompatibilitätsmatrix Phase 2

| Funktion | Windows-Host | iOS-Simulator | Physisches iOS-Gerät |
|---|---|---|---|
| APK/DEX → JAR | PASS, 21 statische Paketprüfungen | UNVERIFIED | UNVERIFIED |
| `Studio.jar` v1 → `Studio.apk` v2 und Neustart | PASS, inkl. zweier PNG-Dateien | UNVERIFIED | UNVERIFIED |
| Komga 1.6.69 Registrierung und Einstellungen | PASS, ohne Anmeldung oder Netzzugriff | UNVERIFIED | UNVERIFIED |
| Eingebettete Zero-JVM und JNI | Quellcode/Artefakt inspiziert | CI-Test vorbereitet | UNVERIFIED |
| Titel → Kapitel → Bild → App-Neustart | PASS im Java-Host für Studio | XCUITest mit kontrollierter Bundle-Quelle vorbereitet | UNVERIFIED |
| APK-Installation über iOS-Dateipicker | Nicht anwendbar | UNVERIFIED | UNVERIFIED |
| Readerbild, Offline-Cache, Bibliothek, Backup | Host prüfte nur Studio-Bildbytes | Weiterführende Gerätetests offen | UNVERIFIED |
| Absturzschutz bei schädlicher Extension | Kein harter Prozessschutz | UNVERIFIED | UNVERIFIED |

Die bestehenden iOS-XCUITests decken weitere UI-, Reader-, Backup- und Repository-Pfade ab. Diese Tests wurden für den Fork noch nicht auf iOS ausgeführt. Der neue CI-Gate wählt einen eng begrenzten, deterministischen Offline-Lesepfad. Der statische APK-Korpus ist keine Quote funktionsfähiger Onlinequellen. [Einzelbefunde](COMPATIBILITY_RESULTS.json) · [Testbericht](IOS_TEST_REPORT.md)
