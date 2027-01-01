VZ-DECK 2.0
===========
For the Dick Smith VZ300 and VZ200 with a BennVenn SD loader + 128K.
VIBED BY BPM 2027. VZDOS by Ben Grimmett (BennVenn).


NEW CARD
--------
Best on a freshly formatted card. It must be FAT32, not exFAT. Cards of
64 GB and up usually come as exFAT.

1. Unzip everything to the root of the card (not into a folder). Keep the
   folders as they are.
2. Then copy on your own games and music.
3. Put the card in the VZ and switch on.


WHAT GOES WHERE
---------------
VZDOS.VZ    the DOS, version 2.40.                  Must be in the root.
SHELL.VZ    VZ-DECK.                                Must be in the root.
SYS         everything VZ-DECK needs:
  DECK.CFG      settings, favourites and recents
  PLAYMID.VZ    music players: MID, MOD, PSG, PT3,
  ...           S3M, VGM and XM
  PLAYTXT.VZ    VZ-ED 1.1, the text editor
  VZED.OVL      the rest of VZ-ED
MUSIC       five small demo tunes. Put your own music here too.
README.TXT  this file. Delete it if you like.

Your games can go anywhere, in folders with any names you like.


UPGRADING FROM VZ-DECK 1.0, OR A 2.0 TEST BUILD
-----------------------------------------------
Copy everything off the card first. If you have ever used SAVE with VZDOS
2.32, format the card too: 2.32 could damage a card when it saved. Then
follow NEW CARD above and copy your games back.

To upgrade a card without formatting it:

1. If you have a DECK.CFG from a 2.0 test build, keep a copy. The new one
   has no favourites in it yet.
2. Unzip over the card and say yes to replacing files.
3. Delete these old files from the ROOT, if they are there. They live in
   SYS now:

     PLAYMID.VZ   PLAYMOD.VZ   PLAYPSG.VZ   PLAYPT3.VZ   PLAYS3M.VZ
     PLAYVGM.VZ   PLAYXM.VZ    PLAYTXT.VZ   VZED.OVL     VZED.VZ
     DECK.CFG

   The old demo tunes, DEMO.PSG, DEMO.PT3, DEMO.S3M, DEMO.VGM and DEMO.XM,
   can go too. They are in MUSIC now.
4. Move VZED.CFG from the root to SYS, if you have one.
5. To keep your favourites, put your own DECK.CFG in SYS, over the new one.

Do NOT delete VZDOS.VZ or SHELL.VZ from the root, or anything in SYS.

To go back to 1.0, put the old VZDOS.VZ and SHELL.VZ back, and the old
PLAY files in the root.


KEYS
----
. and SPACE   up, down           M and ,   change tab
RETURN        open, run, play    U         up a folder
A and Z       page up, down      F         find by name
V             favourite on, off  S         sort by name, newest, biggest
L             icons, full list   T         colours
O             sound output       P         play music
J             joystick test      R         RAM test and memory map
E             VZ-ED, new file    B         BASIC
C             DOS command line   H         help

At power-on, hold B for BASIC or SPACE for the DOS command line.
Joystick 1 works too.

RETURN on a .TXT file, like this one, opens it in VZ-ED. There, CTRL+W
folds long lines to fit the screen, CTRL+H is help and CTRL+Q comes back.


IF SOMETHING IS WRONG
---------------------
Nothing starts      VZDOS.VZ and SHELL.VZ must be in the root. Try a
                    freshly formatted FAT32 card.
Icons look cut      SETUP, SPLIT LINE moves the join. L turns the icons
                    off.
NOT SAVED ON CARD   SYS needs its DECK.CFG, exactly 2048 bytes.
NO PLAYER           that kind of music's PLAY file is missing from SYS.

Tested on a real VZ300, and as a VZ300 and VZ200 in the VZonPC emulator.
Not yet tried on a real VZ200.

Source, pictures and the full guide:
https://github.com/imbrendenmurphy-dev/VZ300-and-MIcrobee-games
(the VZ-Deck folder)
