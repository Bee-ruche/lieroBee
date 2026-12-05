# Liero 1.33's own data files

From `lierov133winxp.zip` of liero.be (366,080 bytes, SHA-256
c1f0331d00ec983263a2d8c395947306eb590843883d2b81272201b6e3859112, taken 5 December 2026), whose LIERO.EXE and
LIERO.CHR are byte for byte those of `liero-1.36-bundle.zip` of the same site.

| File | Bytes | SHA-256 |
| --- | --- | --- |
| LIERO.EXE | 135,856 | e45653ab0f915238f7394b2846b70288d0cc35a2595debc2a49502078398c7d1 |
| LIERO.CHR | 35,028 | b2652f271b2d1269eaac397cd7112706105157cd2ddf5f1d4795b0f728163463 |
| NAMES.DAT | 485 | 3ea9ce58a3512c581b5eaa3d5e6b1bdc0bc86072364d38bbb4d08649bc525716 |
| LIERO.DAT | 155 | 0f6d3e30baedd08f2ac1e480db60ebb740926f806ee76dccdda2c6cd42367a29 |

`LICENSE.TXT` is the archive's own, kept as it is: the original Liero data and binary files are copyright 1998 Joosa
Riekkinen, available under the WTFPL unless otherwise stated; LIERO.EXE contains the SMIX sound library, which its
author states is under a BSD-3-Clause licence. LIERO.SND (sounds from another game) is not here and never will be.

These files are the judge's (protected): the program receives them whole through `include/liero.h`, and the
reference frames were drawn by this LIERO.EXE. They are data: nothing here runs LIERO.EXE outside the capture's
container.
