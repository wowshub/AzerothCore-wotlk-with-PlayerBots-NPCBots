# Journey card textures

These 256×128 RGBA TGA files are generated offline from reviewed local sources.
The addon never loads remote image URLs.

Rebuild and verify from `azerothcore-wotlk`:

```powershell
python .\tools\smq_catalog\prepare_adventure_guide_images.py
python .\tools\smq_catalog\prepare_adventure_guide_images.py --check
python -m unittest tools.smq_catalog.tests.test_adventure_guide_images -v
```

Source URLs, authorship, use basis, crop focus, and SHA-256 values are recorded in
`tools/smq_catalog/content/adventure_guide_images.json`. The selected game media
remains © Blizzard Entertainment and is included only for this personal,
non-commercial addon prototype. The Outland concept image is credited to Peter Lee
and Blizzard Entertainment.
