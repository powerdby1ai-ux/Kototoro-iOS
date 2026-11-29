# Kototoro für iOS mit lokalem Mihon-Konverter

**Phase 2:** Der native GitHub-Workflow enthält jetzt einen separaten Simulator-Build und gezielte iOS-Tests. Dieser Fork wurde noch nicht in einer macOS-CI ausgeführt. [CI-Build](CI_BUILD_GUIDE.md) · [Browser-Sandbox](SANDBOX_GUIDE.md) · [iOS-Teststatus](IOS_TEST_REPORT.md) · [Kompatibilitätsmatrix](COMPATIBILITY_MATRIX.md) · [Absturzdiagnose](CRASH_REPORT.md)

Dieser eigenständige Entwicklungsstand basiert auf Kototoro 2.5.2. Er führt kompatible Mihon-Extensions über eine eingebettete Zero-JVM aus. Die App verarbeitet APKs auf dem Gerät. Für den Reader sind kein Android-System, kein eigener Server und kein laufender Windows-PC vorgesehen.

**Für den ersten Versuch** die Datei `Kototoro-iOS-2.5.2-local.ipa` über SideStore signieren. Danach in Kototoros Extension-Verwaltung `Studio.apk` über **+** aus Dateien importieren. Unter **Demo Library → Studio → Chapter 1** liegen zwei lokal erzeugte Testseiten. Alle drei Lieferdateien liegen neben dem Projektordner. `Studio.jar` ist Version 1 derselben Quelle, `Studio.apk` Version 2. [Installation und Erneuerung](INSTALLATION.md)

| Was vorliegt | Nachweis |
|---|---|
| Vollständiger Quellbaum mit nativem Reader, Bibliothek, Downloader, Extension-Verwaltung und eigenen Build-Workflows | Git-Branch `ios-local`, Basis `v2.5.2`. [Architektur](ARCHITECTURE.md) |
| Unsignierte IPA für iPhone/iPad ab Version 26.0 | Zweimal auf Windows paketiert, identischer SHA-256. Der native Release-Build ist übernommen. Der Kotlin-Konverter ist lokal neu kompiliert. [Buildanleitung](BUILD_GUIDE.md) |
| Verbesserte DEX-Kompatibilität | Ursprünglichen Konstruktorfehler an einer echten Komga-Extension reproduziert. Nach der Korrektur funktionieren im Hosttest Registrierung, Filter und Aufbau der Einstellungen. [Kompatibilität](COMPATIBILITY.md) |
| Lesepfad ohne Inhaltsdienst | Kontrollierte Mihon-Quelle als JAR und APK gebaut. Titel, Kapitel, Seiten, Cachebytes und Update im verpackten Host geprüft. [Testbericht](TEST_REPORT.md) |
| Grenzen | Geräteinstallation und Hintergrundbetrieb sind unbestätigt. Fremdcode teilt den Prozess. Ein Export im Mihon-Format ist offen. [Sicherheitsmodell](SECURITY.md) · [Roadmap](ROADMAP.md) |

Für den Paketvergleich wurden 21 reale APKs statisch konvertiert und ihre Manifestidentitäten geprüft. Die Laufzeittests sind im Bericht separat aufgeführt. Die Forschungsentscheidung berücksichtigt auch Yomi, Aidoku, TachiyomiAzIOS, Kami und Suwayomi. [Recherche](RESEARCH.md) · [Einzelmessungen](COMPATIBILITY_RESULTS.json)

Das Programm erscheint auf dem Gerät als **Kototoro**. Seine UI fällt auf Englisch zurück, wenn die Gerätesprache nicht übersetzt ist. Nach der Einrichtung erfordert der übliche Signatur-Refresh WLAN und SideStore auf dem Gerät. Eine defekte Kopplung oder abgelaufenes SideStore kann eine erneute Einrichtung am Computer erfordern. [SideStore](https://docs.sidestore.io/docs/installation/install)

Projektcode und Drittanbieterhinweise sind erhalten. Die Quellhistorie beginnt lokal mit einem flachen Checkout des Original-Releases. [Upstream-README](README.upstream.md) · [Lizenz](LICENSE)
