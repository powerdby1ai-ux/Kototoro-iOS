# iOS-Testbericht Phase 2

Stand 24. November 2026. Der lokale Rechner ist Windows. Ein Xcode-/CoreSimulator-Lauf für diesen Fork wurde noch nicht ausgeführt.

| Prüfschritt | Befund |
|---|---|
| Native Geräte-Binärdateien in der vorhandenen IPA | Aus dem verifizierten Kototoro-Release 2.5.2 übernommen, **nicht** für diesen Fork neu kompiliert. |
| `dex-convert` in der vorhandenen IPA | Aus dem lokalen Quellcode kompiliert und als `jvm/lib/10-dex-convert.jar` paketiert. Windows-Hosttest **PASS**. |
| Verbindung zum nativen Host | Quellcodepfad Swift `NativeSourceTransport.open` → `ktr_vm_start` → `EmbeddedSourceHost` → `SourceHostManagement` → `DexJarConverter` inspiziert. `source-host` enthält `dex-convert` als Build-Abhängigkeit. Die ausgepackte JAR liegt auf dem von Swift sortierten JVM-Klassenpfad. **Per Inspektion bestätigt, iOS-Ausführung UNVERIFIED.** |
| Geräte-IPA des vollständigen Forks | Workflow vorbereitet, **UNVERIFIED**, kein CI-Run. |
| Simulator-`.app.zip` | Nativer Build und Plattformprüfung vorbereitet, **UNVERIFIED**, noch kein Artefakt. |
| Simulator-Installation und App-Start | `simctl`-Schritt vorbereitet, **UNVERIFIED**. |
| Offline-Lesepfad im Simulator | Gezielter XCUITest mit im Bundle enthaltener Testquelle, Kapitel, Readerbild und Neustart ergänzt, **UNVERIFIED**. |
| `Studio.apk`/`Studio.jar` über die iOS-Oberfläche | **UNVERIFIED**. Der Windows-Hosttest hat beide Formate und ein Update geprüft. |
| Reale Mihon-Extension auf iOS | **UNVERIFIED**. Komga wurde unter Windows im Host ausgeführt und ihr Einstellungen-Konstruktor repariert. |
| Suche, Netzwerkfehler, Backup, Abstürze, Speicher und JIT-Verzicht unter iOS | **UNVERIFIED**. Vorhandene Quell- und Testpfade sind keine ausgeführten Simulator-Ergebnisse. |
| Physisches iPhone/iPad, Signatur und SideStore | **UNVERIFIED**. |

Die native Simulatorprüfung benutzt eine kontrollierte lokale Quelle ohne Server. Sie liefert keine Aussage über allgemeine Mihon-APK-Kompatibilität, Onlinequellen oder den Dateipicker. Der XCUITest prüft einen tatsächlichen Bilderpfad in der iOS-App, sobald er auf einem Mac-Runner läuft. Bei Erfolg sind `.xcresult` und Simulator-Screenshots die primären Belege. Das ursprüngliche [Windows-Protokoll](TEST_REPORT.md) bleibt der Nachweis für die bisher durchgeführten Hosttests.

Die Abschlusskriterien der Phase 2 sind derzeit **nicht erreicht**. Besonders offen sind ein erfolgreicher CI-Lauf, der Simulator-Start, eine tatsächlich installierte APK in der App und ein interaktiver Browser-Link. Der Workflow wird lokal validiert, soweit Windows-Werkzeuge das ermöglichen.
