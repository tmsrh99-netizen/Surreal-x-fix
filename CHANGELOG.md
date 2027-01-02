# Changelog

Everything this build has gained over the first public version of
[Surreal X](https://github.com/Rockso85/Surreal-X) (1.0.0, commit `c9cdad4`), newest first. It was put
together from the patches themselves: every version that is in the history of this repository was
compared with the one before it. Numbers that are missing were test builds or went straight into the
next one.

## 2.5 (2 January 2027)

**Online, new**
- **Play its mode**: View on a server in Online Servers fetches its files and runs its own game, alone or hosted for
  others. These are the scripts of that server and no imitation. What the server tells about its settings is taken over
  and shown. What only stands on the server's disk cannot be known, and the page says so.
- **Chat**: answers that fit what was just said, your own lines, what you said before and the names of the others. What
  you type finds the lines that go on from it. In the Game menu, and as a button in Customize Controls.
- The list of servers stays, also over the next start, until you search anew. It opens while you are on a server too.
- Files come in the background: the other menus and the game go on, and the bar at the top says how far it is.
- Whoever is put out of a server learns why, on the screen, in the console and in the log.
- The log lists every server that answered, with its rules and mutators.

**Online, fixed**
- Doors, lifts, levers and other moving things were not there on servers. That was also why one got stuck in open
  doorways.
- Messages about the 511th thing in a level were read one bit short, and all that followed in the packet was nonsense.
  Things were missing, and players were thrown out or left standing as spectators. On busy servers it happened all the time.
- Walking on slopes and stairs jerked about three times a second. The eyes follow the body smoothly now.
- A server that is about to change its level, and files that its web space has in another version, no longer lead into an
  endless loop.
- Messages that a server's own display swallows are in the console as well.

**Mods, new**
- **Get Mods**: finds mods, levels and campaigns on the web and puts them straight into the game, from .zip, .7z, .umod
  and .uz. It follows the links of ordinary pages, so it is not bound to one site: the Unreal Archive, OldUnreal, Medor's
  collection, UnrealSP and the Internet Archive are there, and any address can be typed or listed in
  `System/mod-sources.txt`. It names what a mod still needs and looks for that too, also on the web spaces of servers you
  have visited.
- **Downloaded Files**: makes what servers gave you part of your own game.
- Saves remember which mods and mutators were on.

**Menus and controls, new**
- **Unreal's own menus** and every window that a mod or a server opens work with the controller: the left stick moves the
  pointer, the D-pad goes from button to button, A clicks, B closes, Y types. In the Tools menu, or on the Menu button.
- Lists go faster the longer you hold, and LT and RT jump ten lines.
- A row of guns as another way to choose: LB and RB step along it while you go on looking, running and firing. It is the
  usual way online, where the wheel got in the way. Time no longer slows down there.
- Aim help counts for players and bots in matches, online too, but not for team mates. Zoomed in, the speed has a setting.
- "Last weapon" and "Chat" as buttons. A voice of your choice in Player Setup.
- Title music: the original, a longer version, a random song, or none.
- Health bars on servers: ours or the server's.

**Fixed**
- Characters of Unreal Tournament were black, as their skins were never put on, and in Player Setup they leaned with the
  camera.
- A mutator made for a newer version of 227 could crash the game. It is told now, and the game goes on.
- Laser beams of some mods were drawn twice, as new things had their first turn one picture too late.

**Faster**
- Windows and displays of mods with small mistakes in their scripts held the game down to 15 pictures a second, as every
  mistake was worked out and written down with every picture.
- Music is made at the speed the console plays it, and no longer converted.
- The log says what part of the drawing takes how long when it is slow.

**Changed**
- Vibration is 4 of 10 unless you have set it.
- View shows or hides the log in the console page, as LT jumps through lists now.

## 2.4.5 (1 January 2027)

**New**
- "Steady guns": a few guns of mods swing across the whole screen while you walk, in the real game too. They are held
  as calmly as the others now. Switch it off, on the page with the HUD settings, to have them as they were made.

**Fixed**
- Servers with another build of Botpack, Emitter or UPak were turned down with "The server runs another version of
  Unreal than yours". The server's files are fetched now, and your own come back when you leave.
- Servers that hand out their files packed: every file was turned down as "did not arrive whole", over and over. They
  are unpacked now.
- Files whose ending is in capitals, like `.UAX`, `.UTX` and `.U`, were not found.

## 2.4.4 (31 December 2026)

**New**
- The pages of mods, mutators and game types say which files a mod needs that are not installed, before you switch it on.
  The switch "Say what mods are missing" counts for this too.

**Fixed**
- Mods that were in the game folder before `more-mods.py` ran are known by their proper names and descriptions.

## 2.4.3 (31 December 2026)

**New**
- When a mod looks for a file that is not installed, a short message names the mod and the file, once for each file.
  Switch: "Say what mods are missing", on the page with the HUD settings.

**Fixed**
- A file that a mod had looked for in vain counted as installed from then on.

## 2.4.2 (31 December 2026)

**Fixed**
- Teleporters let you through even when items lie in them. Unreal remembers only four things that touch something, and
  mods that hand out items at the start of a level, like AgePack, filled a portal with them before you got there. In
  the chapter levels of Nightmare that meant falling to your death.
- A mod that looks up a setting of something that is not installed no longer has its script cut off there. It carries on
  without it, as in the real game.

## 2.4.1 (31 December 2026)

**Fixed**
- Files from servers: each one is tried three times, one that breaks off is noticed, moved addresses and names with
  spaces work, and one failure no longer spoils all files after it. If the server hangs up meanwhile, the rest still
  comes, and the server is asked again. When something fails, the message names the file and the reason.
- Between two levels of a server, the game shows which file it is getting.
- Servers that want some seconds between two visits are asked again after that time. Until now the game gave up, which
  happened with levels that one leaves quickly.
- What can never be read from a server is no longer asked for again and again, which held up what came after it.
- Servers are told that this line can take more, up to what they allow. That helps where much is going on.
- The console stays large when you scroll up, also when only a little has been said.
- Characters of Unreal Tournament, like the Male Commando, wear their clothes: four pictures at once instead of none
  or one for everything. Skin chooses among whole outfits with their faces.

Downloads were checked with a web space that broke off twice for every file.

## 2.4.0 (31 December 2026)

**New, all of it for Unreal 227k**
- Solid objects: the boxes, barrels, vases, chairs and tables of 227k fall, tumble, pile up, float, break, and can be
  pushed, shot, stood on, carried and thrown. The joints that scripts can put between them work as well: hinges,
  sockets, fixed ones, and ones that hold only some directions.
- Vehicles for mods that bring some: on wheels, on tracks, hovering, helicopters and planes, and the repulsors that keep
  things afloat.
- Ropes that hang, swing in the wind, lie on things and can be cut.
- Land made of heights, with several textures painted over each other, holes in it, and solid to everything.
- Grass that stands upright and sways.
- Models that wobble when something touches them.
- Limbs that reach for a point, feet that stand on uneven ground, heads that turn to look, and jaws that move with a
  voice, for models with bones.
- What 227k tells a script about how somebody moves: which way, whether running, crouching, swimming, jumping or dodging.

**Fixed**
- Scripts that look along a line for everything in the way were told the wrong places where it was hit. This concerns
  all versions of the game.

Boxes, grass and the shape of land were measured against the real 227k, ropes in part. Joints and vehicles behave wildly
there, so they follow its documentation. No map with land and no mod with vehicles was at hand: test pieces had to do. Helicopters, planes, feet on uneven ground and
jaws that move with a voice have not been tried yet.

**Not yet, all of it only in 227j and 227k:** bodies that go limp (they fall in one piece), plants scattered over land,
levels inside levels, and the database for mods.

## 2.3.2 (31 December 2026)

**Fixed**
- **Leave Server** leaves. Until now the game knocked at the server again right away. Loading a save while on a
  server leaves it as well.
- What gets lost on the way is sent again. A packet that could not be read counted as arrived, and what was in it
  was gone.
- What you do goes to the server before the picture is drawn and not after, which is up to a whole frame sooner.
- The shop on servers waits for the whole list, however long it takes, asks again if it broke off, and has the last
  item too, which the GemDagger itself leaves out.
- Servers can keep settings such as your password on the console: commands that name a class without its package,
  like `set playerpawn password`, are understood.

Checked on a real 227i server with a list of 200 items, also with one packet in seven thrown away.

## 2.3.1 (31 December 2026)

**Fixed**
- Doors that ask for a security code, in Operation: Na Pali and Xidia: a number pad stands beside the game's window.
  Until now there was no way to answer with a controller, and one could not go on.
- Mods that store their settings for later could end the game, among them the tutorial of Operation: Na Pali.

**New**
- The shop works on servers with a GemDagger. It asks the server what it sells and buys it for the frags you have
  there. Checked against the GemDagger of the Aura pack on a real 227i server.
- Such servers ask for a password to know you by. If you have none, one is made up once and kept.

**Changed**
- The shop looks like the other windows of the menu, with departments as tabs.
- The README lists everything that is different from Surreal X 1.0.0.

## 2.3.0 (31 December 2026)

**Fixed**
- Joining a server with mods: you are a player there now, not an onlooker. 227 orders what it sends about a mod
  by the identity of its files, which this version did not know. Checked against a real 227i server with AKcoop2,
  Aura and Return to Na Pali.
- Servers that wait for everybody to be ready hear it when you press fire.
- Mods whose maker removed the source text, like AuraMusicBox, no longer fail to load.

**New**
- The console shows everything as it comes in: pickups and deaths, what the server says, what others say, your
  commands and their answers. The right stick scrolls back through it, LT adds the log.
- A new team in Player Setup counts at once, on servers too.
- Mutators and rules say what they do: what becomes what, which values change and by how much, what happens at a
  death or with time. It is read from their scripts, and those we know have a text of their own as well.
- "Small targets" (Options, Controls): pupae, flies and other small creatures are easier to hit with a controller.
- `more-mods.py --fonts` gets the fonts that campaigns made for Unreal Tournament show their text with.

## 2.2.0 (31 December 2026)

**Fixed**
- Mods that replace creatures work as in the real game again. AKcoop2 stopped after the first creature, and its
  own ones vanished because nobody asked it about them.
- Mutators that lose the ones after them, like Celd2 and Celd3, no longer do: all that are on take part.
- Joining a server no longer shows "You were killed".
- The ping of a server is asked several times, and the quickest answer counts.
- Old levels give most of their memory back, and the log no longer stays in memory. When memory runs short, HD
  textures become smaller. That ended the game before.
- A missing file is searched for once per level, not several times in every frame. That made levels with the
  display of Unreal Tournament very slow when its fonts were missing.
- Flying creatures find a way around a wall, and creatures that are told to shoot but have no movement for it
  shoot anyway, like the Manta Hunter.
- A crash when some old packages are loaded with 227j and k.

**New**
- "Helpers return" (Options, Game): Nali who open the way, as in Harobed Village, come back when they are killed.
- "Our extras" (Options, Extras) switches everything off that this version adds to the gameplay. "With monster
  mods" says whether our own enemies and swaps come on top of what a mutator does.
- "Mod guns" has four strengths.
- Campaigns, mods, mutators and player models that were copied into the folder are found without any list,
  models of Unreal Tournament too. Mods found that way are off until you switch them on.
- Descriptions for the guns, creatures and items of mods. They come from the texts that came with the mod, from
  its scripts, or were written for this version. `more-mods.py` keeps those texts now.
- The settings of mods also show choices and rows of numbers.

**Changed**
- Shorter names in the settings, and the Rates page is now called Extras.

## 2.1.0 (30 December 2026)

This one is about Unreal 227i: what its levels and mods can use and this build did not have yet. Where it was
possible, it was compared with the real game.

**Models with bones**
- They are drawn and move. Until now they were invisible, like the War Machine and the new Xan of
  SkeletalChars.
- Scripts can bend, stretch and move single bones, play a movement on a part of the body, and hang things on a
  bone. Weapons are held by the hand.

**Water and moving shapes**
- Water surfaces of 227 make waves, and splash where something falls in.
- Models whose shape follows a moving picture.
- Zones that scripts move around, like water that rises.
- Movers that turn can push along whoever stands in the way.

**Light and glow**
- Glows around lamps with beams and reflections in the lens, and the glow of the sun. The glow of ordinary
  lamps comes and goes softly in 227.
- Sunlight that falls the same way everywhere, lamps with a reach of their own, and the finished lamp light
  that 227's editor stores with static meshes.
- Colours that a level gives to single things, and fog that belongs to a room.
- Surfaces that mirror a picture of the room.

**Pictures**
- Textures that move, turn, fade, are mixed from others or are painted by scripts, also in full colour.
- Decals and textures that end at their edges instead of repeating.
- Screens and HUDs can show a view from somewhere else, turned and raised pictures, and triangles.
- Mirrors, portals and screens with a look of their own.

**For mods**
- Mods can join in without replacing the player: hear what he is about to do, and draw over the HUD.
- Volumes, one-sided walls, and blockers that choose whom they stop.
- Functions for saved games, travelling to the next level, log files, languages and hooks into other
  functions.
- Creatures that are told to can see through glass and grates.
- Pictures and sounds that a mod loads by their full name, with the group in it, are found.
- `HasAnim` no longer claims that a model has movements it does not have.

**Known limits**
- Sunlight did not match the real game in the one comparison that was made, and mirroring surfaces are off when
  the view is turned. No level that was looked at uses either.
- A bone that a script hangs on another one ends up in a different place than in 227i.
- Reverb set by a zone is not there.
- All of this was tested on a PC. The part of it that draws on the Xbox could only be compiled.

**Left out for good:** the level editor, web administration, recording demos, and the anti-cheat of 227.

**Not yet, all of it only in 227j and 227k:** terrain, vehicles and ragdolls, grass, ropes and cloth, physics of
solid objects, heads and feet that follow the ground, levels inside levels, lip sync, and some script functions.

## 2.0.0 (30 December 2026)

A new first number, because this is hardly the program anymore that 1.0.0 was: online play, campaigns,
Unreal 227, mods, a shop and new light have come since. Everything up to the repairs is new. What follows
them was first built as 1.0.33.

**Static meshes of 227**
- They are drawn, with the light and fog of the room they stand in, and mirrored or see-through where they
  are made that way. Pieces of ground, machines and lifts in levels made for 227 were missing until now.
- They are solid. You walk on them, ride them, and shots, grenades and creatures' eyes stop at their real
  shape instead of a cylinder around it.
- Meshes that a level stretches in one direction are drawn stretched.

**Host a Game**
- **Game > Host a Game** opens a level to others, for co-op or a match: other consoles with this build, and
  PCs with the same version of 227. Rules, difficulty, places, name and password are chosen there.
- Games in the same house show up under **Online Servers > At home**.
- Guests get missing levels and mods from the host, follow into the next level and keep what they carry.
- **Your Online Game** shows who is there, sends someone away, or takes everyone to another level.

**Projectors of 227**
- Pictures that a level or a mod throws onto walls are drawn: on the level, on doors and lifts, on static
  meshes, and on creatures where the maker wants it. **Projected pictures** switches them off.

**Shadows**
- Shadows of creatures and things, bullet holes and scorch marks also fall on doors, lifts and static
  meshes. Static meshes throw shadows of their own when the light of a level is worked out anew.

**Script functions**
- About ninety functions that 227 added for mods and that did nothing until now do their work: rotations
  as quaternions, curves, tracing against the shape of a mesh, sorting, calling functions by name, reading
  and writing properties as text, drawing turned and stretched pictures, writing on screens in a level,
  lights that only fall on one thing, and more.

**Repairs**
- Music in the Ogg format could end the game when the piece was over and started again.
- Stopping time could end the game when something disappeared in that moment.
- **As a guest on servers**, you did not hear the sounds that the server plays, and doors and lifts stood
  still. Both work now.
- With 227k, about thirty of the levels tried here, some from the campaign, could not be loaded: a class of theirs
  has moved in that version. All of them load now.
- Lists in mods made for 227k came in empty. In one level it rained chess pieces because of that.
- Scripts that asked whether one text comes after another got the wrong answer.
- A script that writes without choosing a font no longer ends the game.

**Online play**
- You can join servers from **Game > Online Servers**, not only look at them. It works with servers of
  Unreal 227i and 227k: walking, dodging, shooting, dying and coming back, chat, passwords, and following
  the server from level to level.
- Levels and mods you do not have are fetched while joining, from the server or from its web space, also
  packed ones. They are checked and kept for the next time. If a server does not hand something out, the
  window lists what is missing.
- Another version of a mod than the one you installed is used for that server only.
- Saves, the shop, extra enemies, upgrades and the like stay out of servers, and guns and items are chosen
  by way of the server.

**Campaigns and mods**
- `more-mods.py` installs campaigns: Operation: Na Pali, Xidia Gold, Return to Na Pali: Ultimate Edition,
  The Illhaven Anthology, The Tower of Shrakith'a, The Triamid Ruins, Hexephet and 7 Bullets. They show up
  under New Game with their own rules.
- It recognizes mods you downloaded with the browser (Unreal Evolution, Wolf Coop, Project Gryphon, Lite
  Journey, Botpack227, One Tap Dodge, DZMapM and StixsworldHD's mutators), also inside of other archives.
- `--227k` makes a second game folder with OldUnreal's 227k patch, for the mods that need it.
- **Game Types**: rules that mods bring, such as those of Serpentine.
- **Creatures of the Mods**: every creature that mods bring, in one list, each with a switch.
- **Settings** inside of each mod: every switch and number it has, for AKcoop2 also whether creatures come
  out of boxes.
- **Creature Swaps**: puts other creatures in the place of ordinary ones.

**Playing**
- Dodge can be put on a button, in the direction of the stick.
- **Come back with your guns**, off at first.
- Shop prices follow what a gun really does. About 300 guns of mods were fired at a target for that; others
  are watched while you use them. **Overpowered guns of mods** can be tamed.
- Messages in the game and the weapon wheel use Unreal's own letters.

**Repairs**
- 227k builds up to 227k_15 load and play: things that are made after another thing, choices inside of
  expressions, and lists were stored in a way that was not known.
- Text searches of 227 ignored where to start.
- Levels with empty doors, two actors of the same rules, translations of unusual variables and compressed
  textures of Tournament no longer stop a level from loading. A rare crash in the table of names is gone.

## 1.0.32 (30 December 2026)
- Doors, lifts and crushers push what is in their way, and triggers are touched once instead of twice.
  Doors that open on one touch and close on the next work.
- **Look inside** a mod: every gun, item and creature with a turning model, what it does, and a way to try it.
- A page of its own after dying, the whole menu bar in the game, and a way back to the title.

## 1.0.31 (29 December 2026)
- Much faster: drawing sets only what changed, meshes are lit while they are drawn, one unused picture
  is no longer filled, and shadows are rasterized row by row.
- Saves, settings and the log are written while the game goes on.
- The frame rate display shows where the time goes, and says when the app is not set to **Game**.
- Boots, amplifiers and invisibility end when they are used up, and no longer stay in saved games.

## 1.0.30 (29 December 2026)
- **Online Servers**: who is playing Unreal right now, and where, with a list of servers to keep.
- **Shots go to the crosshair**, as a choice.

## 1.0.29 (29 December 2026)
- Shadows with the shape of who throws them, from every lamp near by, on walls too.
- Light that bounces on and carries colors along, explosions as well.
- Floors that mirror the room.
- What happens after dying is a choice: come back, load the newest save, or ask.

## 1.0.28 (29 December 2026)
- Elites with traits, and named bosses with a large bar.
- Upgrades for the guns you carry, in the shop.
- A camera behind the player, buttons that can be set freely, and Player Setup.

## 1.0.27 (29 December 2026)
- An inventory page with models, a console with an explained list of commands, sets of mods, and several
  looks for the menus.

## 1.0.26 (29 December 2026)
- Keys, upgrades and experience survive coming back after dying.
- Campaigns with a balance of their own, such as Unreal Nightmare, are kept as designed if you want.
- Mutators that get in each other's way are pointed out.
- Repairs: lifts whose trigger you start in, and the displays on guns.

## 1.0.25 (29 December 2026)
- Scripts that call each other very deeply no longer end the game.
- 227's typefaces are read in all their forms.

## 1.0.24 (29 December 2026)
- The app opens straight into Unreal's own menu.
- Coming back in the same level after dying, as in co-op.
- **Mods**: a list with descriptions and switches, beside the mutators.
- More characters to play: Skaarj, Krall, Mercenaries, Brutes and the marine of Return to Na Pali.
- A set of effects that looks like Unreal 227 on a PC, and menus in Unreal's style.
- Saving takes a fraction of the time.

## 1.0.23 (29 December 2026)
- Campaigns are found by following their levels, and picked under New Game.
- 227's particle effects and weather.
- The GemDagger's shop became a window with departments and turning models.
- Smoother walking over steps, sills and slopes.

## 1.0.22 (29 December 2026)
- Things that one version of the game has and another lacks no longer end the game, and a creature that
  goes wrong skips its turn.

## 1.0.21 (29 December 2026)
- Unreal Gold with OldUnreal's **227i** patch. 227j and 227k as an experiment.

## 1.0.19 and 1.0.20 (29 December 2026)
- **Rates**: how many extra enemies, exchanges and drops there are, and how much comes from mods, from the
  packs of this version and from Unreal itself.
- Choose who you are and what you wear.
- Items fall to the floor, and no longer follow the player.
- The guard of the Aura pack, which took loaded games for cheating, is replaced by a harmless dagger.

## 1.0.17 and 1.0.18 (28 December 2026)
- Two packs made for this version: **RiftPack** with six guns and six creatures, and **HomagePack** with six
  guns that bow to other shooters of the time.
- The weapon wheel, a clean display, help with aiming, and settings for the stick.
- Haze that glows where lamps shine, and moving skies.

## 1.0.16 (28 December 2026)
- Menus laid out like Unreal Gold's own.
- The GemDagger as an item you carry, frags as money, autosaves, smarter enemies, more enemies, and enemies
  that drop things.
- Resolution that adapts itself, soft edges of explosions and smoke, and better water.

## 1.0.14 and 1.0.15 (28 December 2026)
- Pages of settings for graphics, effects, controls, the game and sound.
- Drawing with more pixels than the screen has, smoother edges, sharper textures in the distance, soft
  corners, glow, beams of light, relief from lamps, and marks that stay.
- Names and health above creatures.
- HD textures, and `hd-textures.py` that converts packs made for 227.

## 1.0.13 (28 December 2026)
- Soft lighting: the light of every level is traced again while you play.

## 1.0.12 (28 December 2026)
- Guns bought in the shop arrive as they are, also with weapon mutators, and a broken script of a mod stops
  that script instead of the game.

## 1.0.10 and 1.0.11 (28 December 2026)
- Shadows under characters and items, and light that no longer goes through walls.

## 1.0.7 to 1.0.9 (28 December 2026)
- Mutators in every level, creatures of mods placed near the level's own, and a shop with categories.
- Repairs for models that were missing after a level change, and for enemies that did not notice anybody.

## 1.0.3 to 1.0.6 (28 December 2026)
- Setup screens drawn like a game, with progress and speed, a mutator page and a main menu.

## 1.0.1 and 1.0.2 (28 December 2026)
- The game folder can come from an FTP server at home, over several connections, and is kept on the console.
  A USB drive still works.
- A first shop, with points for kills.
