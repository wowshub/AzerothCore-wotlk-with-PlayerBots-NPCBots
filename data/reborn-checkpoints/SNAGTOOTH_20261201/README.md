# Snagtooth 126 source and acceptance checkpoint

This checkpoint records the cumulative SNAGFIT1C client source, generation scripts and the user's acceptance of **right-hand Hunter rifle projectile origin**. The exact tested local resource package remains outside public Git; see `LOCAL-RESOURCES.md`.

`client-source` preserves the source content packaged with the tested EXE; Git normalizes text line endings, so byte-identical file hashes refer to the local package. It includes other concurrent client work and must **not** be copied wholesale over a newer client tree. Apply only reviewed Snagtooth-specific differences to the current baseline, especially in `Unit_C.cpp`, `RebornNeutralHelmet.h` and `Blizzard_Wardrobe.lua`. The tracked wardrobe file receives only two appearance whitelist entries (Snagtooth and Titan) from the cumulative package. The server body policy snapshot is cumulative package material; the user compiles server source themselves.

The cape geometry, larger helmet and wardrobe preview changes were packaged and structurally checked, but this checkpoint does not claim that every appearance or animation has passed in-game testing. `ACCEPTANCE.md` separates the confirmed rifle result from those pending observations.

`tools` require the separately obtained local source Snagtooth M2/SKIN and the documented intake paths. The rifle event script consumes the exact cape-stage M2, preserving the 1B skin. No game model, skin, DBC, MPQ or EXE is uploaded here.
