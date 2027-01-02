# Surreal X, extended: Unreal Gold on Xbox Series X|S

**Play Unreal Gold (Unreal and Return to Na Pali) on an Xbox Series X or Series S in Developer Mode**, with
co-op style single player, mods, modern lighting and online play. An unofficial, extended version of the
Surreal X port.

**[Download the latest release](https://github.com/tmsrh99-netizen/Surreal-x-fix/releases/latest)** ·
[Install it](#install-it) · [Report a bug](#found-a-bug)

This repository holds a patch for [Surreal X](https://github.com/Rockso85/Surreal-X), the Xbox port of
[Surreal Engine](https://github.com/dpjudas/SurrealEngine), and the workflow that builds the app from both.
Download the finished app from the releases, or [build it yourself](#build-it-yourself) with one click. Unreal
Gold is not included. You need your own copy.

What changed from version to version is in the [changelog](CHANGELOG.md), and
everything that is different from Surreal X is [listed below](#everything-that-is-different-from-surreal-x-100).

## What it does

| | |
| --- | --- |
| **The game** | Unreal and Return to Na Pali, from Unreal Gold 226b or with OldUnreal's 227i patch. 227j and 227k work as an experiment. |
| **Campaigns** | Finds the campaigns in the game folder and lists them under New Game, each with its own rules. |
| **Online** | Lists the servers that are running and joins those with Unreal 227. Host a co-op game or a match yourself, for other consoles and PCs. Levels and mods that are missing are fetched while joining. |
| **Co-op style** | The GemDagger opens a shop, kills are money, and you come back in the same level after dying. |
| **More to fight** | Extra enemies, exchanged enemies and guns, drops, elites and bosses, each with a slider for how much and from where. |
| **Mods** | A page for all of them. Look inside, try things, and switch off any creature, gun, setting or whole mod. |
| **Looks** | Soft lighting traced while you play, shadows from every lamp, haze, water, mirrors, HD textures. |
| **Controls** | Buttons you can set freely, a weapon wheel, a dodge button, help with aiming, a camera behind you. |

Everything that is not in the original game can be switched off. The preset **Original
227** under **Options > Graphics** looks like Unreal 227 on a PC, without anything added.

## Everything that is different from Surreal X 1.0.0

This is the whole list, sorted by what it is about. The base is the first public Surreal X, commit `c9cdad4`.
When each part came is in the [changelog](CHANGELOG.md).

### Starting up and files
- Opens straight into Unreal's own menu, with setup screens that show progress and speed.
- The game can come from an FTP server at home and stays on the console. USB still works.
- Several game folders to choose from, and **Get New Files** for what was added on the computer.
- A page after a crash that says where to go on, and a way to send the log.

### Versions of the game
- Unreal Gold with OldUnreal's 227i patch, beside 226b. 227j and 227k load and play as an experiment.
- From 227: particles and weather, static meshes, projectors, models with bones, water that makes waves, volumes,
  lens flares and glows, sunlight, scripted textures and screens, its typefaces, and its functions for mods.
- From 227k: boxes and barrels that fall and can be pushed, carried and thrown, vehicles, ropes, land with painted
  textures, swaying grass, and limbs, feet and heads that find their own way.
- What one version has and another lacks no longer ends the game.
- Campaigns that were made for Unreal Tournament and brought to 227 run as well.

### Speed and memory
- Drawing sets only what changed, and lighting and shadows are worked out on several cores.
- The resolution adapts itself, or stays where you put it. A display shows frame rate and where the time goes.
- Levels give their memory back, HD textures get smaller when it runs short, and saves and logs are written while
  the game goes on.

### Looks, each with a switch
- Soft lighting that is traced again while you play, with light that bounces on and carries colors.
- Shadows with the right shape from every lamp near by, also under characters and things.
- Haze that glows, beams of light, glow, soft corners, relief, better water, moving skies, floors that mirror.
- More pixels than the screen has, smoother edges, sharper textures in the distance, HD textures.
- Presets, one of them as Unreal 227 looks on a PC.

### Menus
- Laid out like Unreal Gold's own, in several of its looks, with explanations for every setting.
- A console that shows everything as it comes in, with an explained list of commands and what can follow them.
- Unreal's own menus, and the windows that mods and servers open, with a pointer on the left stick.
- An inventory page, a page after dying, Player Setup with characters, skins and team, save slots and autosaves.

### Controls
- Every button can be set. Weapon wheel or a row of guns, dodge button, adjustable sticks.
- Help with aiming, more of it for small creatures, and shots that go to the crosshair, as choices.
- A camera behind the player, with distance and side.
- A number pad for doors that ask for a security code.

### Playing
- Come back in the same level after dying, as in co-op, or load the last save, or ask.
- The GemDagger's shop: supplies, guns, upgrades, with frags from kills as money and prices that follow what a gun
  can do.
- Extra enemies, elites with traits, named bosses, exchanged creatures and guns, and drops, each with a slider.
- Smarter creatures that notice, chase and find a way around, and creatures that no longer hang.
- Nali who open the way come back when they are killed, if you want.
- Names and health above creatures.
- Two packs made for this version: RiftPack, six guns and six creatures, and HomagePack, six guns.

### Campaigns and mods
- Campaigns, mods, mutators, game types and player models in the folder are found without any list. Campaigns get
  their own rules.
- Everything can be switched: a mod, one gun or creature of it, a mutator, and the settings that mods have.
- Look inside a mod, with turning models, and try what is in it.
- Descriptions for guns, creatures, items and mutators, from their own texts, from their scripts, or written here.
- **Get Mods** finds mods on the web and installs them, with what they need.
- Sets of mods, creature swaps, and taming for guns that are far too strong.
- Mutators work as in the real game, and those that get in each other's way are pointed out.

### Online
- A list of running servers, with players and ping, and joining those with Unreal 227.
- What you do not have is fetched while joining, and mods on servers are understood.
- Servers with a GemDagger: their goods show up in the shop and are bought there.
- The mode of a server, run from its own files, alone or hosted.
- A chat page with answers to choose from.
- Host co-op or matches for other consoles and PCs, at home or over the internet.

### Repairs to the game itself
- Doors, lifts and triggers behave as in the original, and walking over steps, sills and slopes is smooth.
- Boots, amplifiers and other things that run out do so, music goes on, and sounds are heard where they should be.
- Broken scripts stop themselves and not the game. Many more functions of the script language work.

### For the computer
- `more-mods.py` and `hd-textures.py`, explained below.
- A workflow that builds the app from the source and this patch.

## Install it

1. Get the zip file from the [latest release](https://github.com/tmsrh99-netizen/Surreal-x-fix/releases/latest) and
   unpack it on a computer. Put the Xbox into Developer Mode and turn on Device Portal in Dev Home.
2. In Device Portal, install the certificate `SurrealUWPDev.cer`. Every build has a new one.
3. Add `SurrealX.msix`, with the VCLibs package as its dependency.
4. In Dev Home, set the app's type to **Game**. As an app it gets far less of the console.
5. Start it and choose where the game is:
   - **USB**: a drive formatted NTFS with the game in a folder named `Unreal`.
   - **FTP**: the address of an FTP server at home. The game is copied to the console once, and
     **Game > Get New Files** fetches what was added since.

Later versions go over the older one. Settings and saves stay.

## Build it yourself

1. Fork this repository, or use your own copy of it.
2. Open **Actions > Build Surreal X (FTP) > Run workflow**.
3. When it is done, download **SurrealX-FTP** at the bottom of the run and unpack it. It has the app
   (`SurrealX.msix`), a certificate and a package the app depends on.

The workflow takes the source of Surreal X at a fixed commit, applies `surreal-x-ftp.patch`, and compiles it.

## Scripts for the computer

They need Python 3, and `sudo apt install p7zip-full unar` for some archives.

### `scripts/more-mods.py`

Adds mods and campaigns to the game folder. It downloads them from
[Unreal Archive](https://unrealarchive.org) and
[unreal-portmaster](https://github.com/newmca/unreal-portmaster), checks them, and never replaces a file of
the game.

```
python3 more-mods.py                               shows the list
python3 more-mods.py <game folder>                 installs the recommended creatures and guns
python3 more-mods.py <game folder> campaigns       installs all campaigns, about 1.3 GB
python3 more-mods.py <game folder> onp doom        installs only these
python3 more-mods.py <game folder> ~/Downloads     installs mods you downloaded with the browser
python3 more-mods.py <game folder> --227k          makes a second game folder with the 227k patch
python3 more-mods.py <game folder> --fonts         gets the fonts that Unreal Tournament campaigns need
python3 more-mods.py <game folder> --remove doom   takes one out again
```

Some mods can only be downloaded by a person. Get them with the browser and point the script at the folder:

| Mod | Needs |
| --- | --- |
| [Unreal Evolution](https://www.moddb.com/addons/unrealevolution227j-k) | the 227k folder |
| [Wolf Coop](https://www.moddb.com/mods/wolf-coop) | the 227k folder |
| [Project Gryphon](https://www.moddb.com/mods/project-gryphon) | the 227k folder |
| [Unreal: Lite Journey](https://www.moddb.com/downloads/unreal-lite-journey-2-0) | |
| [Botpack227](https://www.moddb.com/mods/botpack227) | 7 Bullets needs this one |

### `scripts/hd-textures.py`

Turns an HD texture pack made for Unreal 227 (`.utx` files, or loose `.dds` files) into pictures that this
build reads. The game's own files are only read. `--remove` takes the pictures away again.

```
python3 hd-textures.py                             looks for the game and the pack, and asks first
python3 hd-textures.py <pack> <game folder>
python3 hd-textures.py --size 1024                 keeps pictures up to that size
```

## Controls

| Button | Does |
| --- | --- |
| Left stick, right stick | Move, look |
| A, B | Jump, crouch |
| X or right trigger, left trigger | Fire, alternate fire |
| LB, RB | Previous and next gun. Hold LB for the weapon wheel |
| D-pad left and right, Y | Choose an item, use it |
| D-pad up | Shop |
| View | Translator |
| Menu | The game's menu |

**Options > Customize Controls** changes them.

## Playing online

**Game > Online Servers** shows who is playing. A joins, X keeps a server in a list of your own, and servers
can be typed in by address. A server decides what may be used on it, so our own shop, saves and extra
enemies rest while you are there. If the server hands out GemDaggers, carry one: the shop button then shows what
that server sells, for the frags you have there. Such servers know you by a password, which this build makes up
once and keeps. If a server does not hand out one of its files, the window names it, and you can
put it into the game folder yourself.

Joining was tested with dedicated servers of Unreal 227i and 227k. Servers of older versions are listed but
cannot be joined.

**View** on a server takes over its mode: its files come to you, and its own game runs on your console, alone or for
guests. Later it is under **Mods > Server Modes**. Settings that a server does not tell stay as the mod has them.

## Getting mods on the console

**Mods > Get Mods** opens pages of the web as lists. Gold lines are files: A fetches one, unpacks it and puts every part in
its place, without ever replacing what is there. If something is missing, X looks for it. To add a page or a file of
your own, type its address there, or put a line like `My page=https://example.com/mods/` into
`System/mod-sources.txt`. Some sites, ModDB among them, only let in real browsers, and .rar archives cannot be opened.

## Hosting a game

**Game > Host a Game**: choose a level, the rules (co-op, deathmatch, team games, or rules that a mod
brings), the difficulty, how many may play and, if you like, a password. You play along on the same console.
It needs a game folder with Unreal 227.

- **In the same house**, the others find it under **Online Servers > At home**, or type in the address that
  the page shows.
- **Over the internet**, your router has to pass the UDP ports **7777** and **7778** on to the console, and
  the others type in your router's address. The game does not appear on the public lists.
- PCs can join too, with the same version of 227: `open 192.168.1.20:7777` in the console of the game.
- Everyone needs the mods that you have switched on. Those that may be handed out come from you while
  joining, which takes a while for big ones. Switch off what you do not need.
- In co-op, everyone goes to the next level together and keeps what he carries.
- The game does not stop for menus, and it cannot be saved, while it is open to others.
- **Your Online Game** in the same menu shows who is there, sends someone away, takes everyone to another
  level, or closes the door.

Tested were two copies of this build, and the 227k client for Linux on a host of this build. All of that ran
on a PC; it has not been tried between real consoles yet.

## Good to know

- 227j and 227k change from build to build. Keep a folder with 226b or 227i as well.
- Mods are as good as their makers left them. If one misbehaves, switch it off under **Mods**.
- Missing on purpose: the level editor, web administration, recording demos, and the anti-cheat of 227.
- Not there yet, all of it only in the experimental 227j and 227k: bodies that go limp, plants scattered over
  land, levels inside levels, and the database for mods.

## Found a bug?

Write to **[theaverageshazbot@gmail.com](mailto:theaverageshazbot@gmail.com)** or open an
[issue](https://github.com/tmsrh99-netizen/Surreal-x-fix/issues). Please say which version you have, which level
you were in, whether it also happens with the mods switched off, and add the log or a picture if you can.

## Credits and licence

- 7-Zip's decoder by Igor Pavlov, which is in the public domain.
- [Surreal Engine](https://github.com/dpjudas/SurrealEngine) by Magnus Norddahl, Lupert Everett and contributors
- [Surreal X](https://github.com/Rockso85/Surreal-X) by Rockso85, the port to the Xbox
- [OldUnreal](https://www.oldunreal.com), who keep Unreal alive with their patches
- The makers of the mods, whose names are in their own files

The additions are under the zlib licence of Surreal X. The engine and the libraries keep their own; see
`LICENSE` and `THIRD-PARTY.md` in the source.

The patch was written with an AI assistant. Surreal Engine does not accept such code, so please do not send
any of it there.

This is a fan project. Unreal is a trademark of Epic Games, who have nothing to do with it.
