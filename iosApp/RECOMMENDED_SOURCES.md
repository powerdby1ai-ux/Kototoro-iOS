# Included English manga and manhwa sources

The iOS release bundles the ten extension versions pinned in
[`Scripts/recommended-extensions.json`](Scripts/recommended-extensions.json). They come from the
[Keiyoushi extension catalog](https://github.com/keiyoushi/extensions) and load locally in the app's
JVM runtime. No Android installation, JIT, PC, or personal server is needed after installation.

| Source | Focus | Catalog rating |
| --- | --- | --- |
| Asura Scans | English manhwa translations | Safe |
| Flame Comics | English manhwa translations | Safe |
| Arena Scans | Less common English manhwa titles | Mixed |
| Weeb Central | English manga | Mixed |
| Toonkotsu | English manga and manhwa | Mixed |
| Atsumaru | English manga | Mixed |
| Vortex Scans (Arven package) | English manhwa translations | Safe |
| Manga Ball | English manga and manhwa | Mixed |
| MANGA Plus by SHUEISHA | Official English manga | Safe |
| Webtoons.com | Official English webtoons | Safe |

This selection combines the official services with frequently recommended manga and manhwa sources.
Community references: [recent manhwa source discussion](https://www.reddit.com/r/Manhua/comments/1wu0hfk/mihon_extension_list_updated/),
[manga extension discussion](https://www.reddit.com/r/mangapiracy/comments/1xad88p/best_single_mihon_extension_for_just_manga/),
[scanlator discussion](https://www.reddit.com/r/mangapiracy/comments/1vgr80b/which_scanlator_is_good/), and
[other reader suggestions](https://www.reddit.com/r/mangapiracy/comments/1spfwh7/app_suggestion/).
MangaDex 1.6.5 was excluded because its converted bytecode fails verification in the iOS JVM.
AllManga failed to fetch the tested chapter pages; Kagane and MangaDot required browser verification
on the test network. On 1 December 2026, the ten selected sources loaded in the host JVM and each
returned a catalog, chapters, and an image for a sample English source variant. This is a sample
check, not a guarantee that every title or chapter works.
Comix and MangaFire were excluded because of [recent stability](https://www.reddit.com/r/mangapiracy/comments/1x8j922/im_done_with_comix/)
[reports](https://www.reddit.com/r/mangapiracy/comments/1v4at3o/regarding_mangafire_and_mangaplus_extensions/).

English-only source selection is on by default. The app does not translate works. Adult content stays
off until enabled in Settings. A source marked “Mixed” may contain adult titles; third-party metadata
can be incomplete, so the adult switch cannot guarantee perfect filtering. Source sites can change
or block access independently of the app. Bundled source versions stay fixed until an app update;
the user can install newer versions from the Keiyoushi repository.
