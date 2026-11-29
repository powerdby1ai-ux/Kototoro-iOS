#!/bin/bash
# Build the actual arm64 iOS Simulator target with the bundled Zero JVM.
set -euo pipefail

root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
runtime="${1:-iosApp/build/jvm-real-api}"
output="${2:-release-ios/Kototoro-ios-simulator.app.zip}"
runtime="$(cd "$runtime" && pwd)"
mkdir -p "$(dirname "$output")"

for required in libkototoro-jvm.a java_bundle/lib/modules lib/10-dex-convert.jar sources/config.json; do
    test -f "$runtime/$required" || { echo "Missing simulator runtime file: $required" >&2; exit 1; }
done
platforms="$(otool -l "$runtime/libkototoro-jvm.a" | awk '$1 == "platform" { print $2 }' | sort -u)"
test "$platforms" = 7 || { echo "Expected an iOS Simulator JVM archive (platform 7), found: $platforms" >&2; exit 1; }

derived=iosApp/build/SimulatorRelease
xcodebuild -project iosApp/Kototoro.xcodeproj -scheme Kototoro \
    -configuration Release -sdk iphonesimulator -destination 'generic/platform=iOS Simulator' \
    -derivedDataPath "$derived" \
    CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO CODE_SIGN_IDENTITY="" \
    KOTOTORO_JVM=1 "KOTOTORO_JVM_DIRECTORY=$runtime" \
    "KOTOTORO_JVM_LDFLAGS=$runtime/libkototoro-jvm.a -lz -liconv -framework Security -framework SystemConfiguration" \
    build

app="$derived/Build/Products/Release-iphonesimulator/Kototoro.app"
test -f "$app/jvm/lib/10-dex-convert.jar"
test -f "$app/jvm/java_bundle/lib/modules"
test -f "$app/jvm/sources/config.json"
test "$(otool -l "$app/Kototoro" | awk '$1 == "platform" { print $2 }' | sort -u)" = 7 || {
    echo 'The built executable is not an iOS Simulator binary.' >&2; exit 1;
}
ditto -c -k --keepParent "$app" "$output"
shasum -a 256 "$output" > "$output.sha256"
echo "Simulator app: $app"
echo "Appetize archive: $output"
