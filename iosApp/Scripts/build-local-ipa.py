"""Build the interpreted converter on any JDK host and package it with the pinned native iOS release."""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE_SHA256 = "178aea73183dcfd7eb45ff0c7d5bdd5eddd5cea7e0bc436c072eb892fba70ab5"
LIB = "Payload/Kototoro.app/jvm/lib/"
CONVERTER = LIB + "10-dex-convert.jar"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compile_converter(base, directory, kotlin, java):
    libs = []
    for name in sorted(base.namelist()):
        if not name.startswith(LIB) or name == CONVERTER or not name.endswith(".jar"):
            continue
        jar = directory / Path(name).name
        jar.write_bytes(base.read(name))
        libs.append(jar.name)
    classes = directory / "classes"
    source = ROOT / "dex-convert/src/main/kotlin"
    compiler = [java, "-cp", str(kotlin / "lib/*"), "org.jetbrains.kotlin.cli.jvm.K2JVMCompiler"]
    version = subprocess.run(compiler + ["-version"], capture_output=True, text=True, check=True)
    if "kotlinc-jvm 2.4.0 " not in version.stdout + version.stderr:
        raise ValueError("Kotlin compiler 2.4.0 required")
    subprocess.run(compiler + ["-no-stdlib", "-no-reflect", "-module-name", "Kototoro_dex-convert",
                   "-jvm-target", "11", "-classpath", os.pathsep.join(libs), "-d", str(classes),
                   str(source)], cwd=directory, check=True)
    jar = directory / "converter.jar"
    with zipfile.ZipFile(jar, "w") as archive:
        for file in sorted(classes.rglob("*")):
            if file.is_file():
                entry = zipfile.ZipInfo(file.relative_to(classes).as_posix())
                archive.writestr(entry, file.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    return jar


def build(baseline, output, kotlin, java):
    if baseline.resolve() == output.resolve() or digest(baseline) != BASE_SHA256:
        raise ValueError("Expected the original Kototoro v2.5.2 unsigned IPA as input and a separate output")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch, zipfile.ZipFile(baseline) as base:
        directory = Path(scratch).resolve()
        converter = compile_converter(base, directory, kotlin.resolve(), java)
        package = directory / "candidate.ipa"
        with zipfile.ZipFile(package, "w") as result:
            for item in base.infolist():
                with result.open(copy.copy(item), "w") as target:
                    with (converter.open("rb") if item.filename == CONVERTER else base.open(item)) as src:
                        shutil.copyfileobj(src, target, 1024 * 1024)
        with zipfile.ZipFile(package) as result:
            if result.testzip() or result.namelist() != base.namelist():
                raise ValueError("IPA integrity check failed")
            for item in base.infolist():
                if item.filename == CONVERTER:
                    expected = converter.read_bytes()
                else:
                    expected = base.read(item)
                if result.read(item.filename) != expected:
                    raise ValueError("Bundle member mismatch: " + item.filename)
        package.replace(output)
    print(digest(output), output.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--kotlin", type=Path, required=True, help="unpacked kotlinc directory")
    parser.add_argument("--java", default="java", help="JDK 24 java executable on PATH or its absolute path")
    args = parser.parse_args()
    build(args.baseline, args.output, args.kotlin, args.java)
