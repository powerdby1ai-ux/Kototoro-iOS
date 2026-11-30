"""Run the IPA's JVM host in interpreter mode against a pinned public APK and an offline two-page source."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
import zlib

SCRIPTS = Path(__file__).resolve().parent
ROOT = SCRIPTS.parents[1]
KOMGA_HASH = "a711b134300ddec36fc60c8ec1a224a2593b44abae81b53e26436624dfef13cb"
PACKAGE = "eu.kanade.tachiyomi.extension.all.komga"
KOMGA = "MIHON_4508733312114627536"
DEMO = "MIHON_9007199254740881"


def check(condition, description):
    if not condition:
        raise AssertionError(description)
    print("PASS", description, flush=True)


def page_png(page):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    width, height = 160, 256
    palette = [(25, 54, 84), (228, 177, 97), (88, 159, 146)]
    rows = [b"\0" + b"".join(bytes(palette[((x // 32) + (y // 64) + page) % 3])
                             for x in range(width)) for y in range(height)]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(b"".join(rows))) + chunk(b"IEND", b""))


def user_call(operation, **fields):
    return {"version": 1, "requestId": operation, "call": {"operation": operation, **fields}}


def build_demo_apk(jar, target, jdk, sdk, lib, work, version=2):
    # Reuse the same source ABI and assets as the JAR. aapt2 produces an actual Android binary manifest.
    tools = sorted((sdk / "build-tools").glob("*/lib/d8.jar"))
    platforms = sorted((sdk / "platforms").glob("*/android.jar"))
    if not tools or not platforms:
        raise ValueError("Android SDK build-tools, d8 and android.jar required")
    d8, platform = tools[-1], platforms[-1]
    aapt = d8.parent.parent / ("aapt2.exe" if os.name == "nt" else "aapt2")
    manifest = work / "AndroidManifest.xml"
    from xml.etree import ElementTree as xml
    xml.register_namespace("android", "http://schemas.android.com/apk/res/android")
    with zipfile.ZipFile(jar) as source:
        root = xml.fromstring(source.read("AndroidManifest.xml"))
        root.set("{http://schemas.android.com/apk/res/android}versionCode", str(version))
        root.set("{http://schemas.android.com/apk/res/android}versionName", f"1.6.{version}")
        xml.ElementTree(root).write(manifest, encoding="utf-8", xml_declaration=True)
    subprocess.run([aapt, "link", "--manifest", manifest, "-I", platform, "-o", target], check=True, timeout=30)
    dex = work / "dex"
    dex.mkdir()
    java = jdk / "bin" / ("java.exe" if os.name == "nt" else "java")
    command = [java, "-cp", d8, "com.android.tools.r8.D8", "--min-api", "26", "--lib", platform, "--output", dex]
    for dependency in sorted(lib.glob("*.jar")):
        command.extend(["--classpath", dependency])
    subprocess.run(command + [jar], check=True, timeout=60)
    with zipfile.ZipFile(target, "a", zipfile.ZIP_DEFLATED) as apk, zipfile.ZipFile(jar) as source:
        apk.write(dex / "classes.dex", "classes.dex")
        for name in source.namelist():
            if name.startswith("assets/"):
                apk.writestr(name, source.read(name))


def build_studio(demo, lib, jdk, work):
    library = work / "content"
    chapter = library / "manga/Studio/Chapter 1"
    chapter.mkdir(parents=True)
    for index in [1, 2]:
        (chapter / f"{index:03}.png").write_bytes(page_png(index))
    (library / "metadata.json").write_text(json.dumps({"manga/Studio": {"authors":["Teststudio"], "state":"FINISHED"}}))
    builder = ROOT / "scripts/readme_screenshots/desktop_source/build.py"
    env = dict(os.environ, JAVA_HOME=str(jdk), KOTLIN_STDLIB=str(next(lib.glob("*-kotlin-stdlib-*.jar"))))
    subprocess.run([sys.executable, builder, library, lib, demo], env=env, check=True, timeout=60)


def test(ipa, apk, jdk, work, save_demo, sdk, save_apk):
    check(hashlib.sha256(apk.read_bytes()).hexdigest() == KOMGA_HASH, "Komga 1.6.69 release APK hash")
    lib = work / "lib"
    lib.mkdir()
    with zipfile.ZipFile(ipa) as archive:
        prefix = "Payload/Kototoro.app/jvm/"
        for name in sorted(archive.namelist()):
            if name.startswith(prefix + "lib/") and name.endswith(".jar"):
                (lib / Path(name).name).write_bytes(archive.read(name))
        config = archive.read(prefix + "sources/config.json")
        bundled = {Path(name).name: archive.read(name) for name in archive.namelist()
                   if name.startswith(prefix + "sources/") and name.endswith(".jar")}
    state = work / "state"
    incoming = state / "incoming"
    incoming.mkdir(parents=True)
    (state / "config.json").write_bytes(config)
    for name, data in bundled.items():
        (state / name).write_bytes(data)
    java = jdk / "bin" / ("java.exe" if os.name == "nt" else "java")
    cp = os.pathsep.join(p.relative_to(work).as_posix() for p in sorted(lib.glob("*.jar")))
    cli = [java, "-Xint", "-Xmx512m", "-Duser.home=" + str(state), "-cp", cp,
           "org.skepsun.kototoro.source.host.SourceHostCliKt", "serve", state / "config.json"]

    def run(*requests, rejected=None):
        # Each invocation reopens the installed state in a fresh VM. Keep stderr out of the protocol.
        data = "".join(json.dumps(r) + "\n" for r in requests)
        result = subprocess.run(cli, cwd=work, input=data, capture_output=True, encoding="utf-8", timeout=75)
        if rejected:
            check(result.returncode != 0 and rejected in result.stderr, "install rejected: " + rejected)
            return []
        if result.returncode:
            raise RuntimeError(result.stderr[-4000:])
        replies = [json.loads(line) for line in result.stdout.splitlines()]
        if len(replies) != len(requests) or any(r.get("error") for r in replies):
            raise AssertionError(str(replies)[:2000])
        return [r.get("result", r) for r in replies]

    def install(file, pkg, version):
        return dict(managementVersion=1, operation="install", path=str(file), sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
                    packageName=pkg, versionCode=version, ecosystem="MIHON")

    initial, = run({"managementVersion": 1, "operation": "list"})
    initial_packages = {item["packageName"] for item in initial["installed"]}
    initial_sources, = run(user_call("sources"))
    komga = incoming / "source.apk"
    shutil.copyfile(apk, komga)
    request = install(komga, PACKAGE, 69)
    installed, filters, prefs = run(request, user_call("dynamicFilters", sourceName=KOMGA),
                                    user_call("preferences", sourceName=KOMGA))
    komga_record = next(item for item in installed["installed"] if item["packageName"] == PACKAGE)
    check(len(komga_record["sourceIds"]) == 3, "APK conversion and three SourceFactory sources")
    check(any(n["name"] == "Unread" for n in filters["filters"]["nodes"]), "real Komga filter method")
    check(any(n["key"] == "Address" for n in prefs["screen"]["nodes"]), "real Komga settings method")
    _, entries = run(request, {"managementVersion": 1, "operation": "list"})
    check({item["packageName"] for item in entries["installed"]} == initial_packages | {PACKAGE},
          "reinstall preserves bundled sources and keeps one package")
    run(dict(request, versionCode=70), rejected="VERSION_MISMATCH")
    run(dict(request, sha256="0" * 64), rejected="Downloaded artifact hash changed")
    sources, = run(user_call("sources"))
    check(len(sources["sources"]) == len(initial_sources["sources"]) + 3,
          "restart after rejected updates preserves all sources")

    demo = incoming / "Studio.jar"
    build_studio(demo, lib, jdk, work)
    _, listing = run(install(demo, "demo.desktop.library", 1), user_call("list", sourceName=DEMO, offset=0))
    manga, = listing["content"]
    check(manga["title"] == "Studio", "Mihon HttpSource JAR returns offline title")
    if sdk:
        demo_apk = incoming / "Studio.apk"
        build_demo_apk(demo, demo_apk, jdk, sdk, lib, work)
        update, = run(install(demo_apk, "demo.desktop.library", 2))
        versions = [p["versionCode"] for p in update["installed"] if p["packageName"] == "demo.desktop.library"]
        check(versions == [2], "binary-manifest APK replaces version 1 of the offline JAR")
        listing, = run(user_call("list", sourceName=DEMO, offset=0))
        manga, = listing["content"]
        check(manga["title"] == "Studio", "converted offline APK lists its title after restart")
        if save_apk:
            shutil.copyfile(demo_apk, save_apk)
    detail, = run(user_call("details", content=manga, fetchMode="FORCE_REFRESH"))
    chapter_data, = detail["content"]["chapters"]
    pages, = run(user_call("pages", chapter=chapter_data))
    check(len(pages["pages"]) == 2, "offline chapter and both page descriptors")
    for index, page in enumerate(pages["pages"], 1):
        response, = run(user_call("image", page=page))
        artifact = response["artifact"]
        check(artifact["byteSize"] == str(len(page_png(index))), f"offline image {index} size")
        check((state / "images" / artifact["relativePath"]).read_bytes() == page_png(index),
              f"cached image {index} bytes")
    run({"managementVersion":1,"operation":"uninstall","packageName":PACKAGE})
    result, = run(user_call("sources"))
    names = {source["name"] for source in result["sources"]}
    check(DEMO in names and KOMGA not in names and len(names) == len(initial_sources["sources"]) + 1,
          "uninstall persists and leaves bundled sources and second source usable")
    if save_demo:
        shutil.copyfile(demo, save_demo)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ipa", type=Path)
    parser.add_argument("komga_apk", type=Path)
    parser.add_argument("--jdk", type=Path, required=True)
    parser.add_argument("--save-demo", type=Path)
    parser.add_argument("--android-sdk", type=Path, help="also build and install an offline APK update")
    parser.add_argument("--save-apk", type=Path)
    args = parser.parse_args()
    if args.save_apk and not args.android_sdk:
        parser.error("--save-apk requires --android-sdk")
    with tempfile.TemporaryDirectory() as temp:
        test(args.ipa.resolve(), args.komga_apk.resolve(), args.jdk.resolve(), Path(temp), args.save_demo,
             args.android_sdk.resolve() if args.android_sdk else None, args.save_apk)
