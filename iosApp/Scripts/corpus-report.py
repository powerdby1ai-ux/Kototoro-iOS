"""Measure conversion and static manifest inspection without loading any untrusted source classes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import zipfile


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("ipa", type=Path)
    args.add_argument("corpus", type=Path, help="Kami Tests/corpus at the revision recorded in RESEARCH.md")
    args.add_argument("--jdk", type=Path, required=True)
    args.add_argument("--out", type=Path, required=True)
    a = args.parse_args()
    java = a.jdk.resolve() / "bin" / ("java.exe" if os.name == "nt" else "java")
    manifest = json.loads((a.corpus / "manifest.json").read_text(encoding="utf-8"))
    report = []
    with tempfile.TemporaryDirectory() as scratch, zipfile.ZipFile(a.ipa) as ipa:
        work = Path(scratch)
        for n in sorted(ipa.namelist()):
            if n.startswith("Payload/Kototoro.app/jvm/lib/") and n.endswith(".jar"):
                (work / Path(n).name).write_bytes(ipa.read(n))
        cp = os.pathsep.join(p.name for p in sorted(work.glob("*.jar")))
        command = [java, "-Xint", "-Xmx512m", "-cp", cp]
        for entry in manifest["artifacts"]:
            if entry.get("role") not in {"execution", "measurement"}:
                continue
            apk = (a.corpus / entry["path"]).resolve()
            if hashlib.sha256(apk.read_bytes()).hexdigest() != entry["sha256"]:
                raise ValueError("Unexpected fixture bytes: " + entry["name"])
            row = {"package": entry["package"], "version": entry["version"], "sha256": entry["sha256"]}
            target = work / "converted.jar"
            try:
                subprocess.run(command + ["org.skepsun.kototoro.dex.DexConvertCliKt", apk, target],
                                            cwd=work, capture_output=True, text=True, timeout=90, check=True)
                with zipfile.ZipFile(target) as jar:
                    row["classes"] = sum(n.endswith(".class") for n in jar.namelist())
                inspection = subprocess.run(command + ["org.skepsun.kototoro.source.host.SourceHostCliKt", "inspect", target],
                                            cwd=work, capture_output=True, text=True, timeout=30, check=True)
                info = json.loads(inspection.stdout)
                match = info["packageName"] == entry["package"] and info["versionCode"] == entry["versionCode"]
                row["result"] = "inspected" if match else "identity mismatch"
            except subprocess.TimeoutExpired:
                row["result"] = "timeout"
            except subprocess.CalledProcessError as error:
                row["result"] = "conversion failed" if "classes" not in row else "inspection failed"
                row["diagnostic"] = next((x[:250] for x in error.stderr.splitlines() if "Exception" in x), "see console")
            report.append(row)
            print(row["package"], row["result"], flush=True)
    a.out.write_text(json.dumps({"scope": "static conversion and identity only", "artifacts": report},
                                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
