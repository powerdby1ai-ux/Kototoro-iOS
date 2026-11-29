# Architektur

Die App besteht aus der nativen Kototoro-Oberfläche in SwiftUI, den gemeinsamen Kotlin/Native-Modulen und einem lokalen JVM-Prozesskontext im selben iOS-Prozess. Das Archiv für iPhone und iPad hat als Deployment Target 26.0. Der Programmcode für iOS und Widget liegt unter `iosApp/`. Die Xcode-Buildphasen erzeugen das statische Kotlin-Framework. Die vorbereitete IPA verwendet die nativen Komponenten des Releases 2.5.2.

## Vom Repository zur Seite

1. `RepositoriesModel.swift` lädt den Index, dekodiert ihn über `IosRepositories` und speichert Katalogdaten lokal. Verzeichnis-URLs werden mit den bekannten Indexnamen probiert. Eine Extension kann auch über den Dateiauswahldialog installiert werden.
2. Ein Download wird in eine temporäre Datei und anschließend unter einem generierten Namen in `incoming` gelegt. Die App übermittelt Pfad, SHA-256, Paket, Version und Ökosystem an `EmbeddedSourceHost.exchange`.
3. `SourceHostManagement.kt` serialisiert Verwaltungsanfragen. Es kontrolliert den tatsächlichen Eingangspfad und den Hash. Eine APK mit binärem Manifest geht durch `ApkExtensionConverter`. Dieser dekodiert das Manifest und erzeugt ein JAR mit JVM-Bytecode. Bei einer DEX-haltigen Plugin-ZIP übernimmt `DexJarConverter` die Übersetzung. Ein passendes Klassen-JAR kann direkt geprüft werden. Fehlerhafte übersetzte Methoden verhindern die Installation.
4. Der Inspector prüft das Manifest, die JVM-Klassenversionen und die erwartete Identität. Die Registry konstruiert die Quelle oder Factory, prüft kollidierende Source-IDs und persistiert den neuen Stand vor der Veröffentlichung. Ein getrenntes Classloader-Objekt pro Extension ermöglicht Namensräume, Entladen und kontrollierten Austausch laufender Aufrufe.
5. Ein JSON-Protokoll verbindet Swift/Kotlin mit JNI. Der Host übersetzt Suche, Detail, Kapitel und Seiten in Aufrufe gegen das Mihon-ABI. Kotlin, Coroutinen, Rx, OkHttp und Jsoup liegen im App-Paket. AndroidCompat bildet die benötigten Android-Typen ab. WebKit-, Cookie- und Bilddienste haben eigene iOS-Brücken.
6. Der Bildspeicher validiert Signatur, Länge und Maximalgröße, schreibt zunächst eine temporäre Datei und veröffentlicht unter dem Inhaltshash. Reader, Kapitel-Downloads und Bibliothek haben getrennte Lebenszyklen. Die Bibliothek liegt in Room/SQLite unter Application Support. Schema und Migrationen liegen im gemeinsamen Datenbankmodul.

## Änderungen dieses Forks

Die ursprüngliche Konstruktorreparatur in `DexRepair.kt` erkannte Objekte nach einer DEX-Neuallokation. Bei Komga übersprang der Konstruktor der Kindklasse den entfernten leeren Konstruktor des direkten Elternteils. Die JVM lehnte die resultierenden Klassen beim Aufruf der Einstellungen ab. Der Fork berücksichtigt die erste Anweisung eines Konstruktors, den unveränderten Empfänger und breite Parameterregister. Er ergänzt einen fehlenden parameterlosen Konstruktor ausschließlich bei einem lokalen direkten Kind von Object und leitet den Aufruf dorthin. Vorhandene Konstruktorrümpfe behalten ihre Semantik.

Konverterversion 8 zählt die tatsächlichen gelesenen DEX-Bytes pro Durchlauf. Das gemeinsame Budget beträgt 128 MiB für maximal 32 DEX-Segmente. Rohe DEX-Eingaben verwenden denselben begrenzten Leser. ZIP-Archive für die Konvertierung dürfen bis zu 16.384 Einträge enthalten. Für kopierte Assets und Service-Beschreibungen gilt zusammen ein Budget von 64 MiB. Fehler verwerfen die temporäre Ausgabe. Bereits installierte JARs werden durch ein App-Update alleine nicht neu konvertiert. Für die neue Reparatur die betroffene Extension erneut installieren.

## Geräteeigenschaften und Kosten

Die Zero-VM benötigt im vorgesehenen Geräteprofil weder JIT noch Verbindung zu einem Debugger. Typ- und Bytecode-Prüfung bleiben eingeschaltet. Der Heap richtet sich nach physischem RAM und ist auf 256–768 MiB konfiguriert. Konvertierung nutzt bis zu vier Worker. Swift beginnt Stapelinstallationen nacheinander. Die tatsächliche Spitzenauslastung auf iPhones ist offen. iOS plant Kapitelaktualisierungen über BGProcessingTask nach frühestem Startzeitpunkt. Das System bestimmt den tatsächlichen Ausführungszeitpunkt.

Entwicklung und Signierung sind vom Lesen getrennt. Windows und öffentliche CI erstellen Artefakte. SideStore signiert für das Gerät. Nach gültiger Signierung und lokalem Download benötigt der Reader für Offline-Inhalte keinen eigenen Dienst. Für Onlinequellen gelten deren Erreichbarkeit und Zugangsvoraussetzungen.
