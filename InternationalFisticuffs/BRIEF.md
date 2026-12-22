# What BPM asked for

His words, in order. Later requests override earlier ones. Messages marked *(abridged)* were shortened in the chat's own record.

## 1. The original brief (12 Nov 2026)

> Design an original Street Fighter II-style fighting game for a real VZ300 with the BennVenn SD Loader and 128 KB RAM expansion. You choose the title, premise, setting, and characters.
>
> Make it a side-view, one-on-one fighter with best-of-three rounds, health bars, a round timer, and a single-screen arena. Capture the feel of Street Fighter II through spacing, jumps, crouching, blocking, and punishing missed attacks. Give attacks distinct wind-up and recovery so players can read their opponent and make deliberate choices.
>
> Build around a direction pad and two attack buttons. Standing, crouching, and jumping should change what those buttons do. Give each fighter one or two signature moves with forgiving inputs. Start with two fighters who play differently, such as a fast close-range fighter and a slower fighter with longer reach. Make both playable against the CPU, then add local versus play if the available controls support it reliably.
>
> Use bold pixel silhouettes and a few strong poses so players can read both fighters when they overlap. Keep the background simple, the health bars easy to see, and the sound focused on hits, blocks, and round endings. Prioritize responsive controls and a steady fight over roster size and animation count.
>
> Use the expansion's banked RAM for assets such as fighter frames and stages. Keep the active match code and state available throughout the round, and plan SD loading around the menu and match transitions. Verify the memory map and controller behavior for the target hardware and firmware before committing to either. [BennVenn SD Loader manual](https://www.vz200.org/bushy/manuals/manual%20-%20hardware%20-%20BennVenn%20SD%20Card%20Reader.pdf)
>
> Pitch the full game, including its roster and single-player progression, then define a first playable build with two fighters, one arena, and a complete match against the CPU. Explain how you'd test input response and redraw speed on the real VZ300 before expanding the game. Save it my PC and github

## 2. Second player

> Go! Add the second player controls as I will fix the joystick.

## 3. After playing v0.5 *(abridged)*

> ACtion is nice and fast. Alas, I feel I would prefer a Streetfighter world fighter themed game. Dusty's whip(?) seems very hard to beat. the level background is atrocious.

With it came a list of art priorities: depth and atmosphere, less visual noise, better colour distribution, architectural detail,
character readability, grounding (shadows), pixel economy, and no loss of speed. He asked for a genuine 128x64 four-colour mock-up in the
exact palette first: "the actual pixels we can put on the hardware, not an idealised illustration".

## 4. Scrolling

> It it possible for the background to scroll left and right within a limited range? Proceed

## 5. World tour

> Yes I'd like the street fighter style world tour, with main st as one stop. Make the other arenas nice and clear and beautiful

## 6. Roster and moves

> Yes Please add multiple distinct selectable fighters, with one an unselectable boss character. Ensure all characters have idle animations, taunts, special and finishing moves enabled with joystick and button combinations. Ensure all scene artwork is clear, legible and interesting. Add subtle background animations.

## 7. Depth

> it'd be great if the backdrops had some kind of depth, bas relief. they are clean, but they look very flat

## 8. After playing v0.7 (this led to v0.8)

> Actually it plays pretty good. I wonder whether a green outline around the sprites, that worked so well in our Tiger Gate game (in a different colour), would fix some of the visibility issues?
>
> For one, i note the horizontal line at the far ground level seems to appear in front of the players sometimes - and it's such a heavy horizontal line that appears in every level - I don't like it.
>
> It would also allow the backgrounds to be stylised and artworked right up - because presently the background artwork is terrible. I'd like the artwork itself to be part of the attraction of the scene. You know - like Streetfighter 2 lol, or dare I say it - as adventurous and stylised as Tiger Gate. bitmapped, dithered, cartoony, comic , themed. I'd like to rename the title "International Fisticuffs!"

Tiger Gate is in `../TigerGate/`; `screenshots/showcase.png` there shows the look he likes.

## 9. After playing v0.8 on the real VZ300 (this led to v1.0)

> I'd almost forgotten about this game but I just played in on my VZ300 hardware and I think it's brilliant. I'd like you to pick it up and polish it into a fantastic game that would've seemed like a commercial release in the early '90s in an alternate future where the VZ was relevant lol. This will really be the first of it's style on the VZ and I want it to be definitive. We can add SD card streaming wherever you think it might add value, but I'm thinking the attract sequence is where we could start, and I'm open to your ideas.
