# BANKPROB: is there more RAM to reach in the SD loader?

The BennVenn loader has 128K, but programs are only known to reach 56K of it on a VZ300 (see VZ-DECK's RAM test, key M).
That comes from MAME's model of the loader. This program looks for bank switches MAME does not know about, in the unused
bits of ports 55 and 58. For a VZ300 only; a VZ200 gets a message.

Tested in the VZonPC emulator, with pretend hidden banks. **On a real VZ300 (1 January 2027) it found no
hidden RAM.**

## Running it

1. Copy `release/BANKPROB.VZ` to the card and run it. Use a spare card, or one you have a copy of.
2. Wait about 10 seconds for the verdict, and take a photo.
3. If it says `SOMETHING NEW!`, press T, and take a photo of that too.
4. X restarts the VZ from the loader.

If it freezes, or the screen turns to rubbish, switch off and on, and note the last thing it said.

## Reading it

Each line is one bit, tried alone on port 55, then on port 58. D is the bank at 4000-67FF, U the one at B800-FFFF.

- Bits 1 and 2 of port 55 should say `D1 U0` and `D0 U1`: the known switches. Everything else `D0 U0` = that bit does nothing.
- `D1` or `U1` anywhere else: that bit also switches a known bank.
- `D?` or `U?`: memory it does not recognise. T then says whether it is:
  - `NEW RAM`: hidden memory!
  - `KNOWN, MOVED`: RAM already in reach, at another address
  - `NOT RAM`: nothing that keeps what is written to it

`NO HIDDEN RAM FOUND` covers every combination of both ports with bit 0 on. It does not rule out some other port.

## Is it safe?

It never touches the SD card's ports. Bit 0 of both ports stays on, so the loader's ROM is never in the way of a write, and
VZ300 mode stays on. Until T is pressed it only reads under settings nobody has tried; it writes its marks under the known
ones, and puts back what was there. What an undocumented bit does on a real loader cannot be known beforehand, though.

`py build.py` in `src/` builds it.
