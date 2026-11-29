"""Create two real Mihon repository versions with original, redistributable Studio artwork."""
import argparse
import json
from pathlib import Path
import runpy
import tempfile

builders = runpy.run_path(str(Path(__file__).with_name("test-packaged-extensions.py")))


def stage(lib, jdk, sdk, output):
    with tempfile.TemporaryDirectory() as temporary:
        work = Path(temporary)
        jar = work / "Studio.jar"
        builders["build_studio"](jar, lib, jdk, work)
        for version in (1, 2):
            root = output / f"v{version}"
            (root / "apk").mkdir(parents=True, exist_ok=True)
            tools = work / f"tools-{version}"
            tools.mkdir()
            apk = root / "apk/Studio.apk"
            builders["build_demo_apk"](jar, apk, jdk, sdk, lib, tools, version)
            index = [{"name": "Mihon: Demo Library", "pkg": "demo.desktop.library", "lang": "en",
                      "apk": apk.name, "version": f"1.6.{version}", "code": version, "nsfw": 0,
                      "sources": [{"id": "9007199254740881", "lang": "en", "name": "Demo Library"}]}]
            (root / "index.min.json").write_text(json.dumps(index), encoding="utf-8")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("lib", "jdk", "sdk", "output"):
        cli.add_argument(name, type=lambda arg: Path(arg).resolve())
    args = cli.parse_args()
    stage(args.lib, args.jdk, args.sdk, args.output)
