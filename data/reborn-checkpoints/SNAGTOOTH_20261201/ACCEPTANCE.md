# SNAGFIT1C acceptance and remaining tests

2026-12-01: user reported that the Snagtooth Hunter shot **now fires from the right hand** after SNAGFIT1C. The screenshot supplied immediately before showed equipped item 40385《死亡的使者》; the world's item record identifies it as a gun (`class=2`, `subclass=3`, `InventoryType=26`). This is the accepted behavior. The user did not state that every gun, crossbow, bow or animation state was tested.

The 1A-only spell 75 override and 1B final missile override were both followed by the user's “still left hand” report. The 1C combination added model attachment 36 and `$BWP`/`$BWR` events, moved the final origin to model socket 36 with hand-1 fallback, and retained right-hand gun attachment. This sequence of evidence supports the combined 1C fix, not a claim that any one subchange alone was sufficient.

The same cumulative package includes a five-bone pleated cape, larger helmet profile, transmog thumbnails and body-shape policy. Helmet scale increased from 1B `(1.32,1.40,1.16)` to 1C `(1.52,1.61,1.33)` after the user said it still looked small. The user has not yet given a post-1C helmet or cape acceptance result. Those items remain candidates.

Offline checks: final client Release `Wow64.exe` built successfully; M2 retained 121 sequences, 120 bones and 2240 vertices; rifle socket 36 maps to right-hand bone 103, and events bind to 106 at 430ms and 49 at 615ms. No server compile was performed, per the user's instruction. The user's in-game rifle observation is the decisive acceptance evidence.
