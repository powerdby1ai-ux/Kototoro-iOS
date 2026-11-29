# Browser-Sandbox

Stand 24. November 2026. Als dauerhaft kostenloses interaktives Angebot ist Appetize Free am besten passend. Es nennt 30 Minuten pro Monat und iOS 26.0 als unterstützte Version. Der Dienst akzeptiert ein echtes Simulator-`.app` als ZIP, keine Geräte-IPA. Die Datei `release-ios/Kototoro-ios-simulator.app.zip` wird vom vorbereiteten nativen Workflow erzeugt. Ein solcher Build existiert für diesen Fork noch nicht. [Appetize-Preise](https://accounts.appetize.io/pricing) · [iOS-Uploadformat](https://docs.appetize.io/platform/app-management/uploading-apps/ios) · [OS-Versionen](https://docs.appetize.io/features/devices-and-os-versions)

Nach einem erfolgreichen und freigegebenen CI-Lauf die Simulator-ZIP aus den GitHub-Artefakten herunterladen, ihre SHA-256 prüfen, im eigenen Appetize-Konto über dessen Upload-Seite hochladen und iOS 26.0 auswählen. Den erzeugten App-Link im Windows-Browser öffnen. Die App enthält keine persönlichen Backups oder Quellen. Appetize-Sitzungen sind zeitlich begrenzt. Der Dienst erhält den hochgeladenen App-Bundle und während der Sitzung eingegebene Daten. Zugangsdaten und private Backups deshalb nicht für diesen Test verwenden.

Die Browser-Oberfläche ermöglicht Navigation, Bibliothek, Reader und Einstellungen, sobald der Build startet. **Die Installation von `Studio.apk` über den iOS-Dateipicker ist bei Appetize ungeprüft.** Die Appetize-Dokumentation zum Medienupload nennt auf iOS Bilder und Videos, keine APK-/JAR-Dateien. Die Test-Extension lässt sich deshalb dort nicht als gesichert importierbar bezeichnen. Der CI-XCUITest nutzt eine kontrollierte, im Bundle enthaltene Offline-Quelle und prüft damit den nativen Lesepfad. Die echte APK-Importstrecke bleibt ein gesonderter Abnahmepunkt. [Appetize-Medien](https://docs.appetize.io/features/media)

| Angebot | Aktueller kostenloser Umfang | Eignung |
|---|---|---|
| GitHub Actions Standard-macOS bei öffentlichem Repository | Build- und Testminuten kostenlos | Automatisierte Simulatorprüfung, kein dauerhaft interaktiver Browser. [GitHub](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) |
| Appetize Free | 30 Browser-Simulatorminuten pro Monat | Interaktive iOS-26-Vorschau nach Upload einer Simulator-ZIP. [Appetize](https://accounts.appetize.io/pricing) |
| Firebase Test Lab Spark | Bis zu 5 physische und 10 virtuelle Läufe pro Tag im projektweiten Kontingent | Automatisierte externe Gerätetests nach Einrichtung eines eigenen Projekts, kein gleichwertiger frei bedienbarer Browser. Die verfügbaren iOS-Gerätemodelle sind getrennt zu prüfen. [Firebase](https://firebase.google.com/docs/test-lab/usage-quotas-pricing) |
| BrowserStack App Live | 30 Minuten im einmaligen Testangebot | Physische Geräte, kein dauerhaftes Null-Euro-Kontingent. [BrowserStack](https://www.browserstack.com/support/faq/plans-pricing/plans/what-do-i-get-with-a-free-trial) |
| AWS Device Farm | 1.000 Minuten einmalig, danach Minutenabrechnung | Physische Geräte, Kostenrisiko nach Verbrauch. [AWS](https://aws.amazon.com/device-farm/faqs/) |
| Xcode Cloud | 25 Stunden im kostenpflichtigen Apple Developer Program | Scheidet beim vorgegebenen Null-Euro-Budget aus. [Apple](https://developer.apple.com/documentation/xcode/Setting-up-your-project-to-use-Xcode-Cloud) |

Es wurde kein Konto angelegt, kein Cloud-Test gestartet und keine Datei an einen solchen Dienst übertragen. Ein Browser-Link ist daher **UNVERIFIED** und noch nicht vorhanden.
