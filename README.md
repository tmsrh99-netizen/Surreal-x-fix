# Surreal X, extended

**Unreal Gold on an Xbox Series X|S in Developer Mode**, with co-op style single player, mods, modern
lighting and online play.

This repository holds a patch for [Surreal X](https://github.com/Rockso85/Surreal-X), the Xbox port of
[Surreal Engine](https://github.com/dpjudas/SurrealEngine), and the workflow that builds the app from both.
There are no ready-made downloads here: you build the app with one click and install it yourself. Unreal
Gold is not included. You need your own copy.

What changed from version to version is in the [changelog](CHANGELOG.md).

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

## Build it

1. Fork this repository, or use your own copy of it.
2. Open **Actions > Build Surreal X (FTP) > Run workflow**.
3. When it is done, download **SurrealX-FTP** at the bottom of the run and unpack it. It has the app
   (`SurrealX.msix`), a certificate and a package the app depends on.

The workflow takes the source of Surreal X at a fixed commit, applies `surreal-x-ftp.patch`, and compiles it.

## Install it

1. Put the Xbox into Developer Mode and turn on Device Portal in Dev Home.
2. In Device Portal, install the certificate `SurrealUWPDev.cer`. Every build has a new one.
3. Add `SurrealX.msix`, with the VCLibs package as its dependency.
4. In Dev Home, set the app's type to **Game**. As an app it gets far less of the console.
5. Start it and choose where the game is:
   - **USB**: a drive formatted NTFS with the game in a folder named `Unreal`.
   - **FTP**: the address of an FTP server at home. The game is copied to the console once, and
     **Game > Get New Files** fetches what was added since.

Later versions go over the older one. Settings and saves stay.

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
can be typed in by address. A server decides what may be used on it, so the shop, saves and extra enemies
rest while you are there. If a server does not hand out one of its files, the window names it, and you can
put it into the game folder yourself.

Joining was tested with dedicated servers of Unreal 227i and 227k. Servers of older versions are listed but
cannot be joined.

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
- Not there yet, all of it only in the experimental 227j and 227k: terrain, vehicles and ragdolls, grass, ropes
  and cloth, physics of solid objects, and levels inside levels.

## Credits and licence

- [Surreal Engine](https://github.com/dpjudas/SurrealEngine) by Magnus Norddahl, Lupert Everett and contributors
- [Surreal X](https://github.com/Rockso85/Surreal-X) by Rockso85, the port to the Xbox
- [OldUnreal](https://www.oldunreal.com), who keep Unreal alive with their patches
- The makers of the mods, whose names are in their own files

The additions are under the zlib licence of Surreal X. The engine and the libraries keep their own; see
`LICENSE` and `THIRD-PARTY.md` in the source.

The patch was written with an AI assistant. Surreal Engine does not accept such code, so please do not send
any of it there.

This is a fan project. Unreal is a trademark of Epic Games, who have nothing to do with it.
