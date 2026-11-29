# Builds unter Windows und auf macOS-CI

Das lokale Repository enthält den vollständigen Kototoro-Quellbaum und die Änderungen des Branches `ios-local`. Die mitgelieferte IPA ist ein **lokal gebautes Konverter-Update** auf einem festgelegten nativen Release. Der alternative native Workflow kompiliert Swift, Kotlin/Native, JNI und OpenJDK auf einem macOS-Runner. Einen solchen Build des Forks gab es in dieser Sitzung nicht.

## Die gelieferte IPA unter Windows nachbauen

Erforderlich sind Git, Python 3.11 oder neuer, ein entpacktes JDK 24 und der Kotlin-Compiler 2.4.0. Verifiziert wurden Python 3.14.5 und Temurin 24.0.2+12. Im Repository-Ordner PowerShell öffnen. Die nachstehenden Beispiele schreiben Eingaben und Ergebnisse in einen eigenen Ordner neben dem Repository.

```powershell
$buildDir = New-Item -Force -ItemType Directory ..\reader-build
$baseIpa = Join-Path $buildDir 'kototoro-base.ipa'
$localIpa = Join-Path $buildDir 'kototoro-local.ipa'
curl.exe -fL -o $baseIpa https://github.com/Kototoro-app/Kototoro/releases/download/v2.5.2/Kototoro-2.5.2-ios-release-unsigned.ipa
curl.exe -fL -o "$buildDir\compiler.zip" https://github.com/JetBrains/kotlin/releases/download/v2.4.0/kotlin-compiler-2.4.0.zip
if ((Get-FileHash "$buildDir\compiler.zip").Hash -ne 'ba1b9e6eb6ddc3275079224f2e9ea4a2b02eef7d59ce2d38404f04b22613c20a') { throw 'Kotlin-Prüfsumme abweichend' }
Expand-Archive "$buildDir\compiler.zip" -DestinationPath $buildDir -Force
# JAVA_HOME zeigt auf das entpackte JDK 24.
python iosApp/Scripts/build-local-ipa.py $baseIpa $localIpa --kotlin "$buildDir\kotlinc" --java "$env:JAVA_HOME\bin\java.exe"
```

Das Skript prüft den SHA-256 der Basis, kompiliert das gesamte Modul `dex-convert` gegen die Bibliotheken aus dieser IPA und ersetzt ausschließlich `Payload/Kototoro.app/jvm/lib/10-dex-convert.jar`. Es vergleicht die entpackten Bytes aller anderen Bundle-Mitglieder, prüft ZIP-Integrität und veröffentlicht das Ergebnis erst danach. ZIP-Metadaten und Kompressionsversion können den Archivhash auf anderen Systemen beeinflussen. Änderungen am Reader, Datenbankschema, Host außerhalb dieses Moduls oder Swift-Code benötigen den nativen Build. [Temurin 24](https://github.com/adoptium/temurin24-binaries/releases/tag/jdk-24.0.2%2B12) · [Kotlin](https://github.com/JetBrains/kotlin/releases/tag/v2.4.0)

## Den verpackten Host testen

```powershell
$fixture = Join-Path $buildDir 'komga.apk'
curl.exe -fL -o $fixture https://raw.githubusercontent.com/taizaki69/Kami/a479806ba81c71845ba0a154a096bf47736b7393/Tests/corpus/measurement/komga.apk
python iosApp/Scripts/test-packaged-extensions.py $localIpa $fixture --jdk $env:JAVA_HOME --save-demo "$buildDir\Studio.jar"
python iosApp/Scripts/check-upstream-api.py
```

Mit einem Android-SDK (Build Tools mit d8 und aapt2 sowie eine Plattform) kann der Befehl zusätzlich `--android-sdk $env:ANDROID_HOME --save-apk "$buildDir\Studio.apk"` erhalten. Dann erstellt der Test auch das kontrollierte APK-Update und liest beide Bilder über den konvertierten DEX-Code.

Der Test verwendet ausschließlich die festgelegte APK, lokale Testdaten und einen temporären Datenspeicher. Die Kotlin-Tests des Konverters laufen im normalen Projektbuild über `gradlew.bat :dex-convert:test`. Der übergeordnete Gradle-Build hat weitere Plattformvoraussetzungen. Android-abhängige Tests suchen das SDK über die Projektkonfiguration. App-Entwicklung im Alltag benötigt keinen laufenden Build-Dienst.

## Automatische Builds und Artefakte

1. Im eigenen GitHub-Konto einen **öffentlichen Fork** von Kototoro anlegen. Die lokale Kopie basiert auf einem flachen Checkout von v2.5.2. Ein Fork besitzt die zugehörige Vorgeschichte. Den eigenen Fork unter `origin` eintragen und den lokalen Branch dorthin übertragen. Wer ein leeres, eigenständiges Repository verwendet, muss vorher die vollständige Upstream-Historie nachladen. Die Veröffentlichung wurde hier nicht vorgenommen.
2. Im Fork Actions aktivieren. Für künftige Standardläufe `ios-local` als Standardbranch verwenden. Die aktiven Workflows dieses Branches sind auf iOS, Konvertertests und die Upstream-Prüfung zugeschnitten. Upstreams sonstige Veröffentlichungspipelines liegen unter `.github/upstream-workflows/`. Beim allerersten Aktivieren eines Forks darauf achten, welcher Standardbranch und welche Workflows aktiv sind.
3. Pushes auf `ios-local` und `main` starten **Reader package and extension checks**. Der Linux-Job testet den Konverter auf der festen Releasebasis. Der macOS-Job erstellt die vollständige IPA und führt die Hosttests auch gegen deren verpackte Bibliotheken aus. **iOS Package** ist separat manuell startbar. Die Apple-ID gehört nur auf das Gerät bzw. in den SideStore-Installationsablauf.
4. In einem erfolgreichen macOS-Lauf unter **Artifacts** das Paket `kototoro-ios-release-…` herunterladen, entpacken und die SHA-256-Datei mit `Get-FileHash` vergleichen. Für SideStore die darin enthaltene IPA wählen. Buildnummern hängen von der Git-Historie ab.
5. Der Auftrag nutzt öffentliche Standardrunner, keine Larger Runner und keine Apple-Cloud-Signierung. GitHub führt `xcode-27` als öffentlichen ARM64-Standardrunner. Die aktiven Jobs überspringen private Repositories. Die Labels und die Verfügbarkeit können sich ändern. [GitHub-Runner](https://docs.github.com/en/actions/reference/runners/github-hosted-runners) · [Abrechnung](https://docs.github.com/en/billing/concepts/product-billing/github-actions)

```powershell
git status --short --branch
git remote add origin https://github.com/DEIN-KONTO/DEIN-FORK.git
git push --set-upstream origin ios-local
```

Beim nativen Build reichen die Projektdateien allein nicht für einen Offline-Erstbuild. Er benötigt Xcode 27, JDK 24, Android-SDK-Plattform, Gradle-Abhängigkeiten und die in `jvm-preview-pins.json` festgehaltenen Downloads. Dazu gehört eine alte TachiyomiAZ-IPA für kompatible JARs. Auf dem macOS-Runner gelten die Schritte in [ios-build.yml](.github/workflows/ios-build.yml). Der veröffentlichte Build der unveränderten Basis war laut GitHub erfolgreich. [Upstream-Lauf](https://github.com/Kototoro-app/Kototoro/actions/runs/45374931536)
