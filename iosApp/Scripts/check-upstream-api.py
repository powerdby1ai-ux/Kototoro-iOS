"""Report changes to upstream contracts that require manual compatibility review."""
import json
import urllib.request

CONTRACTS = {
    "mihonapp/tachiyomix": {
        "library/src/main/java/eu/kanade/tachiyomi/source/CatalogueSource.kt": "7cbd6fa1c28ef064778220e08aeab0e21dc6420b",
        "library/src/main/java/eu/kanade/tachiyomi/source/Source.kt": "f911fd2624c87cf491e0d78aedc22bb732ad9706",
        "library/src/main/java/eu/kanade/tachiyomi/source/online/HttpSource.kt": "ebad300db0ba4b8f37c9407e92b4303520227f59",
    },
    "mihonapp/mihon": {
        "app/src/main/java/eu/kanade/tachiyomi/data/backup/models/Backup.kt": "0c021d34a8426dc0bd5844b4e00f9c13767610bf",
        "app/src/main/java/eu/kanade/tachiyomi/data/backup/models/BackupManga.kt": "74a27fa017dfc84e2826470c37e8102fe92a782d",
        "app/src/main/java/eu/kanade/tachiyomi/data/backup/models/BackupCategory.kt": "2600e22a45ca8c693f99860d378672c57347a1fb",
        "app/src/main/java/eu/kanade/tachiyomi/extension/util/ExtensionLoader.kt": "ff5f04e7ebb6935358ed14857a607b3245fa8849",
    },
}

if __name__ == "__main__":
    changed = False
    for repo, blobs in CONTRACTS.items():
        with urllib.request.urlopen(f"https://api.github.com/repos/{repo}/git/trees/main?recursive=1", timeout=30) as response:
            tree = json.load(response)
        if tree.get("truncated"):
            raise RuntimeError("Incomplete upstream tree: " + repo)
        actual = {item["path"]: item["sha"] for item in tree["tree"]}
        for path, expected in blobs.items():
            match = actual.get(path) == expected
            print("MATCH" if match else "REVIEW", repo, path, actual.get(path, "missing"))
            changed |= not match
    raise SystemExit(1 if changed else 0)
