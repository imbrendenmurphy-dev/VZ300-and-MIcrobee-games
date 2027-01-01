# VZDOS 2.40

Ben Grimmett's (BennVenn) VZDOS 2.32 with its card bugs fixed. Tested in the VZonPC emulator as a VZ300 and a
VZ200. **VZ-DECK 2.0 runs on it on a real VZ300**, and a program saved from BASIC there loaded back after a
restart, with `chkdsk` finding no errors on the card. A game and a song stored past 8 GB on a 32 GB card ran there too
(2 January 2027).

`VZDOS.VZ` in `release/` is this version. It starts VZ-DECK at power-on.

## Trying it on a real VZ

1. Use a spare card, or copy everything off the card first. Cards 2.32 has saved to may already be damaged: format it
   on the PC (FAT32, 32K clusters) and copy the files back.
2. Copy `VZDOS.VZ` and `SHELL.VZ` on first, then everything else.
3. Switch on holding SPACE. It should say `SD LOADER V2.40`.
4. In BASIC, save a few programs, save over one of them, load them back, then run `chkdsk X:` on the PC (X: is the card).
   `chkdsk` should find no errors. (It may mention free space: VZDOS does not update that count.)

To go back, put the old `VZDOS.VZ` on the card again.

## Fixed

**Saving**
- `SAVE` looked for the card's file table (FAT) without adding where the partition starts. On a partitioned card it
  could write the program over the root folder and still say `SAVED!`.
- A program whose file came to an exact multiple of 512 bytes did not stop at its end: stray writes all over the card.
- Only one of the two FAT copies was updated.
- A full card or a full folder was not noticed. Now `CARD FULL` or `FOLDER FULL`, and nothing is written.
  (Saving over an existing file deletes the old one first, so on a full card the old one is gone.)
- `SAVE ""` made a file without a name. The recorded size was 12 bytes too big.

**Loading**
- Nothing past 8 GB could be read. Sector numbers are now 32-bit.
- Files with a cluster numbered 65536 or 65537 (and each 65536 after that) were read from the wrong place, on any card.
- Files of more than one cluster did not load from a partitioned card.
- Files without the archive flag, or read-only ones, were `NOT FOUND`.
- Skipping through a file (`$5F15`) went wrong from the middle of a cluster, or with the buffer moved. It is faster too.
- Reading on past the end of a file or folder read random sectors.

**Command line**
- `LOAD` said `FILE FOUND` when it wasn't. A bad number printed rubbish, not `ARGUMENT ERROR`. Each command used up a
  little stack.

## The same as before

All entry points (`$5F00`-`$5F1B`, `$568C`, `$575D`, `$578E`, `$569D`, VZ-DECK's `$5BBD`) and variables. `$575D` and
`$568C` still take the sector in E:HL. `$568C` writes in the same 8 GB as the last sector read, so a game that reads a
sector and writes it back works anywhere on the card.

## Not fixed

- The loader's built-in BIOS, which finds `VZDOS.VZ` at power-on, is in the cartridge and probably has the 2.32 bugs.
  Only Ben can change it. This is why `VZDOS.VZ` goes on the card first.
- FAT32 only: cards of 64 GB and up usually come as exFAT and need formatting.
- The DOS waits for ever if a card stops answering, and very old cards (SD version 1) may not start.
- The command line's `BACKUP` looks unfinished in 2.32. It is unchanged and untested.
