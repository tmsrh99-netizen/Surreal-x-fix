#!/usr/bin/env python3
"""Adds mods and campaigns to Unreal Gold for Surreal X.

    python3 more-mods.py                                  shows the list
    python3 more-mods.py ~/xbox-games/unreal              installs the recommended monsters and guns
    python3 more-mods.py ~/xbox-games/unreal campaigns    installs all the campaigns (about 1.3 GB)
    python3 more-mods.py ~/xbox-games/unreal onp doom     installs only these
    python3 more-mods.py ~/xbox-games/unreal ~/Downloads  installs the mods you downloaded by hand
    python3 more-mods.py ~/xbox-games/unreal mod.zip      installs one of them
    python3 more-mods.py ~/xbox-games/unreal --227k       makes a second game folder next to this one,
                                                          with the 227k patch that some mods need
    python3 more-mods.py ~/xbox-games/unreal --fonts      gets the fonts of Unreal Tournament's display,
                                                          for campaigns that were made for it
    python3 more-mods.py ~/xbox-games/unreal --remove doom    takes one out again ("all" for all)

Run it on the computer with the FTP folder, then use "Get new files from server" on the Xbox.
Files the game already has are never replaced. Mods made for another Unreal than the one in the
folder are left out; --force installs them anyway. What it downloads is checked. Monsters and guns
come from unrealarchive.org, campaigns from there and from github.com/newmca/unreal-portmaster.
"""
import hashlib, json, os, re, shutil, struct, subprocess, sys, tarfile, tempfile, urllib.parse, urllib.request, zipfile

# key, kind, shelf in the shop, recommended, about, year, size, SHA-1, file, addresses
MODS = [
    ('doom', 'monsters', 'Doom', True, "Doom 2's monsters", '2006', 1727658, '9e9dec8094d4bbb37069bfba31dabfac8049bb25', 'DoomPawns.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/D/9/e/9dec80/DoomPawns.7z',)),
    ('quake', 'both', 'Quake', True, "Quake 1's monsters, nailgun and shotgun", '2019', 928339, '6a313b4b10d481261b1c13aaa9ce40f746d28c25', 'QuakeMpak.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/Q/6/a/313b4b/QuakeMpak.7z',)),
    ('jurassic', 'monsters', 'Jurassic', True, 'dinosaurs', '2005', 6445402, 'ed94f48b4837e5f6488d67efca41e1124673f935', 'jurassicv1.0.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/Mutators/M/e/d/94f48b/jurassicv1.0.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/Mutators/M/e/d/94f48b/jurassicv1.0.zip', 'https://unrealarchiveusa.blob.core.windows.net/files/Unreal/Mutators/M/e/d/94f48b/jurassicv1.0.zip')),
    ('marines', 'monsters', 'Marines', True, 'four kinds of space marines that hunt you, 16 variations', '2008', 4778582, 'bffc94ecab033a2bebfe501514a485f2330c7477', 'UMSSpaceMarine108.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/S/b/f/fc94ec/UMSSpaceMarine108.7z',)),
    ('zombi2', 'monsters', 'Zombies', True, 'more zombies, by the maker of the Zombi mod you have', '2008', 123848, 'b49eba56075b0a75c79d2eb50579ba35df9c5e2f', 'Zombi2.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/Z/b/4/9eba56/Zombi2.7z',)),
    ('psych', 'both', 'Psychedelic', True, 'psychedelic enemies, with guns and items', '2007', 80448, '10c4601d41473fba212c038cfffb4359ecc573a5', 'Psych.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/P/1/0/c4601d/Psych.7z',)),
    ('uber3', 'monsters', 'Uber', True, 'new enemies', '2006', 391285, '6c671a1eb4b1ef290dc91e241da8a7dd7ba9f7f7', 'uber3.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/U/6/c/671a1e/uber3.7z',)),
    ('uber4', 'both', 'Uber 4', True, 'guns, items and a few enemies', '2006', 613102, '7e56af4a8a6adc428cb5ce126eb1ea55dc920b6a', 'uber4.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/U/7/e/56af4a/uber4.7z',)),
    ('hunters', 'monsters', 'Hunters', True, 'hunter versions of titans, queens, brutes, mantas and others', '2004', 2976, '1cb7ef1223ac5409753051adcdc28615bd05f238', 'Hunters.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/H/1/c/b7ef12/Hunters.7z',)),
    ('living3', 'monsters', 'Living', True, 'household objects that come alive and chase you', '2008', 29970, '86a914025dad0ba67f117b357ef2691f9dd1e038', 'Living3.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/L/8/6/a91402/Living3.7z',)),
    ('jojje', 'both', 'Jojje', True, 'five creatures and a stinger-automag', '2003', 35527, 'daa44b11e758b2b1bf3873067a5cc78f675995bc', 'Jojjemod.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/J/d/a/a44b11/Jojjemod.7z',)),
    ('krall', 'monsters', 'Krall', True, 'a Krall that throws lightning', '2006', 97604, 'fb9c2b39c769c2dd57f622cec172e1e83d391fb3', 'ElectricKrall.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/E/f/b/9c2b39/ElectricKrall.7z',)),
    ('asgard2', 'monsters', 'Asgard', True, 'extra creatures; some are heavy on the console', '2002', 21294, '164c7bfd9e260ef7fa8e723716419cdcc52b8606', 'asgardMP2.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/A/1/6/4c7bfd/asgardMP2.7z',)),
    ('celled', 'both', 'Celled', True, 'part 1 of the big mod by Exiled, who ran a coop server', '2004', 54906, 'feaf4333f499dcef9f843659983bc375223bc2c5', 'Celled.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/C/f/e/af4333/Celled.7z',)),
    ('celled2', 'both', 'Celled 2', True, 'part 2 of the big mod by Exiled, who ran a coop server', '2005', 37734, '43ff4eb082a0b3e1243f9a60da55d85f45eb1fbc', 'Celled2.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/C/4/3/ff4eb0/Celled2.7z',)),
    ('celled3', 'both', 'Celled 3', True, 'part 3 of the big mod by Exiled, who ran a coop server', '2005', 62975, '78b9cea219cc2fd0cb6ea10e50981c95687d5c85', 'Celled3.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/C/7/8/b9cea2/Celled3.7z',)),
    ('amethyst', 'both', 'Amethyst', True, 'what Exiled made before Celled: guns, items, monsters', '2004', 71144, '74c861ca30281db042808fc67678077b55f6ae49', 'Am.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/A/7/4/c861ca/Am.zip',)),
    ('agepack', 'guns', 'AgePack', True, 'guns and items by the maker of Zombi', '2006', 51077, 'fe7826037bc16a9f7b7df8d9e575b015210cd98d', 'AgePack3.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/A/f/e/782603/AgePack3.7z',)),
    ('pwnpack', 'guns', 'PwnPack', True, 'a few guns by the maker of StingPack', '2008', 238916, 'e8435935863fb1be6776ef24ff9f7982c6548657', 'PwnPack.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/P/e/8/435935/PwnPack.7z',)),
    ('sonic', 'guns', 'Sonic', True, 'a golden quad shotgun', '2007', 112390, 'da35721c0856306a578c0bbf1a3d4904ca8625fa', 'SonicShotgun.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/S/d/a/35721c/SonicShotgun.7z',)),
    ('multistinger', 'guns', 'Multistinger', True, 'a stinger that fires every colour of dispersion shot', '2006', 4152, 'b82104ba12df2ffe0492b006ade1cf0cf194697e', 'MultiStinger.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/M/b/8/2104ba/MultiStinger.7z',)),
    ('cookie', 'guns', 'Cookies', True, 'a gun that fires cookies', '2005', 15352, '6766a25cedc124f6127e02fe962bccc70dac383b', 'CookieCannon.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/C/6/7/66a25c/CookieCannon.7z',)),
    ('r5', 'guns', 'R5', True, 'a heavy infantry gun from 1999', '1999', 212843, '4c3059f9e5317c92b9a086a90aab5e15de07e3fa', 'dspcc5b.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/D/4/c/3059f9/dspcc5b.7z',)),
    ('nbspecials', 'guns', 'NB Specials', False, 'knives and turret guns', '2003', 274976, 'fcbd2a88a3186a8c062ca9e8f7885fb8fb065633', 'nbspecials2.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/N/f/c/bd2a88/nbspecials2.zip',)),
    ('headshot', 'guns', 'Headshot', False, 'guns, items and admin tools', '2003', 94119, '71009b7091b4d0f49e1ee90d93cfe27c43976fbb', 'Headshot-Mod.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/Mutators/H/7/1/009b70/Headshot-Mod.zip',)),
    ('yeen', 'monsters', 'Yeen', False, 'two altered Skaarj queens', '2006', 3265, 'b0a0546ebed220e1dca5d9c10ba60a7eeea22e19', 'Yeen.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/Y/b/0/a0546e/Yeen.7z',)),
    ('gott', 'both', 'Gott', False, 'a very large mixed pack, 12 MB, unfinished', '2007', 12322726, '3d7c1c58800109bfb6358c974acccd35a08ff8b1', 'Gott.7z', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/G/3/d/7c1c58/Gott.7z',)),
    ('m4', 'guns', 'M4', False, 'M4 rifle', '2006', 289147, 'c3d32265c76ebc2ec1a20a7f0de5ff140087709d', 'M4rifle.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/M/c/3/d32265/M4rifle.zip',)),
    ('uzi', 'guns', 'Uzi', False, 'Uzi', '2005', 521295, '327ad70dace23480d6b4fb388f0cdbb70875acf6', 'uzi.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/U/3/2/7ad70d/uzi.zip',)),
    ('shrinker', 'guns', 'Shrinker', False, 'a gun that shrinks things', '2005', 331877, 'd872c24847fdf525ce8b4674385cb8d1b38ee956', 'ShrinkerGun.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/Mutators/S/d/8/72c248/ShrinkerGun.zip',)),
    ('crusher', 'maps', 'Crusher', False, 'coop map that uses the Doom monsters and AuraArmy1', '2012', 10650970, 'f7ae3697ab08761e4145c24435b71fc6f5687ba4', 'BBGCrusherSP.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/B/f/7/ae3697/BBGCrusherSP.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/B/f/7/ae3697/BBGCrusherSP.zip', 'https://unrealarchiveusa.blob.core.windows.net/files/Unreal/MapPacks/B/f/7/ae3697/BBGCrusherSP.zip')),
    ('tentacle', 'maps', 'Tentacle', False, 'seven coop maps with Spinner and Predator', '2004', 5162734, '720e17e563d24c1be479d0f766e19bb9467bca49', 'thmaps1a.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/T/7/2/0e17e5/thmaps1a.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/T/7/2/0e17e5/thmaps1a.zip')),
    ('thekeep', 'maps', 'The Keep', False, 'five coop maps from the AKcoop days', '2003', 4548904, '60c0b39a469c75e1bc5ddd42554ffa9b51c8022e', 'TheKeep.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/T/6/0/c0b39a/TheKeep.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/T/6/0/c0b39a/TheKeep.zip', 'https://unrealarchiveusa.blob.core.windows.net/files/Unreal/MapPacks/T/6/0/c0b39a/TheKeep.zip')),
    ('serpentine', 'rules', 'Serpentine', False, 'real-world firearms, with rules of their own', '1999', 2094042, '1c2c210ca07a7e7a7131717da9e58ac470ab8ffd', 'Serpentine.zip', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/gametypes/Unreal/serpentine/Serpentine.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/gametypes/Unreal/serpentine/Serpentine.zip')),
]

# Campaigns: key, name, about, archives (file, size, SHA-1, addresses, what to take from it or None for
# everything, what to leave), and whether files of the port below go with them.
CAMPAIGNS = [
    ('onp', 'Operation: Na Pali', 'the big campaign for Unreal Tournament, 2002', (), None),
    ('xidia', 'Xidia Gold', 'both halves, and Na Pali Haven, 2002', (), None),
    ('rtnpuer', 'Return to Na Pali: Ultimate Edition', '27 levels, with those that were cut from Unreal', (), None),
    ('illhaven', 'The Illhaven Anthology', '16 levels by Kew, 2012',
        (('Illhaven_2012final.zip', 24054687, '61bf146d766e3afb7a2e5d09dda5add4bf9e7e9a', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/I/6/1/bf146d/Illhaven_2012final.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/I/6/1/bf146d/Illhaven_2012final.zip'), None),), None),
    ('shrakitha', "The Tower of Shrakith'a", '4 levels, 1999',
        (('shrakitha.rar', 6044183, 'ca0fbcbd092259a85050e0d7ffc8160673279078', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/S/c/a/0fbcbd/shrakitha.rar', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/S/c/a/0fbcbd/shrakitha.rar'), None),), None),
    ('triamid', 'The Triamid Ruins', 'one enormous level and its opening and ending, 2013',
        (('tridigv4.zip', 10366412, 'bdb21fccdf67da1b379b3ed6d5dfdf348bb29e82', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/T/b/d/b21fcc/tridigv4.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/T/b/d/b21fcc/tridigv4.zip'), None),), None),
    ('hexephet', 'Hexephet', '2 levels, 1999',
        (('hexephet.zip', 4251066, 'ae9f1776b9475db85c1b1f8e30a3202536a0f4b1', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal/MapPacks/H/a/e/9f1776/hexephet.zip', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal/MapPacks/H/a/e/9f1776/hexephet.zip'), None),), None),
    ('sevenbullets', '7 Bullets', '14 levels by the makers of Xidia, 2004',
        (('sevenbullets-121-full.rar', 120334317, '71672bf8ce3faeff5151c026ff636ca10c2d077a', ('https://unreal-archive-files-eu.s3.de.io.cloud.ovh.net/Unreal%20Tournament/MapPacks/S/7/1/672bf8/sevenbullets-121-full.rar', 'https://unreal-archive-files-na.s3.ca-east-tor.io.cloud.ovh.net/Unreal%20Tournament/MapPacks/S/7/1/672bf8/sevenbullets-121-full.rar'),
          r'^(?!entry\.|dm-).*\.(unr|utx|uax|umx)$|^(sbva|uaplantgen|skattackjet|tehgrars)\.u$'),),
        ('sevenb', 'Its script for 227 comes with Botpack227: download that from https://www.moddb.com/mods/botpack227 and run me with the folder it is in')),
]

# Mods that a program cannot download, because their sites want a person to click. Download them with
# the browser; then this finds them by what is inside: key, name, page, a package that gives it away.
BY_HAND = [
    ('botpack227', 'Botpack227', 'the rules of Unreal Tournament for 227. 7 Bullets needs it', 'https://www.moddb.com/mods/botpack227', r'botpack227_base\.u$', 'campaign'),
    ('litejourney', 'Unreal: Lite Journey', 'Unreal cut short, as a campaign of its own', 'https://www.moddb.com/downloads/unreal-lite-journey-2-0', r'lj-.*\.unr$', 'campaign'),
    ('evolution', 'Unreal Evolution', 'the version for 227j and 227k, which replaces nothing. Needs 227k', 'https://www.moddb.com/addons/unrealevolution227j-k', r'(unreal)?evo(lution)?[^/]*\.u$', 'rules'),
    ('wolfcoop', 'Wolf Coop', 'a co-op mode that works alone too. Needs 227k', 'https://www.moddb.com/mods/wolf-coop', r'wolf[^/]*\.u$', 'rules'),
    ('gryphon', 'Project Gryphon', 'tactics and role playing. Needs 227k', 'https://www.moddb.com/mods/project-gryphon', r'[^/]*gryphon[^/]*\.u$', 'rules'),
    ('stixsworld', "StixsworldHD's Unreal Experience!", 'a set of mutators, one of them with levels and skills', 'https://www.moddb.com/games/unreal/mods', r'godlikerpg\.u$', 'rules'),
    ('onetapdodge', 'One Tap Dodge', 'not needed on the Xbox: Customize Controls has a Dodge button', 'https://www.nexusmods.com/unrealgold/mods/top', r'(one|1)tap[^/]*\.u$', 'rules'),
    ('dzmapm', 'DZMapM', 'repairs levels for co-op servers and replaces creatures and items', 'https://www.oldunreal.com/downloads/unreal/mods-for-unreal/', r'dzmapm[^/]*\.u$', 'rules'),
]

PORT = 'https://raw.githubusercontent.com/newmca/unreal-portmaster/2eaf395ae0600dc763ce78dbf05de8ec223670ad/unreal/gamedata/'
K_PATCH = ('OldUnreal-UnrealPatch227k-Linux.tar.bz2', 131414620, 'b04eba6d5c885c98bd9da8279840b15cd8fa06ed2b750235e7ad7aa26ef3f7a1',
    'https://github.com/OldUnreal/Unreal-testing/releases/download/v227k_15/OldUnreal-UnrealPatch227k-Linux.tar.bz2')
PORT_FILES = """\
Maps/NP01eVOLVE.unr|4415717|d22c8145de0ed14a216a7367b44ba71010225ab1|onp
Maps/NP02DavidM.unr|8361084|00c8d1d5bc753a309ffe760f6c5c46ed6f7de1b4|onp
Maps/NP03Atje.unr|3376231|36c265514f5275e0508b11355b12932461a3a7da|onp
Maps/NP04Hyperion.unr|6129904|1a8ae330e910f00ea3e4ba2d84ad8f4cb9b9029e|onp
Maps/NP05Heiko.unr|3088169|17cfca3d23da517adcd95590fc8023379a3729f1|onp
Maps/NP06Heiko.unr|6877155|29ecc00dd71442eb1d03b7507695a87f50b6d5ce|onp
Maps/NP07Hourences.unr|8504167|45adf79c14b7902c0a435a1b1571ad748a8cc7b2|onp
Maps/NP08Hourences.unr|10856296|4702348e9879d61018ccfcf84aaf7a1de51b12e0|onp
Maps/NP09Silver.unr|4556505|5151f15f2fd39e57097635ee3d6750610c95cde4|onp
Maps/NP10inter.unr|2090826|ee6dbd1957cd99bb2008fe5826a281c35021b69e|onp
Maps/NP10Tonnberry.unr|6678298|97cccd1d66142979fddf3357fce4b9d5f0cfe460|onp
Maps/NP11Tonnberry.unr|13162584|b9a37c245db6f82301b8f8f2e80cafb9498baac6|onp
Maps/NP12Tonnberry.unr|6924823|7c79277b3c2f6fd1bac5f1c56516b13c655bce80|onp
Maps/NP13DrPest.unr|13353891|01f6e02d2a3e6dd0a60b597cdd4ac5eb240a1ef8|onp
Maps/NP14MClaneDrPest.unr|11748989|eda502ad487e406dc70c42409c55e38ed6a91fee|onp
Maps/NP15Chico.unr|8992020|24d2679b945a5b749eeb7809dbcea5134f47bd3e|onp
Maps/NP16Chico.unr|5526756|c1556da9f9ed727408b643ed48702e51ad467281|onp
Maps/NP17Chico.unr|7116967|10f6ce86af5eac0fa08d15012581eb1ea8337c2a|onp
Maps/NP18Chico.unr|7408216|2225d9344d066130699418c0f42e4ec7cdbd5e3c|onp
Maps/NP19Part1Chico.unr|10165366|b227e5d37702119bf1ecf53a9439ca2371e01986|onp
Maps/NP19Part2Chico.unr|10350913|013fc8c4e8948e099ba2b134a64ffe4502354363|onp
Maps/NP19Part3ChicoHour.unr|14390327|68867827f2af19aacc12842c5c7f3196e1cf5e98|onp
Maps/NP20DavidM.unr|2741358|a41e9fa11205f1e35766bbb39f91cdee859c1aea|onp
Maps/NP21Atje.unr|3803185|4d2310634b98645bf7bca6bfdf6e05eeac31f733|onp
Maps/NP22DavidM.unr|4487679|b00132e75efe42fe36b02ceed17faf8dcae25e91|onp
Maps/NP23Kew.unr|5169542|0194f5b3b99bd8e791b85afdd64934244e1f32f3|onp
Maps/NP24MClane.unr|9793499|4a356454b65e301cd079661a82a61f9203de3c20|onp
Maps/NP25DavidM.unr|6536244|983b4b1849fae58f386788f7b106977092e8960c|onp
Maps/NP26DavidM.unr|2808061|8019fac6bc0fc975e3cb209f757dbac3968bb6a0|onp
Maps/NP26Inter.unr|1659896|acd59ef0dbaa91bdd036b54723d12a99e4565271|onp
Maps/NP27DavidM.unr|6050381|8a5f4b89f76d0773612774849255a6b605738754|onp
Maps/NP28DavidM.unr|4492925|d10c140d75b9f0d414617a4dabdbfccf8c72aba1|onp
Maps/NP29DavidM.unr|4761007|a1579729e2e844d3ea6702a7e8a75c8c848d73cf|onp
Maps/NP30DavidM.unr|1633246|f3ef1606be605b1ee4d4729818eb50dd49300b52|onp
Maps/NP31DavidM.unr|5370183|83b8f7646fe442281d5c934c75ee763f17371961|onp
Maps/NP32Strogg.unr|7687042|d32befced32c84f5a88d6d3f0dc1a5ccf37c428e|onp
Maps/NP33Atje.unr|8258491|bfa6838fc5dae39311b75853e0f00d7833f4a8a4|onp
Maps/NP34Atje.unr|10451945|7c3083c5f2f514c3499ef386b888ed2dcb463737|onp
Maps/NP35MClane.unr|4501306|d18c16ab6ce5025cba37e83741be4dc85e385b9d|onp
Maps/NP36eVOLVE.unr|3045819|388e2b7296eb2a4ed4a8453fbd972ba6dbbc6272|onp
Maps/NPCredits2.unr|14138796|e1b554b1835fe9d94287258539bbb75357d18e8d|onp
Maps/NPEntry.unr|633222|6ed0c078669c4fcbd0e4fce725e4df869a6ae7c4|onp
Maps/NPTut.unr|827137|e18e17816e51393870d98f7a1dbbb24dc209f35f|onp
Maps/ReduxBonus.unr|17889189|ed6e648ac17cd1dcdce63fd93e6260e9c09ec487|xidia
Maps/ReduxEnd.unr|3465384|01fc6a9b5dbea12799c8adc0d03a79562e1b6ad5|xidia
Maps/ReduxSpencer.unr|18026785|a316a1abfc571cb3f46a9d6e91fb63b80e1e023e|xidia
Maps/RTNPUER-Abyss.unr|1779755|95b57fe6b1afd3a93cde63fdc7368adb7c088b5b|rtnpuer
Maps/RTNPUER-Arcane.unr|2461816|310be669b09534e97bd6c1255258c71713144db4|rtnpuer
Maps/RTNPUER-Aztec.unr|1945527|13b5e5bc8962c9fee628610a7c8a505f743943ff|rtnpuer
Maps/RTNPUER-Crashsite.unr|3944060|5a41d3eca77dada30688f42a99cd7837f6abc444|rtnpuer
Maps/RTNPUER-Crashsite1.unr|9010566|52743d0dba04986e86ccd48505b826966cc82c30|rtnpuer
Maps/RTNPUER-Crashsite2.unr|7568634|da4e36efa31fce07ec0ae18511c0cd2ab3ee65e6|rtnpuer
Maps/RTNPUER-Cryox.unr|7006456|81877b29df54967bc6b239f7cb03b08d61d78366|rtnpuer
Maps/RTNPUER-DuskFalls.unr|4724001|765cd7d98e79a5fc028211577c0adc429ab9fbbe|rtnpuer
Maps/RTNPUER-Eldora.unr|3260625|1125115bdff5655de8e38a914722752b022d9cff|rtnpuer
Maps/RTNPUER-End.unr|2444456|4573242c38e57c236d3e18e542f4ba4a9de00d4f|rtnpuer
Maps/RTNPUER-FHub6.unr|1302456|822ac10c414a66e9d7839313a57db3771ba2c604|rtnpuer
Maps/RTNPUER-Foundry.unr|7599823|d225763bd50195bf8e839ae1188488528420100a|rtnpuer
Maps/RTNPUER-Glacena.unr|480451|e762c21d460ea277ce280225d5425ed33c15a870|rtnpuer
Maps/RTNPUER-Glathriel1.unr|4024819|b85cf5ab03b62696c740bc948238d3688dfc8840|rtnpuer
Maps/RTNPUER-Glathriel2.unr|7074398|df78d14ea953131419c437811022cdc8e9daa834|rtnpuer
Maps/RTNPUER-InterIntro.unr|62153|9beb44fa816447a9f05e855787e48641c37b7afc|rtnpuer
Maps/RTNPUER-Intro1.unr|2330952|3f2ac76d731d1b3c149eaf11f46744b6a9aa072b|rtnpuer
Maps/RTNPUER-Intro2.unr|2330328|9bd94584188dd267c8c4a9be38e6102a64592e94|rtnpuer
Maps/RTNPUER-Morose.unr|7211077|35eecb7ebd00716b16f4e57b06c39043833da3e2|rtnpuer
Maps/RTNPUER-Nagomi.unr|1138002|a3d51b118f026eef53b714b33afe0565a5efb223|rtnpuer
Maps/RTNPUER-NagomiSun.unr|1116309|319ce2ded771d510186a3d70f8d7123de3735d2e|rtnpuer
Maps/RTNPUER-Nalic2.unr|4899876|1b507ed725a96ed4d45900c7ed41883239f81a26|rtnpuer
Maps/RTNPUER-Nevec.unr|1221619|ca95eac0dd4697e244df128c79a22f2c79c0c822|rtnpuer
Maps/RTNPUER-Nexus.unr|8952731|ba14a468afacdcf4d45edea2b4ce52a13f5124fe|rtnpuer
Maps/RTNPUER-NexusBeg.unr|1269045|0597023ffaa8c1e4eee771d00553bd2ff258e9ca|rtnpuer
Maps/RTNPUER-NexusEnd.unr|1430529|3f449499e8f1ad0952cd4aab3b8583f287d67bf9|rtnpuer
Maps/RTNPUER-Soledad.unr|8497972|e817d0090cd0645179224bac71d6bb52984e675a|rtnpuer
Maps/RTNPUER-SpireLand.unr|2978888|8eb7c89b440285639ff817e0e4d50d4f6677b116|rtnpuer
Maps/RTNPUER-Toxic.unr|7360982|719f0140204a4650b31d8c9be253803e7791646c|rtnpuer
Maps/RTNPUER-Velora.unr|5266945|4764b68756af1f8dedea456989e8209d4b155827|rtnpuer
Maps/RTNPUER-VeloraCellars.unr|1750236|ab96ce6fee83449747e74dcbadcd800eca1d2bf8|rtnpuer
Maps/SkyTownReduxx.unr|17820069|26053213721858752394573d4e018f4ac378292f|xidia
Maps/XidiaES-Map0-Awakening.unr|762447|720f3f260311f3bce4c4cdf4942a44673d443e51|xidia
Maps/XidiaES-Map1-SelfDestruct.unr|7453249|db69ffddd36ffefff6e652a152b354dd367ced1c|xidia
Maps/XidiaES-Map2-Rail.unr|5192552|2d407887186622e8f23a816aa0ff6e864ea4d4a9|xidia
Maps/XidiaES-Map3-ReOP.unr|17715119|5d6626ac8d5ec8bb1f02232ad0905e6393fe7039|xidia
Maps/XidiaES-Map4-DeadMines.unr|17417306|fd1539cb64994c1ee7ec18f0d9942c1176f97a2c|xidia
Maps/XidiaES-Map5-GenomeWarriors.unr|12515352|1f6cb051d5ac54d8c73be9c7b40cf11b9cddd934|xidia
Maps/XidiaES-Map6-BlackWidow.unr|8021102|590ae6d37a4aefb9ad0afbd22845c8b5da6f53f7|xidia
Maps/XidiaES-Map7-Beacon.unr|19018847|74345508025d96762e47150d76d58826016a1330|xidia
Maps/XidiaES-Map8-Extro.unr|15958423|6687d91b13f92ae35ed09f1e06b128d96c8101b0|xidia
Maps/XidiaGold-Map1-Orbit.unr|3592523|4225070adf7bf9a559cd31197614159fa4151905|xidia
Maps/XidiaGold-Map2-Landing.unr|8105005|4679ce0d887ed89ad3f034851e167304caa5d4ad|xidia
Maps/XidiaGold-Map3-OutpostPheonix.unr|21864980|fcd7f35f6b5537a7cb0efd823b52cd2518421005|xidia
Maps/XidiaGold-Map4-Mine.unr|8890814|084adb95497da243e9debd6ba1a5b9aef927b1ab|xidia
Maps/XidiaGold-Map5-Derelict-a.unr|7959635|6461ecb3b4b3c842f33ccacc1a0bed26d600138c|xidia
Maps/XidiaGold-Map6-Derelict-b.unr|9651110|0779fda12287010b7c672022bccf8a8cf2a891cc|xidia
Maps/XidiaGold-Map7-Darklord.unr|8267302|803604ce66b1d82af60419aaa2b343d7e822e9b5|xidia
Maps/XidiaGold-Map8-Exodus.unr|5846504|4fe5af91b9db7b580474a3b4d693b4e4c25ff5b3|xidia
Music/BlackSun.umx|921688|6ba0da88d149a284b4b2cae55c3fd87ce2f4b184|xidia
Music/Blank.umx|481|45ee888578fcfba57eeed5147d916e7da8ab9567|xidia rtnpuer
Music/BoundaryV2.umx|957603|ef0ab435f74df9113ae86c9b4621cb96bd4abee8|rtnpuer
Music/Bullet.umx|471727|6d91f767bf9815db322e4ce115a5056849a9e7e7|xidia
Music/ButterFly.umx|1173988|8af2e2976350b6b1165584dfd4fc962ee2ede8d2|xidia
Music/Cannon.umx|1784008|e4180db8cc25ff1839f265e1d8040a78202e5688|onp
Music/CATCHTHA.umx|482132|bc933f75e60c0947dbdf2060a3a26be9d6187172|onp
Music/Course.umx|1832615|7ff79ab528139947124e47931027306b47f764ca|onp
Music/Crash99.umx|1025665|3fe104f365749ab043d3566e256377b5bae4adc1|xidia
Music/DiabloFade.umx|1845233|d791596b485867c3dd152e3e83c70a166f71b6ad|xidia
Music/Found99_Section1.umx|710281|6913da89e2b97c15c93d342d1da973173f9d6473|rtnpuer
Music/HeroFromTheStars.umx|945365|c918fe61d25ec236182918bbbcd5884becdc0133|xidia
Music/Inoxx.umx|562525|aa5398ea14f9d799fa3408776259e522a88f7d58|rtnpuer
Music/Live-NoVoice-.umx|3946062|b506aecca33e4578d3a2a39a73f142f67ad766d6|xidia
Music/Live.umx|3921989|d0bdaadb93ff674bb2b796bcd876b9922257a671|xidia
Music/MagnusV2.umx|823719|317f342fa87f4771217311bf2d4314d7ee58de23|rtnpuer
Music/Mission.umx|734957|b298eb72e19b4c01b82f62b3d210b954cf70f4a8|onp
Music/Nemesis.umx|7467534|a17d9e2f90fc4b3f96d5d80ef7d4814bcba72886|xidia
Music/Np-cg.umx|635907|7b79cdba47ecd358c1ab554a188171c666257621|onp
Music/NP-FOD.umx|1348059|dbd14963c9511f915dfb3ec0f3fa729fb2ec3abb|onp
Music/Np-linp.umx|673194|9a39fa7193b96eecc37afd9ef840b07ad78bb3a2|onp
Music/Np-main.umx|1081217|d4b540717058600bd4b280fe1bfac996c2a98439|onp
Music/Np-outro.umx|219332|122897c6994b5ab42c4400abc0be41d27730090c|onp
Music/Np-ty.umx|1069011|36c6b664817654f1001eba78357ca83bd32075ac|onp
Music/NPInside.umx|832191|74f09301ab680ab8003286b303930092e5a70250|onp
Music/Npintr8b.umx|1679222|2b0e2acd104041a1e8d4a0694a9ac93d5086d35e|onp
Music/NPIntruder.umx|1416312|0df9eb95188b0e5e28c443b68f71a41611e064aa|onp
Music/NPresurect.umx|4469536|f4ba7e2a140df34e75c8159bb537f75f95788f9c|onp
Music/nptonnberrymario.umx|3744383|e0cb614e7ec58f52fedeab2932f1c1171ade4d78|onp
Music/Razor-ub.umx|1088470|64b1a8061338c0a5f7e2a216ffbbf92fc6478d4e|xidia
Music/Seeker.umx|1539259|51f202d674c169a4f9a55043bd556a2f14ae8cf3|onp sevenbullets
Music/Tarwel.umx|412030|c4f8062590b0f852c675433ea484bf2d0184807b|rtnpuer
Music/Tropheus.umx|3168300|c8ae5a9ec5038e8acfa3ddb1b7f746f056c9135f|xidia
Music/UNREALS.umx|581328|7e60b26e33762219e915f147d227cdf96e8f1c61|rtnpuer
Music/utmenu23.umx|1214902|08335bd97e3c767ec00b34a79e090be909bdba6b|onp xidia rtnpuer
Music/zxu97Cyrene.umx|803140|80befe8430eb80e50a332bb2bd435d1b70236443|rtnpuer
Music/zxu97Newmca12.umx|468320|7243f68118f541743e23820741ba1ada69c0133f|rtnpuer
Music/zxu97OrchtestAction.umx|780810|65b3934b0da11d0d8311b98c473ddaf463a689c8|rtnpuer
Music/zxu97Soledad1.umx|809830|595711702c354624427fe8007553851920c5bead|rtnpuer
Music/zxu97StarOne.umx|707847|65e1758702eabdf3226ffa946d590b56742dc15d|rtnpuer
Music/zxu97suspense.umx|596148|1991c83324819d05369f6f62d3b092eef5fdf4ad|rtnpuer
Music/zxu97Undrwrld.umx|420866|667332f89ab59bf7822d3db0aff96a8100afeecb|rtnpuer
Music/zxu97UnrCirc.umx|210134|3f156641f0f98aabc9787d4dff925c7ce55a92f9|rtnpuer
Sounds/Addon1.uax|366282|b0ba1f0b039d7dc9dbdaafab4ab022d38dc84162|xidia
Sounds/AmbCity.uax|643667|e5a82e544d635b6609e73d0010913d2c08a93ff7|onp
Sounds/Announcer.uax|1416927|e8282f1024b95c9efb94346da7b188dda464df54|onp xidia rtnpuer sevenbullets
Sounds/BossVoice.uax|859670|4d487a225464cc7ec9b651a5c2598e054f1b9759|onp xidia rtnpuer sevenbullets
Sounds/CrayLines1.uax|5492667|b807679de41fa12703768cd7184020f5a54f6afd|xidia
Sounds/CrayLines2.uax|2210249|09ac34c9e0b5e5328d318e2bb0432d3ea01da26e|xidia
Sounds/CrayLines3.uax|2103075|0c831f5bf5c4a22bb2508bbc99a3859b2bb1f9e1|xidia
Sounds/DDay.uax|1534753|dc49d1387a90d763c11e3efa7e535e2ba8cc70ae|onp xidia sevenbullets
Sounds/Female1Voice.uax|818431|8491e5b0a87ba388cf03035139f5f726bb22ad6f|onp xidia rtnpuer sevenbullets
Sounds/Female2Voice.uax|774932|b9d2025e3d997fc2ef104580a491bdb08ce3e7ce|onp xidia rtnpuer sevenbullets
Sounds/LadderSounds.uax|247341|1437d44dd85b7f96663368ff94903dc4f65b31ed|xidia sevenbullets
Sounds/Male1Voice.uax|762855|8221ba79142f0d1911fbedeab933da955a167360|onp xidia rtnpuer sevenbullets
Sounds/Male2Voice.uax|701131|a632b9d083e508745420f288e4e1d695d12da1de|onp xidia rtnpuer sevenbullets
Sounds/np2.uax|3188483|a287f2eb7f0207820043292cd93c75cf9afcfcd7|onp
Sounds/NpAtje.uax|223799|f474deaca2c4960683418a02ea8ca98ff705f76c|onp
Sounds/NpChico.uax|3671241|573152992091adb8ac8e5384adcaac4438218291|onp
Sounds/NPCreditsTonne.uax|537575|697d7c520e2a1978457fd012aa3ccb842b13e04c|onp
Sounds/NPDavidM.uax|6936632|89fcc00e3cf5a18b8e7462d77496a963d8615789|onp
Sounds/NPDavidMSFX.uax|6436170|26864fbfabc785cd16aa04b34715363bdac54547|onp
Sounds/NPHeiko.uax|724578|6a5d2d4de5540dadcfac5ab7af306dc084263099|onp
Sounds/NPHourences.uax|285741|5e651e62849f48137fb6495c0619fa074a50e640|onp
Sounds/NPHypErioN.uax|472039|279ab7b6335e6f5ee4132ecd1626c51c309eded9|onp
Sounds/NPPest.uax|1054974|94d33d40d06f6b95877dc73b07ab9f439ad37c40|onp
Sounds/NPStrogg.uax|735272|56ba418f8b288522ae0aca8cabad1826375b5d1f|onp
Sounds/NPTonnberry.uax|2640667|dd24511638399416517472d627a5f2560c56cc7f|onp
Sounds/NPTutorial.uax|3589724|c27969d64fe80744c96e0660e6859e4459a2e146|onp xidia rtnpuer sevenbullets
Sounds/ONPFootsteps.uax|785976|43020392102ff90674aa4e56a0f0c070eb14c570|onp xidia rtnpuer sevenbullets
Sounds/Pan1.uax|2616147|1dbd066e18118d311ee878a81bce75b41cabe960|onp xidia sevenbullets
Sounds/rain.uax|313668|5a0e114b303e7cb4b865b09e86d0a7500ea5128a|xidia
Sounds/SpencerGameLines.uax|8740520|21842a59a138fb58cadff5a28f6f3434b6df71a1|xidia
Sounds/SpencerGenericLines.uax|4957901|7d1e882d93e35af8aecdd10363f1df08de4d19b6|xidia
System/AmbroseDecos.u|108569|382dedd667101ab8a457bf705b9f7c2831e6884f|xidia
System/B227_MapFix.int|285|c5a1225d2c65e669b51a65f619298199ebf765fc|onp xidia rtnpuer sevenbullets
System/B227_MapFix.u|1592|879978754d6a08d8c27fbde81e14a51fc835a2fa|onp xidia rtnpuer sevenbullets
System/BossSkins.int|1085|ef32cadcb105f1209b91ec68e8e5a395a884c783|onp xidia rtnpuer sevenbullets
System/Botpack.int|9283|faef6b89e6deba08ef9246c0144ccd1f382dc79e|onp xidia rtnpuer sevenbullets
System/Botpack.u|39175668|ad7b1895fc3308e2d6b9393353e2da1ed9417a3f|onp xidia rtnpuer sevenbullets
System/Botpack227_Base.u|260115|ab7cec1c94e0b15e4cedc08d5cc25ee4c3102303|onp xidia rtnpuer sevenbullets
System/Botpack227_Extras.u|59559|d23601530722762df191aa7f96946f9765d8ed5b|onp xidia rtnpuer sevenbullets
System/chicomarineskins.int|462|13470d2488151ee47191c2278976809c6b452861|onp xidia rtnpuer sevenbullets
System/coil.u|11910|7131e59ecbfdb9500a13ecad43e21d000213165b|onp
System/CommandoSkins.int|3465|85b238835e154fa2de0c767a9d5923f5a32e3dc7|onp xidia rtnpuer sevenbullets
System/DavidMSheet.u|1621|612394f1be90a731a640b2ebcb1594f0083f7b1a|onp
System/epiccustommodels.u|2337681|f2504cbff5249573eff8ad32b1816949d983c803|onp xidia rtnpuer sevenbullets
System/FCommandoSkins.int|4199|bcf53251b9e5ecdb52c471d284d7290370d74955|onp xidia rtnpuer sevenbullets
System/Female2SkinsUT.u|1086916|4ee19c8f7967958c9eeb013a1682a40b7ca371b4|onp xidia rtnpuer sevenbullets
System/InfAdds.u|559763|b923589842d7383fae7a78fb64ce0351831d3e95|xidia
System/K9Plant.u|56117|c5736ee987fd270f02b1f4afa6757eb823b2337d|xidia
System/multimesh.int|1220|87958b58a9a1f66aa27004dc842680ae9d2a4b7c|onp xidia rtnpuer sevenbullets
System/multimesh.u|72528|e17c6ba8725584a13d9d8a3f9e0fc04ce5fa3f8c|onp xidia rtnpuer sevenbullets
System/napali105.u|3427456|aa8d2b045469404a8384cbc351b36a0a31990c62|onp
System/NBSpecialsUT.u|239713|cc995ac7ba0b73e035c0488c356d0e6dc35c66a3|onp
System/NBSpot.u|6445|845aa0f0a1855763b098216e5f7b453167ac1e04|onp
System/npChyssVoice.u|325762|0259085b77d3d4e4633972fbcdd43df00cb4b5fe|onp
System/NPScript.u|13824|02d72a495687367fcba88886efe79a0f9189de7c|onp
System/oldskool.int|2090|c2b7132e75dc121efba3082c5d67677fa95be080|onp xidia rtnpuer sevenbullets
System/oldskool.u|1413738|5038c503bb3db20de045ace16f1357abcd45dedc|onp xidia rtnpuer sevenbullets
System/olextras.int|1693|1f30be2646079d1b4a84d90b01dfb22fbf7d840c|onp xidia rtnpuer sevenbullets
System/olextras.u|5372746|01e25d7a1fa8f5dd4446718791c28151a3327c16|onp xidia rtnpuer sevenbullets
System/olroot.u|151229|b9e91b553fd420fb17465fe779d60ebb0cc5d4d7|onp xidia rtnpuer sevenbullets
System/olweapons.int|1332|248b8d6e2f645560a6b910c10a51aa990a08148d|onp xidia rtnpuer sevenbullets
System/OLweapons.u|1234007|2cf95dfae920bd1c3cf38141652a784cd3df8b8d|onp xidia rtnpuer sevenbullets
System/onpShip.u|23835|2a1e883353c3c39c0d417b039613598b4960aff8|onp
System/ONPSPFix.u|86143|3334db5f7e590f446cad8388ec1842abd3a332cc|onp xidia rtnpuer sevenbullets
System/ONPTranslatorMut.int|194|3cad74aa7ee79f919b7879c739db9a869c6bc63f|onp xidia rtnpuer sevenbullets
System/ONPTranslatorMut.u|84700|e2da90a7d966f9eb437591bf2e4e497e51594c05|onp xidia rtnpuer sevenbullets
System/osxbackgroundchanger.u|4504|9decf8d7df5cbb9a71840058d1783eaadcc7eebb|onp xidia rtnpuer sevenbullets
System/pipingcrapomfg.u|96930|239d17508f35f3c1b6c9f982ae9456e5d811f77e|xidia
System/rtnpdec.u|20451448|3c523897574c0485b691d915d89d0932bfc48b51|rtnpuer
System/RTNPUER.u|208947|88114c6473fb0135639d789598b3c8869b2f5aa4|rtnpuer
System/RTNPUER_CS.u|11933|1d7116c6951f3cfdb31700d3d4769b7347fe4cd4|rtnpuer
System/SGirlSkins.int|5565|6136f46122cebb28e2b2220b2caeca8306ba3912|onp xidia rtnpuer sevenbullets
System/skeletalchars.int|420|b03ccbcc22d1898d13fb4e1ec85b3f74d4d41e91|onp xidia rtnpuer sevenbullets
System/SkeletalChars.u|1591818|345d2658bbc6bcc7ded148ab723161280569e0a7|onp xidia rtnpuer sevenbullets
System/SoldierSkins.int|5578|740299748ff52c3e79e404565301ae59cd6b5726|onp xidia rtnpuer sevenbullets
System/treeC1.u|198908|ac6c80ed165366c062e2f6b7fce1e1f42ecf1109|onp xidia
System/TVVA.u|401630|64c865a06f3496012edcd063adf40d18dd3c3c48|onp xidia rtnpuer sevenbullets
System/u2rtnp.u|16016165|aa3f43afd7fbcda076b2d84c0634a2c48091edb8|rtnpuer
System/u97rtnpue.u|4759003|38436eaa452d1e9a862e48a0a91f2b97ba556059|rtnpuer
System/UMapMod.int|248|fe1a58896599e7443821ad28375e44cbace067ad|onp xidia rtnpuer sevenbullets
System/UMapMod.u|116922|a645fe792c44d468462dda6889a5ceefd3d99514|onp xidia rtnpuer sevenbullets
System/UMapModClient.u|25351|ffba83a7ab6ba5d5b6b8dedd9b7210ad468309e6|onp xidia rtnpuer sevenbullets
System/UMS.u|213961|458d3f6f1a82485fbbc4b441aedf1cf9fe68eff3|onp xidia
System/xidia.int|568|30eb4b91a2135706e21cc8c9dc57ce1797c98808|xidia
System/Xidia.u|71962|8435af68dd385fe7bebbf11aee7b4bf1199a9c63|xidia
System/XidiaDecos01.u|148760|6df381988918c6a3cae6ee1c0047f0458d09efff|xidia
System/xidiafootsteps.uax|785976|43020392102ff90674aa4e56a0f0c070eb14c570|xidia
System/xidiampack.int|893|8efd65ce031df62c91e590462fa1c0a4128ea140|xidia
System/XidiaMPack.u|7783863|9a6df9927b638c975d01d5b2948dab596fc032b3|xidia
System/XidiaX2Deco.u|176561|46f4e9ffd534b4cd0f03e74713717ffd7a04a462|xidia
System/xiva.u|399658|5401bb523c0805c4a75c3fe2c4f27fd8f9f00823|xidia
System/zcu97Unreali.u|31807310|8dd8f4387228ef390d3806437995cc24206f0692|rtnpuer
SystemARM64/B227_MapFix.ini|10038|c5179e8957215b6d67114729fcd4ad7eb5d16638|onp xidia rtnpuer sevenbullets
SystemARM64/Botpack.ini|933|f5f76c006552d0b79d96c3947309d753ea0edd33|onp xidia rtnpuer sevenbullets
SystemARM64/OldSkool.ini|1073|537714bdf9dc670128ab594adb178ac121cd8e6d|onp xidia rtnpuer sevenbullets
SystemARM64/Xidia.ini|1385|2411f3a835a58d048cf4fff094cf118ff8817560|xidia
Textures/AmBrosia.utx|1472625|f467e215a8d9e9d61be950c9d1c92883387aab11|xidia
Textures/BossSkins.utx|1867811|72e0d6cabc74de3218ba0f730e4d8acb5f019b98|onp xidia rtnpuer sevenbullets
Textures/chicohourwipeouttextures.utx|1942760|85184e315c24aced0de740fe680e1d36685299ab|onp
Textures/ChicoMarineSkins.utx|1329346|c9b55ad80413171812ea39c900d4efc149f82948|onp xidia rtnpuer sevenbullets
Textures/chicoruinspack.utx|3151438|ede065a0fc344030c307ca0f6a72efe890aff175|onp
Textures/Chicovolcano.utx|798640|a69e271599aea6a8a171bc68fd9af9d89a75a710|onp
Textures/city.utx|5839832|e9286e731a065ac763ca36ee4faa9b849654d320|onp xidia illhaven
Textures/commandoskins.utx|4318050|9a673861f31bbfbb0b971c1ee0d97fbad06d564f|onp xidia rtnpuer sevenbullets
Textures/Coret_FX.utx|1024846|c5cc6701885ba74abc1f772fd6b8a6c95690bc31|onp xidia sevenbullets
Textures/Crypt2.utx|7370018|37ba6110928746205676fef7362294d5ff1f107b|onp xidia rtnpuer illhaven sevenbullets
Textures/DavidMGras.utx|4386669|d2068bf5a9edcc57ba6ce15c5c9cd350494c4034|onp xidia rtnpuer sevenbullets
Textures/DavidMLego.utx|3201582|11ba554c764da83fe4399e35a6047759dc2c4907|onp
Textures/DavidMSky.utx|3116000|ea852461bae4677628ac3fa7908d7424a78e1c11|onp
Textures/DavidMTech1.utx|355102|f1493800d8aa79aef7d768165348860a9200a95d|onp
Textures/DavidMVortex.utx|119353|80e328b193b2dc9f7baa4e48fce513dd771ca1f1|onp
Textures/DDayFX.utx|1494874|bc4609afffc91aaff22a83c81dfebd574a1e67a3|onp sevenbullets
Textures/Egypt.utx|1574033|982ba291c89f4312129315e1d6a2e237201e6dee|onp
Textures/EgyptPan.utx|1544496|c3fdf4588d701209cb6af24fbedb8884b697feb1|onp xidia
Textures/eol.utx|3873351|3e4d9d704dcee901a13bca99d27b8dd1988384ad|onp xidia sevenbullets
Textures/Factory.utx|558319|007039530743b793462de39f2abe83fd5193df4c|xidia sevenbullets
Textures/FCommandoSkins.utx|5093279|fffd1725196b53fccb403551d9a42dd8e012388d|onp xidia rtnpuer sevenbullets
Textures/Flare.utx|46440|1a903b00399786df5be83926814500b33e433037|rtnpuer
Textures/FlareFX.utx|185218|d8ab5e5bcf2ec681cc53a8942cd9fb2397b7dc1c|xidia
Textures/FractalFX.utx|1417366|aa5436e45b090cdaeec0e9f87e51e8ab2596c631|xidia
Textures/HourIceSkaarj.utx|3469929|28f6e126c65134b4e0d42722bf252ebba0d547d5|xidia
Textures/Hourlightedskaarjtex.utx|1490271|6e67248548e31842edcb6f16ea702a6625237ddc|xidia
Textures/Hourrocksthings.utx|709893|b1ac5ba39d4fa16a861c53c2abd65bef66217e5e|xidia
Textures/HourRustyCrapStuff.utx|2289310|65cddad236e02c20feee87c8de8de92875f366e7|xidia
Textures/Indus1.utx|1985856|c601b6f8ebb20fe059b5802ec6f04a0f77fc6751|onp xidia sevenbullets
Textures/Indus3.utx|1844683|fab26abfeb720c2a4cc8ba7f3a392e2817e5421c|xidia
Textures/Indus4.utx|356893|a60741d5ae8cdbf39b5b2e7b963a3010aa7f83ea|onp xidia sevenbullets
Textures/Indus5.utx|3210994|6f701f378df841e8d21f66cd6c66789d9fec0904|onp xidia sevenbullets
Textures/Indus6.utx|2863307|06e58cde0edfc08b303b941bcc5b6765cc204303|onp xidia sevenbullets
Textures/LadrArrow.utx|46433|3897135e3195e3637be9503d9e45ba07fa7f4e7f|onp
Textures/Lian-X.utx|670538|fc576cf9a93b6cb39faf27a05c68f37464f6e489|xidia illhaven sevenbullets
Textures/MCcredit.utx|312640|2492311ded927a0d29b9b9a9089f3a9050b5188e|onp
Textures/Metalmys.utx|2120359|5bcee20acbaf2c8ccd1eb769995b4611430903c0|onp xidia sevenbullets
Textures/NpAtjetex.utx|2217281|2f9b29b6f0c30a638e5f68fb8d127b94765fb28f|onp
Textures/NPCredits.utx|701651|20a3aa483c4ad4a95aee7dc9d21a6a7c41c828c6|onp
Textures/NPeVOLVECredits.utx|200842|ae3d5ad0bafabc30fac26c8dc76cb1517aad8844|onp
Textures/NPGlowthing.utx|178410|566a410288e6690f718e90d8866a42bab9c7236b|onp
Textures/NPHourcredits.utx|476298|8254e0691d67bf6d2fca855bcba3d211d8fa6dfa|onp
Textures/NpHyp.utx|407971|878f58dc4d1f38b9970d024a7d162e7cfb22872b|onp
Textures/NPLazyCredits.utx|2815497|52cb3a73d52a180430d9869e75e3d33c9d7ed0eb|onp
Textures/NPMario.utx|346158|b7de4243e9aa7c9f35065651b3e98242a3eb1b5d|onp
Textures/NpStroggClo.utx|1052819|b5d80734ffb330420f1e03c822f8d001696810ec|onp
Textures/NPStroggS3.utx|702035|7462bc48d449dac8b5b424e7170b11e424016d52|onp
Textures/NPStroggSh.utx|1537851|47576c60f882f767283e7e46f486001787319338|onp
Textures/NPStroggsk.utx|3091884|643ec8bdf62b1a96fbb122451bbaeb45ec29fde7|onp
Textures/NPStroggTonn.utx|1230480|f2fc755bc62385748179a45d010f929b21af09db|onp
Textures/NPTalk.utx|887065|eb1eda1289d00292451db376c55c55d8834e1df3|onp
Textures/NPTonnberryCredits.utx|124408|30558eb511423eb628a828aecc9c5ad7cb44b62f|onp
Textures/NPUsaAR.utx|102801|332ca771f4a658918a15c7f8dab5ca221f58456a|onp
Textures/Old_FX.utx|805554|480d600f679f378b99f5b84c3317a10e5d08833a|onp
Textures/PhraelFx.utx|49345|e2f3b3383d0470527d7ba8c819bfac791ebc9669|onp
Textures/RainFX.utx|4672509|0732bafbad2f4b12262263bd2c242decc9a932f8|onp xidia sevenbullets
Textures/richrig.utx|2234223|e2115772791315c91cdf6ab99e687d2f94e5685d|onp xidia
Textures/RTNPUE_SKINS.utx.part.001|52428800|ac770611ee2d67c460050058d9313f102d027b20|rtnpuer
Textures/RTNPUE_SKINS.utx.part.002|52428800|b502a4b45981bb2b193683724be4e72b47dee10e|rtnpuer
Textures/RTNPUE_SKINS.utx.part.003|28005417|fb4e9e18e5fb5d4716890fa40edcd1869affb5a6|rtnpuer
Textures/SGirlSkins.utx|7226959|5dc9ba7208c199f3fd65b1695791542ab684e371|onp xidia rtnpuer sevenbullets
Textures/SGTech1.utx|7953567|ec01e4c9011a8cb2d08ebd12d255373f83d98fc1|xidia sevenbullets
Textures/ShaneChurch.utx|5064523|fc244f7b24a74c261c59b633fb70c7e41c82e612|onp xidia illhaven sevenbullets
Textures/Slums.utx|3770831|4c4064de07786b2c007b8e27959389a082a161c7|onp xidia sevenbullets
Textures/Soldierskins.utx|7184269|71cd3fc8b299e982eee875ac38f5cd42b2363e10|onp xidia rtnpuer sevenbullets
Textures/tcowmeshskins.utx|613832|5fe37b3e27882b302ab96ebcac1bb98951e87a27|onp xidia rtnpuer sevenbullets
Textures/tnalimeshskins.utx|542925|13ee851a12c76432b3a01ac00781b81f7e437f70|onp xidia rtnpuer sevenbullets
Textures/tontex.utx|1085245|e905a99415a93af55f07f9cc006dd0a691de0a29|onp
Textures/tskmskins.utx|4076854|2e7ac5c401912b1b877c93350c6717fb322facd4|onp xidia rtnpuer sevenbullets
Textures/UT.utx|3970257|c8ada213f46f6bb4069914cb4f2268644167dfd6|onp xidia illhaven sevenbullets
Textures/UT_ArtFX.utx|1992926|ea187639ad8a7d1c89b0aea30554ff577685709e|onp sevenbullets
Textures/UTbase1.utx|544617|a1ff27837a8c1ecae7955fe278f6a062a6ad3be8|onp
Textures/UTcrypt.utx|2104575|4bd9fd2dca360ac6abe82f52f4c6e2771f207622|onp sevenbullets
Textures/UTMenu.utx|3939800|466bc3280a3bb74da1efacfaaf84b37536dcc10f|onp xidia rtnpuer sevenbullets
Textures/UTtech1.utx|11206345|0a2cc068a89391b7cde94729d2a30abd80c2274e|onp xidia illhaven sevenbullets
Textures/UTtech2.utx|3404233|3c298abec256301fc9804e4e6a4579b409c0bc8c|onp xidia rtnpuer sevenbullets
Textures/UTtech3.utx|285894|eb3abb9c35a0c193ac20cba47973418669038486|onp xidia sevenbullets
Textures/XbpFX.utx|2431423|3c9a99f5ff60baca8e9cb0046564efba645233fa|onp xidia sevenbullets
Textures/Xidiathingstextures.utx|177772|34d1fd76fea4e43bb79ad3e605b51dec0f92e5b0|xidia
"""

# The shop the game has built in. gemdagger.txt takes its place, so it starts from the same list.
SHOP = """\
[Supplies]
10 UnrealShare.Health Health pack - Restores 20 health.
50 UnrealShare.SuperHealth Super health - Adds 100 health, even past the normal limit.
40 UnrealShare.Armor Assault vest - Soaks up most of the damage from ordinary shots.
150 UnrealI.ShieldBelt Shield belt - Stops everything until its charge runs out.
30 AKcoop2.rose1 Healing rose - A flower from Kari's garden that heals.
40 AKcoop2.ammobox Ammo box - Refills the gun you are holding.
[Ammo]
6 UnrealShare.Clip Clip - Bullets for the Automag and Minigun.
8 UnrealShare.ShellBox Shell box - A big box of bullets. Also feeds the Karimea.
8 UnrealShare.StingerAmmo Tarydium shards - For the Stinger.
10 UnrealShare.ASMDAmmo ASMD core - For the ASMD.
12 UnrealShare.RocketCan Rockets - For the Eightball. Also feeds the Scattergun.
10 UnrealI.FlakBox Flak shells - For the Flak Cannon.
10 UnrealI.Sludge Tarydium sludge - For the GES BioRifle.
10 UnrealI.RazorAmmo Razor blades - For the Razorjack and the Skaarj Razor.
12 UnrealI.RifleAmmo Rifle rounds - For the Rifle.
10 UTWeapons.Miniammo Tournament bullets - For the Enforcer and the Tournament Minigun.
10 UTWeapons.ShockCore Shock core - For the Shock Rifle.
10 UTWeapons.PAmmo Pulse cell - For the Pulse Gun.
10 UTWeapons.BladeHopper Ripper blades - For the Ripper.
10 UTWeapons.FlakAmmo Tournament flak - For the Tournament Flak Cannon.
10 UTWeapons.BioAmmo Bio sludge - For the Tournament Bio Rifle.
16 UTWeapons.RocketPack Rocket pack - For the Tournament Rocket Launcher.
10 UTWeapons.BulletBox Sniper rounds - For the Sniper Rifle.
200 UTWeapons.WarHeadAmmo Redeemer warhead - One more very large explosion.
[New weapons]
80 RiftPack.Rewinder Rewinder - Slows what it hits. Alt fire takes you a few seconds back in time.
90 RiftPack.EchoLance Echo Lance - Every shot leaves an echo. Alt fire makes them all fire again.
110 RiftPack.Binder Binder - Ties two enemies together: they share their wounds. Alt fire reels them in.
130 RiftPack.HornetHive Hornet Hive - Hornets circle you as guards. Alt fire sends them. Breeds its own.
170 RiftPack.PrismGun Prism - A beam that splits up where it hits and looks for more.
240 RiftPack.SingularityJar Singularity Jar - A hole in the air that swallows the room. Alt fire closes it.
[Homage]
40 HomagePack.Ripsaw Ripsaw - Never runs dry. You have to get close, though.
90 HomagePack.TwinBarrel Twin Barrel - Both barrels at once, then a slow reload.
140 HomagePack.SpinCannon Spin Cannon - Spins up, then does not stop.
150 HomagePack.PlasmaRepeater Plasma Repeater - A stream of plasma. Alt fire: ten of them in one ball.
200 HomagePack.SlugRail Slug Rail - One slug, straight through everyone in line.
500 HomagePack.FinalArgument Final Argument - Forty cells a shot. The room is yours afterwards.
[Unreal guns]
30 UnrealShare.Stinger Stinger - Rapid tarydium shards. Alt fire sprays several at once.
50 UnrealShare.ASMD ASMD - A straight beam, and slow energy balls. Hit a ball with the beam.
75 UnrealShare.Eightball Eightball - Hold fire to load up to six rockets, alt fire for grenades.
105 UnrealI.FlakCannon Flak Cannon - A cloud of hot metal, or a lobbed shell.
105 UnrealI.GESBioRifle GES BioRifle - Sticky toxic globs. Hold alt fire for a big one.
105 UnrealI.Razorjack Razorjack - Bouncing blades that take heads off.
140 UnrealI.Minigun Minigun - Bullets, faster and faster.
175 UnrealI.Rifle Rifle - Long range with a scope.
140 UPakGuns.CARifle Combat Assault Rifle - The marines' rifle from Return to Na Pali.
175 UPakGuns.GrenadeLauncher Grenade Launcher - From Return to Na Pali.
250 UPakGuns.RocketLauncher Rocket Launcher - From Return to Na Pali.
[Tournament guns]
30 UTWeapons.ImpactHammer Impact Hammer - Charge it and hold it against someone.
30 UTWeapons.ChainSaw Chainsaw - Close and personal.
30 UTWeapons.enforcer Enforcer - The Tournament pistol.
75 UTWeapons.UT_BioRifle Bio Rifle - The Tournament's take on the BioRifle.
105 UTWeapons.ShockRifle Shock Rifle - Beam, ball, and the combo of both.
105 UTWeapons.PulseGun Pulse Gun - Plasma bolts, or a short steady beam.
105 UTWeapons.ripper Ripper - Bouncing blades, or exploding ones.
140 UTWeapons.Minigun2 Minigun - The Tournament's six barrels.
140 UTWeapons.UT_FlakCannon Flak Cannon - Same idea, more flak.
175 UTWeapons.UT_Eightball Rocket Launcher - Up to six rockets or grenades.
175 UTWeapons.SniperRifle Sniper Rifle - Headshots from across the valley.
120 UTWeapons.Translocator Translocator - Throw the disc, then jump to it.
1200 UTWeapons.WarheadLauncher Redeemer - A small guided nuclear missile. Stand back.
1500 UTWeapons.SuperShockRifle Super Shock Rifle - One hit is enough.
[AKcoop2]
175 AKcoop2.karimea Karimea - Kari's gun. Fires roses.
210 AKcoop2.skaarjrazor Skaarj Razor - A Razorjack in Skaarj hands.
250 AKcoop2.ScatterGun Scattergun - A four-barrelled shotgun.
900 AKcoop2.Bouncer Bouncer - The heavy one.
30 AKcoop2.tnt TNT - Drop it and run. You can carry three.
210 AKcoop2.hover Hoverbot - Fly it yourself: 40 rockets, then crash it into someone.
140 AKcoop2.rebel Rebel Skaarj - An ally who follows you and finds you again when lost.
105 AKcoop2.Egg Spitfire egg - Hatches a bird that fights for you, best against flyers.
80 AKcoop2.airboots Air boots - Jump higher.
90 AKcoop2.biobelt Biobelt - Swim faster and wade through toxic waste.
210 AKcoop2.radiance Radiance belt - A glowing belt.
25 AKcoop2.potion Shrinking potion - Makes you small and hard to hit.
[Stinger pack]
210 Stingpack.Brutegun Brutegun - Fires a Brute's rockets. Alt fire sends several.
175 Stingpack.Gasbaggun Gasbaggun - Gasbag belches, one or many.
250 Stingpack.Stingz Stingz - A box full of grenades. Alt fire: five flak shells.
210 Stingpack.Disper Disper - Every kind of dispersion shot. Alt fire picks the next stronger.
380 Stingpack.Pawnspawner Pawnspawner - Its shots turn into monsters. Alt fire chooses which.
[Aura I]
210 Aura.AmpMag Amp Mag - See-through and extremely fast automag.
290 Aura.AmpMinigun Amp Minigun - See-through, fast minigun.
335 Aura.AmpRifle Amp Rifle - Smokey rifle that fires extremely fast.
335 Aura.AuraStinger Aura Stinger - Shards in every colour at a high rate.
380 Aura.BlizzardBastard Blizzard - Shoots cold energy balls.
380 Aura.BlackArts Black Arts - Dark bolts of Necris, very quickly.
380 Aura.ThunderClapper Thunder Clapper - A slow rocket, or a shell that blows up.
475 Aura.DispersionFlak Dispersion Flak - Shells that burst into dispersion energy.
475 Aura.IceStriker Ice Striker - Launches an ice bird that you steer.
475 Aura.QuakeMongral Quake Mongral - A purple bird that you steer into things.
575 Aura.EyeCandy Eye Candy - Insane amounts of coloured energy.
575 Aura.PileDriver Pile Driver - A rapid stream of fire. Easy to hurt yourself with.
680 Aura.TraceStinger Trace Stinger - Very fast shots that hurt whatever they hit.
680 Aura.HellHowler Hell Howler - An eightball full of razor blades.
[Aura II]
380 Aura1.AuraPistol Aura Pistol - Small explosions around each hit. Charge it up.
380 Aura1.AuraASMD Aura ASMD - Excessive amounts of ASMD energy.
380 Aura1.GTMI GTMI - Green lightning. Alt fire: an energy ball you control.
425 Aura1.STPI STPI - Alt fire leaves a homing crystal. Shoot it for razors.
475 Aura1.Boog Boog - Rapid bio globs. Alt fire charges an immense one.
475 Aura1.Havoc Havoc - Beam that splits into razors, or a shell that does.
475 Aura1.RaidRifle Raid Rifle - Damage over time. Careful, it can hurt you too.
475 Aura1.sp Mini gunship - Fires a little ship that shoots rockets. You steer it.
140 Aura1.KrallGuard Krall Guard - A strange Krall staff for close fights.
380 Aura2.Rippler Rippler - A machine gun razorjack that ripples the air.
380 Aura2.Shrapnel Shrapnel - Metal shotgun. Alt fire charges up more flak.
380 Aura2.ControlRifle Control Rifle - Take control of a monster for a while.
300 Aura2.CTR CTR - Shoot a spot to teleport there.
380 Aura2.WarpRifle Warp Rifle - Pulls nearby enemies into a ball of light.
475 Aura2.PowerFist Power Fist - Balls of energy all over the place.
1200 Aura2.GibRifle Gib Rifle - Leaves nothing but pieces, and goes on to the next.
[Aura III]
475 Aura3.FDR FDR - Powerful rifle made for headshots.
575 Aura3.BC BC - A beam that rips through one enemy after another.
575 Aura3.LuckShot Luck Shot - Golden rifle with a rear-view mirror that marks enemies.
680 Aura3.MorningStar Morning Star - Alt fire opens a warp hole that sucks things in.
680 Aura3.RBall RBall - A hugely overloaded rocket launcher.
1100 Aura3.VC VC - A vortex that draws everything in and destroys it.
290 Aura4.BabiRabbitGun Babi Rabbit Gun - Exactly what it sounds like.
680 Aura4.SAMM SAMM - Missile launcher from the fourth Aura pack.
680 AuraX.XBuster X-Buster - An arm cannon.
575 AuraArmy1.BloodLeech Blood Leech - A blue and red rifle.
575 AuraArmy1.Martyr Martyr - A strange rifle from the Aura army.
575 AuraArmy1.Demander Demander - The Aura army's shotgun.
1100 AuraArmy1.DemonCannon Demon Cannon - Almost too heavy to carry. Its fire lingers.
[Armor]
500 AuraGame1.EarthArmor Earth armor - Ignores hits below 50 damage.
900 AuraGame1.WindArmor Wind armor - Ignores hits below 100 damage.
1400 AuraGame1.WaterArmor Water armor - Ignores hits below 250 damage.
2000 AuraGame1.FireArmor Fire armor - Ignores hits below 500 damage.
2800 AuraGame1.LifeArmor Life armor - Ignores hits below 1000 damage.
1200 AuraGame1.BlessedArmor Blessed armor - Nothing hurts you for the next 1000 damage.
1500 AuraBelt.AuraBelt Aura belt - Blue glow, 9999 armor. Health rises as it drains.
1500 AuraBelt.FireBelt Fire belt - Red glow, 9999 armor. Health rises as it drains.
1500 AuraBelt.RotorBelt Rotor belt - Yellow glow, 9999 armor. Health rises as it drains.
1500 AuraBelt.WaveBelt Wave belt - Purple glow, 9999 armor. Health rises as it drains.
1500 AuraBelt.DiscoBelt Disco belt - Green glow and a light show on the floor.
1500 AuraBelt.InterBelt Interference belt - White glow, 9999 armor.
700 AuraBelt.ShockBelt Shock belt - Energy weapons do nothing to you.
900 AuraBelt.BarrierBelt Barrier belt - A strong shield that recharges.
900 AuraBelt.StarShield Star shield - A shining shield that recharges.
1600 AuraBelt.WaterBelt Water belt - Takes every bit of damage for you, 9999 in all.
5000 AuraBelt.GodBelt God belt - Immune to everything, even long falls.
[Spells]
475 AuraGame1.FireHand Fire hand - Shoots waves of fire.
475 AuraGame1.WindHand Wind hand - Sends tornadoes at your foes.
575 AuraGame1.EarthHand Earth hand - Enemies burst into a barrage of boulders.
795 AuraGame1.FireBook Fire book - Includes the fire hand. Use it to double your armor.
795 AuraGame1.EarthBook Earth book - Includes the earth hand and doubles your jump.
795 AuraGame1.ThunderBook Thunder book - Includes the wind hand and doubles your speed.
380 AuraGame1.SlimeStaff Slime staff - Summons blobs that protect and serve you.
[Gadgets]
80 jTool3.jBoots Jump boots - Never run out, and steer better in the air.
40 jTool3.jScuba Marine scuba - Recharges itself.
150 jTool3.jSpeed Speed boost - Run faster.
25 OB4TNT.TNT Oblivion TNT - Dynamite.
120 OB4TNT.SuperTNT Super TNT - Too much dynamite.
210 Aura.HHG Holy Hand Grenade - Need we say more?
40 Aura.AuraField Hologram - Leaves a picture of you standing there.
40 Aura.AuraSearchLightW Searchlight - Lights up the dark.
300 Aura.MaxAmp Max amplifier - Boosts every energy weapon.
90 Aura1.SPA Aura amplifier - Boosts Aura energy weapons.
210 Aura1.ShockField Shock field - Hurts everything alive near you.
210 Aura1.Tele Telekinesis - Lifts things up and hurls them away.
60 Aura2.ASCUBA Silent scuba - Endless air, no breathing noise.
210 Aura2.DBoots1 Dragoon boots - Land on monsters to crush them.
900 Aura2.AReg Regeneration - Keeps healing you, far past the normal limit.
1000 Aura2.AViz Invisibility - Never runs out, even while you shoot.
250 Aura3.Guide Guided turret - A small flying gun that you steer.
5 AuraMusicBox.MusicBox Music box - Plays a tune.
"""

FOLDERS = {'.u': 'System', '.utx': 'Textures', '.uax': 'Sounds', '.umx': 'Music', '.unr': 'Maps', '.usm': 'Meshes', '.int': 'System', '.ini': 'System'}
TEXTS = ('.int', '.ini')
# Settings of the game itself, and of programs that do not run on the Xbox
NOT_MINE = re.compile(r'(unreal|user|default|defuser|unrealtournament|unreallinux|defaultlinux|manifest|oldunreal|setup|install|unrealed|opengldrv|d3d\w*drv|xopengldrv)\.(ini|int)$', re.I)
MAPS = [m[0] for m in MODS if m[1] == 'maps']
PEACEFUL = {'cow', 'babycow', 'nalirabbit', 'bird1', 'flockpawn'}
NATIVE = {'core', 'engine', 'fire', 'ipdrv', 'editor', 'uwindow', 'ubrowser'}

class Package:
    """Reads the name, import and export tables of an Unreal package."""
    def __init__(self, path):
        d = self.d = open(path, 'rb').read()
        sig, self.ver, maker, _, nc, no, ec, eo, ic, io = struct.unpack_from('<IHHIIIIIII', d, 0)
        if sig != 0x9E2A83C1:
            raise ValueError('not an Unreal package')
        names, p = [], no
        for _ in range(nc):
            if self.ver < 64:
                e = d.index(b'\0', p); n = d[p:e]; p = e + 1
            else:
                l, p = self.index(p); n = d[p:p + l - 1]; p += l
            names.append(n.decode('latin1')); p += 4
        self.imports, p = [], io
        for _ in range(ic):
            _, p = self.index(p); c, p = self.index(p)
            o = struct.unpack_from('<i', d, p)[0]; n, p = self.index(p + 4)
            self.imports.append((names[c], o, names[n]))
        self.exports, self.table, p = [], [], eo; self.names = names
        for _ in range(ec):
            c, p = self.index(p); sup, p = self.index(p); o = struct.unpack_from('<i', d, p)[0]
            n, p = self.index(p + 4); flags = struct.unpack_from('<I', d, p)[0]; p += 4
            if maker >= 227 and flags & 0x100: p += 4        # 227k: what it was made after
            z, p = self.index(p)
            at = 0
            if z > 0: at, p = self.index(p)
            self.exports.append(names[n].lower())
            self.table.append((names[n], c, sup, o, z, at))
        self.exportset = set(self.exports)
    def index(self, p):
        b = self.d[p]; p += 1; neg = b & 0x80; v = b & 0x3f; more = b & 0x40; s = 6
        while more and s < 32:
            b = self.d[p]; p += 1; v |= (b & 0x7f) << s; s += 7; more = b & 0x80
        v = (-v if neg else v) & 0xffffffff
        return (v - (1 << 32) if v >> 31 else v), p
    def wanted(self):
        """(package, object, class) for everything used from other packages."""
        for cls, outer, name in self.imports:
            if not outer: continue
            o = outer
            while o:
                _, up, top = self.imports[-o - 1]; o = up
            yield top, name, cls
    def packages(self):
        return sorted({n for c, o, n in self.imports if not o and c == 'Package'}, key=str.lower)


    def path_of(self, ref):
        """'package.name' of an object reference; the package is None for one of this file."""
        if ref > 0: return None, self.table[ref - 1][0]
        if ref < 0:
            _, o, name = self.imports[-ref - 1]
            while o: _, o, top = self.imports[-o - 1]
            return top, name
        return None, None

    def classes(self):
        """name -> (parent, flags, defaults) of every class in the file"""
        found = {}
        for i, (name, c, sup, _, size, at) in enumerate(self.table):
            if c == 0 and size > 0:
                try: flags, props = self.read_class(at, at + size)
                except Exception: flags, props = 0, {}
                found[name.lower()] = (name, self.path_of(sup), flags, props)
        return found

    def read_class(self, p, end):
        for _ in range(4): _, p = self.index(p)                 # super, next, text, children
        _, p = self.index(p); p += 8                            # name, line, position
        size = struct.unpack_from('<I', self.d, p)[0]; p += 4
        # Script takes less room in the file than it says, so the end is looked for:
        # only at the right place does everything after it add up.
        for start in range(p, p + size + 1) if size else [p]:
            try:
                q = start + 22
                if self.ver <= 61: q += 4
                flags = struct.unpack_from('<I', self.d, q)[0]; q += 20
                n, q = self.index(q)
                if not 0 <= n < 500: continue
                for _ in range(n): _, q = self.index(q); q += 8
                n, q = self.index(q)
                if not 0 <= n < 500: continue
                for _ in range(n):
                    k, q = self.index(q)
                    if not 0 <= k < len(self.names): raise ValueError
                if self.ver >= 62: _, q = self.index(q); _, q = self.index(q)
                props, q = self.properties(q, end)
                if q == end: return flags, props
            except (ValueError, IndexError, struct.error): pass
        return 0, {}

    def properties(self, p, end):
        props = {}
        while True:
            n, p = self.index(p)
            if not 0 <= n < len(self.names) or p > end: raise ValueError
            name = self.names[n].lower()
            if name == 'none': return props, p
            info = self.d[p]; p += 1; kind = info & 15
            if not 1 <= kind <= 15: raise ValueError
            if kind == 10: _, p = self.index(p)
            code = (info >> 4) & 7
            if code < 5: size = (1, 2, 4, 12, 16)[code]
            else:
                w = 1 << (code - 5); size = int.from_bytes(self.d[p:p + w], 'little'); p += w
            slot = 0
            if info & 128 and kind != 3:
                slot = self.d[p]; p += 1
                if slot & 128: slot = (slot & 127) << 8 | self.d[p]; p += 1
            if kind == 3:                                        # yes or no sits in the tag itself
                value, size = bool(info & 128), 0
            else:
                raw = self.d[p:p + size]
                value = raw
                if kind == 1 and size == 1: value = raw[0]
                elif kind == 2: value = struct.unpack('<i', raw)[0]
                elif kind == 4: value = struct.unpack('<f', raw)[0]
                elif kind == 5: value = self.path_of(self.index(p)[0])
                elif kind == 13: value = raw[self.index(p)[1] - p:].split(b'\0')[0].decode('latin1')
                elif kind == 7: value = raw.split(b'\0')[0].decode('latin1')
            p += size
            if p > end: raise ValueError
            if slot == 0: props.setdefault(name, value)


def say(*a): print(*a, flush=True)

def subfolder(root, name):
    for f in os.listdir(root):
        if f.lower() == name.lower() and os.path.isdir(os.path.join(root, f)):
            return os.path.join(root, f)
    path = os.path.join(root, name); os.mkdir(path); return path

def find_file(folder, name):
    return next((os.path.join(folder, f) for f in os.listdir(folder) if f.lower() == name.lower()), None)

def sha1(path): return hashlib.sha1(open(path, 'rb').read()).hexdigest()

def fetch(mod, target):
    for url in mod[9]:
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'more-mods'}), timeout=60) as r:
                data = r.read()
        except Exception as e:
            say('    %s: %s' % (urllib.parse.urlsplit(url).netloc, e)); continue
        if hashlib.sha1(data).hexdigest() == mod[7]:
            open(target, 'wb').write(data); return True
        say('    the file from %s is not the expected one' % urllib.parse.urlsplit(url).netloc)
    return False

def seven_zip(): return next((t for t in ('7z', '7zz', '7za', '7zr') if shutil.which(t)), None)

def unumod(path, into):
    """Epic's own installers are archives with the list at the end."""
    with open(path, 'rb') as f:
        f.seek(-20, 2); magic, at, size, _, _ = struct.unpack('<5I', f.read(20))
        if magic != 0x9FE3C5A3: raise ValueError('%s is damaged' % os.path.basename(path))
        f.seek(at); d = f.read(size - 20 - at); p = 0
        def index():
            nonlocal p
            c = d[p]; p += 1; v, s, more = c & 63, 6, c & 64
            while more: c = d[p]; p += 1; v |= (c & 127) << s; s += 7; more = c & 128
            return v
        for _ in range(index()):
            n = index(); name = d[p:p + n].rstrip(b'\0').decode('latin1').replace('\\', '/'); p += n
            start, length, _ = struct.unpack_from('<3I', d, p); p += 12
            target = os.path.join(into, os.path.basename(name)); f.seek(start)
            if os.path.splitext(name)[1].lower() in FOLDERS and not os.path.exists(target): open(target, 'wb').write(f.read(length))

def is_zip(path):
    # Python also takes a .rar that ends with a .zip for one
    with open(path, 'rb') as f: return f.read(2) == b'PK' and zipfile.is_zipfile(path)

def extract(archive, raw):
    os.makedirs(raw, exist_ok=True); kind = archive.lower()
    if kind.endswith('.umod'): return unumod(archive, raw)
    if is_zip(archive):
        with zipfile.ZipFile(archive) as z: return z.extractall(raw)
    tools = [[seven_zip(), 'x', '-y', '-o' + raw, archive]] if seven_zip() else []
    if shutil.which('unar'): tools.insert(0 if kind.endswith('.rar') else 1, ['unar', '-q', '-f', '-o', raw, archive])
    if kind.endswith('.rar') and shutil.which('unrar'): tools.insert(0, ['unrar', 'x', '-y', '-inul', archive, raw + '/'])
    for tool in tools:
        if subprocess.run(tool, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0: return
    raise OSError('cannot open this kind of archive. Please run:  sudo apt install p7zip-full unar')

ARCHIVES = ('.zip', '.7z', '.rar', '.umod')

def unpack(archive, into):
    """Only the game's own kinds of file are kept, whatever folders they are in."""
    raw = os.path.join(into, 'raw')
    if archive.lower().endswith('.u'): os.mkdir(raw); shutil.copy2(archive, raw)
    else: extract(archive, raw)
    seen = set()
    for _ in range(3):                                           # archives in archives
        inner = [os.path.join(d, f) for d, _, names in os.walk(raw) for f in names if f.lower().endswith(ARCHIVES)]
        for path in inner:
            if path in seen or os.path.islink(path): continue
            seen.add(path)
            try: extract(path, path + '.d')
            except Exception as e: say('    %s: %s' % (os.path.basename(path), e))
    files = {}
    for d, dirs, names in os.walk(raw):
        dirs.sort(key=lambda n: (n.lower().endswith('.d'), n))   # what lies open goes before what was packed
        for f in sorted(names):
            path = os.path.join(d, f)
            if os.path.splitext(f)[1].lower() in FOLDERS and not os.path.islink(path) and not NOT_MINE.match(f): files.setdefault(f.lower(), path)
    return files

def notes(into):
    """The texts that came with a mod. The menu shows what they say about its guns and creatures."""
    for d, _, names in os.walk(os.path.join(into, 'raw')):
        for f in sorted(names):
            path = os.path.join(d, f)
            if f.lower().endswith('.txt') and not os.path.islink(path) and 40 < os.path.getsize(path) < 200000: yield path

def download(url, target, size, digest, label='', kind='sha1'):
    """Goes on where it stopped, because some of these are big."""
    for _ in range(4):
        have = os.path.getsize(target) if os.path.exists(target) else 0
        if have < size:
            try:
                head = {'User-Agent': 'more-mods'}
                if have: head['Range'] = 'bytes=%d-' % have
                with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=60) as r, open(target, 'ab' if have and r.status == 206 else 'wb') as f:
                    have = f.tell()
                    while True:
                        part = r.read(1 << 18)
                        if not part: break
                        f.write(part); have += len(part)
                        if label and sys.stdout.isatty(): print('\r    %s: %d of %d MB ' % (label, have >> 20, size >> 20), end='', flush=True)
                if label and sys.stdout.isatty(): print('\r' + ' ' * 70 + '\r', end='')
            except Exception as e:
                say('    %s: %s' % (urllib.parse.urlsplit(url).netloc, e)); continue
        h = hashlib.new(kind)
        with open(target, 'rb') as f:
            for part in iter(lambda: f.read(1 << 20), b''): h.update(part)
        if h.hexdigest() == digest: return True
        os.remove(target)
    return False


class Game:
    def __init__(self, root):
        self.root, self.cache, self.have = root, {}, {}
        self.system = subfolder(root, 'System')
        for d, _, files in os.walk(root):
            for f in files: self.know(os.path.join(d, f))
        if 'unrealshare' not in self.have or 'engine' not in self.have:
            sys.exit('Engine.u or UnrealShare.u is missing, so this does not look like a full game folder.')
        self.log = os.path.join(self.system, 'more-mods.json')
        self.done = json.load(open(self.log)) if os.path.exists(self.log) else {}

    def know(self, path):
        n, e = os.path.splitext(os.path.basename(path))
        if e.lower() in FOLDERS and e.lower() != '.unr' and e.lower() not in TEXTS: self.have.setdefault(n.lower(), path)

    def load(self, name):
        name = name.lower()
        if name not in self.cache:
            p = None
            if name in self.have:
                try: p = Package(self.have[name]); p.cls = p.classes()
                except Exception as e: say('    cannot read', os.path.basename(self.have[name]), '-', e)
            self.cache[name] = p
        return self.cache[name]

    def missing(self, name):
        """What a file wants that is not there: whole files, and classes or functions in them."""
        p = self.load(name)
        if not p: return ['a readable file'], []
        files = [n for n in p.packages() if n.lower() not in self.have and n.lower() not in ('core', 'fire')]
        gone = set()
        for top, obj, cls in p.wanted():
            t = self.load(top)
            if not t or cls not in ('Class', 'Function') or (top.lower() in NATIVE and cls != 'Function'): continue
            other = {'unreali': 'unrealshare', 'unrealshare': 'unreali'}.get(top.lower())
            if obj.lower() in t.exportset or (other and self.load(other) and obj.lower() in self.load(other).exportset): continue
            gone.add(top + '.' + obj)
        return files, sorted(gone)

    def line(self, package, cls):
        """The class and everything it is built on, nearest first"""
        out = []
        while cls and len(out) < 40:
            p = self.load(package)
            c = p.cls.get(cls.lower()) if p else None
            if not c:                                            # it may live in the other half of the game
                other = {'unreali': 'unrealshare', 'unrealshare': 'unreali'}.get(package.lower())
                p = self.load(other) if other else None
                c = p.cls.get(cls.lower()) if p else None
                if not c: break
                package = other
            out.append((package, c))
            top, cls = c[1]; package = top or package
        return out

    def value(self, line, name, default=None):
        for package, c in line:
            if name in c[3]:
                v = c[3][name]
                return (v[0] or package, v[1]) if isinstance(v, tuple) else v
        return default

    def monsters(self, package):
        out = []
        for name, _, flags, _ in self.load(package).cls.values():
            line = self.line(package, name); parents = [c[0].lower() for _, c in line]
            if flags & 1 or 'scriptedpawn' not in parents or not self.value(line, 'mesh', (0, 0))[1]: continue
            # Not the peaceful ones. Hunters that ignore the player at first are welcome.
            if self.value(line, 'attitudetoplayer', 1) not in (1, 2, 3, 4) or PEACEFUL & set(parents): continue
            health = self.value(line, 'health', 100)
            if health < 10: continue                             # parts of other creatures
            boss = health >= 4000 or 'boss' in parents[0] or {'queen', 'warlord', 'titan'} & set(parents)
            out.append((name, 1 if boss else 3 if health >= 1000 else 6))
        most = sum(w for _, w in out)
        # A mod with dozens of them should not crowd out the others.
        return [(n, w if w == 1 or most <= 40 else max(3, round(w * 40 / most))) for n, w in out]

    def guns(self, package):
        out = []
        for name, _, flags, own in self.load(package).cls.values():
            line = self.line(package, name); parents = [c[0].lower() for _, c in line]
            if flags & 1 or 'weapon' not in parents or not self.value(line, 'playerviewmesh', (0, 0))[1]: continue
            hurt = 0
            for shot in ('projectileclass', 'altprojectileclass'):
                ref = self.value(line, shot)
                if ref and ref[1]: hurt = max(hurt, self.value(self.line(*ref), 'damage', 0))
            price = min(max(40 + hurt * 0.6, 30), 400) if hurt else 60
            label = own.get('itemname') or re.sub(r'(?<=[a-z0-9])(?=[A-Z])|_', ' ', name)
            label = re.sub(r'\s+', ' ', label.replace(' - ', ' ')).strip() or name
            out.append((name, int(round(price / 5) * 5), label[:1].upper() + label[1:]))
        return out

    def write_block(self, file, key, lines):
        """Replaces, adds or (without lines) takes out what this tool wrote for one mod."""
        path = find_file(self.system, file) or os.path.join(self.system, file)
        text = open(path, encoding='latin1').read() if os.path.exists(path) else (SHOP if file == 'gemdagger.txt' and lines else '')
        new = re.sub(r'(?ms)^; >>> %s\n.*?^; <<< %s\n' % (re.escape(key), re.escape(key)), '', text)
        if lines: new = new.rstrip('\n') + '\n; >>> %s\n%s\n; <<< %s\n' % (key, '\n'.join(lines), key)
        new = new.lstrip('\n')
        # Never empty or gone: the Xbox only notices a list that changed.
        if text and not new.strip(): new = '; nothing listed\n'
        elif lines: new = new.replace('; nothing listed\n', '')
        if new != text: open(path, 'w', encoding='latin1', errors='replace').write(new)

    def listed(self, file):
        path = find_file(self.system, file)
        text = open(path, encoding='latin1').read() if path else SHOP if file == 'gemdagger.txt' else ''
        return {l.split()[1].lower() for l in text.splitlines() if len(l.split()) > 1 and l[0].isdigit()}

    def put(self, files, added):
        for f, src in files.items():
            stem, ext = os.path.splitext(f); folder = subfolder(self.root, FOLDERS[ext])
            if find_file(folder, f) or (ext != '.unr' and ext not in TEXTS and stem in self.have): continue
            if ext == '.int' and find_file(subfolder(self.root, 'System'), f): continue
            dst = os.path.join(folder, os.path.basename(src))
            shutil.copyfile(src, dst); os.chmod(dst, 0o644)
            added.append(os.path.relpath(dst, self.root)); self.know(dst); self.cache.pop(stem, None)

    def campaign(self, key, tmp):
        """Copies the files of a campaign. Nothing of it goes into the shop."""
        _, name, _, archives, wants = next(c for c in CAMPAIGNS if c[0] == key)
        old = self.done.pop(key, [])
        added = [f for f in old if os.path.exists(os.path.join(self.root, f))]
        for file, size, digest, urls, only in archives:
            target = os.path.join(tmp, file)
            if not any(download(u, target, size, digest, name) for u in urls): raise OSError('could not be downloaded')
            into = os.path.join(tmp, 'a'); os.mkdir(into); files = unpack(target, into)
            self.put({f: p for f, p in files.items() if not only or re.match(only, f)}, added)
            shutil.rmtree(into); os.remove(target)
        todo, parts = [], {}
        for line in PORT_FILES.split('\n'):
            if not line: continue
            path, size, digest, keys = line.split('|')
            if key not in keys.split(): continue
            base = re.sub(r'\.part\.\d+$', '', os.path.basename(path)); stem, ext = os.path.splitext(base.lower())
            folder = subfolder(self.root, FOLDERS[ext])
            if find_file(folder, base) or (ext != '.unr' and ext not in TEXTS and stem in self.have): continue
            todo.append((path, base, folder, int(size), digest))
        total, got = sum(t[3] for t in todo), 0
        for i, (path, base, folder, size, digest) in enumerate(todo):
            target = os.path.join(tmp, 'file')
            if not download(PORT + urllib.parse.quote(path), target, size, digest): raise OSError('%s could not be downloaded. Run me again to go on from here' % base)
            got += size
            if sys.stdout.isatty(): print('\r    %s: %d of %d MB ' % (name, got >> 20, total >> 20), end='', flush=True)
            dst = os.path.join(folder, base)
            if '.part.' in path:
                with open(target, 'rb') as a, open(dst + '.new', 'wb' if path.endswith('001') else 'ab') as b: shutil.copyfileobj(a, b)
                if i + 1 == len(todo) or todo[i + 1][1] != base: os.replace(dst + '.new', dst)
                else: continue
            else: shutil.move(target, dst)
            os.chmod(dst, 0o644); added.append(os.path.relpath(dst, self.root)); self.know(dst)
            self.done[key] = added; self.save()                  # so that a second run goes on from here
        if todo and sys.stdout.isatty(): print('\r' + ' ' * 70 + '\r', end='')
        self.done[key] = added; self.save()
        text = 'installed, %d levels' % sum(f.lower().endswith('.unr') for f in added)
        if wants and wants[0] not in self.have: text += '\n%16s%s.' % ('', wants[1])
        return text

    def rules(self, package):
        """Game types and mutators that no .int file tells the menu about"""
        told = ''
        for f in os.listdir(self.system):
            if f.lower().endswith('.int'): told += open(os.path.join(self.system, f), encoding='latin1').read().lower()
        out = []
        for name, _, flags, own in self.load(package).cls.values():
            parents = [c[0].lower() for _, c in self.line(package, name)]
            full = '%s.%s' % (package, name)
            meta = 'Mutator' if 'mutator' in parents[1:] else 'GameInfo' if 'gameinfo' in parents[1:] and not {'deathmatchgame', 'entrygameinfo', 'unrealentry'} & set(parents) else None
            if flags & 1 or not meta or ('name=' + full.lower() + ',') in told: continue
            label = own.get('gamename') or re.sub(r'(?<=[a-z0-9])(?=[A-Z])|_', ' ', name)
            out.append('Object=(Name=%s,Class=Class,MetaClass=Engine.%s,Description="%s")' % (full, meta, label.replace('"', "'").replace(';', ',')))
        return out

    def keep_notes(self, key, into):
        folder = os.path.join(self.root, 'ModNotes')      # the Xbox does not copy the Help folder
        for path in notes(into):
            os.makedirs(folder, exist_ok=True)
            dst = os.path.join(folder, '%s-%s' % (key, os.path.basename(path)))
            shutil.copyfile(path, dst); os.chmod(dst, 0o644)
            name = os.path.relpath(dst, self.root)
            if name not in self.done[key]: self.done[key].append(name)
        self.save()

    def install(self, key, shelf, files, force, kind='both'):
        if key in self.done: self.remove(key, quiet=True)
        added, problems = [], {}
        self.put(files, added)
        packages = [os.path.splitext(os.path.basename(src))[0] for f, src in files.items() if f.endswith('.u')]
        fresh = {os.path.splitext(os.path.basename(f))[0].lower() for f in added if f.endswith('.u')}
        again = True
        while again:                                             # what needs a file that was left out goes too
            again = False
            for name in packages:
                if name in problems or name.lower() not in self.have: continue
                lost, gone = self.missing(name)
                if lost: problems[name] = 'needs %s, which you do not have' % ', '.join(lost[:4])
                elif gone and not force: problems[name] = 'made for another version of Unreal, it wants %s' % ', '.join(gone[:3])
                if name in problems and name.lower() in fresh:
                    self.have.pop(name.lower()); self.cache.pop(name.lower(), None); again = True
        packages = [n for n in packages if n not in problems]
        if files and not packages and problems:
            for f in added: os.remove(os.path.join(self.root, f)); self.have.pop(os.path.splitext(os.path.basename(f))[0].lower(), None)
            return 'left out: ' + '; '.join('%s.u %s' % x if len(problems) > 1 else x[1] for x in list(problems.items())[:3])
        for f in list(added):
            if f.endswith('.u') and os.path.splitext(os.path.basename(f))[0] in problems:
                os.remove(os.path.join(self.root, f)); added.remove(f)
        monsters, guns, rules = [], [], []
        for name in packages: rules += self.rules(name)
        if rules:
            extra = 'MoreMods-%s.int' % key
            open(os.path.join(self.system, extra), 'w', encoding='latin1', errors='replace').write('[Public]\n%s\n' % '\n'.join(rules))
            added.append(os.path.join(os.path.relpath(self.system, self.root), extra))
        old = self.listed('monsters.txt'), self.listed('gemdagger.txt')
        for name in packages if kind in ('both', 'monsters', 'guns', 'maps') or key == 'serpentine' else []:
            monsters += ['%d %s.%s' % (w, name, n) for n, w in self.monsters(name) if ('%s.%s' % (name, n)).lower() not in old[0]]
            guns += ['%d %s.%s %s' % (p, name, n, label) for n, p, label in self.guns(name) if ('%s.%s' % (name, n)).lower() not in old[1]]
        self.write_block('monsters.txt', key, monsters)
        self.write_block('gemdagger.txt', key, guns and ['[%s]' % shelf] + guns)
        self.done[key] = added; self.save()
        text = 'installed, %d new monsters and %d new guns' % (len(monsters), len(guns)) if kind not in ('rules', 'campaign') or guns else 'installed'
        told = sum(open(os.path.join(self.root, f), encoding='latin1').read().lower().count('metaclass=engine.mutator') for f in added if f.lower().endswith('.int'))
        if told: text += ', %d mutators' % told
        if not added: text += ' (its files were already there)'
        return text + ''.join('\n%16swithout %s.u: %s' % ('', n, why) for n, why in problems.items())

    def remove(self, key, quiet=False):
        shared = {f for k, v in self.done.items() if k != key for f in v}
        for f in self.done.pop(key):
            path = os.path.join(self.root, f)
            if f not in shared and os.path.exists(path): os.remove(path)
            stem = os.path.splitext(os.path.basename(f))[0].lower(); self.have.pop(stem, None); self.cache.pop(stem, None)
        for file in ('monsters.txt', 'gemdagger.txt'): self.write_block(file, key, [])
        self.save()
        if not quiet: say('  %-13s removed' % key)

    def save(self): json.dump(self.done, open(self.log, 'w'), indent=1)


def make_227k(root):
    """A copy of the game folder with OldUnreal's 227k patch over it. The first one stays as it is."""
    new = os.path.abspath(root).rstrip('/') + '-227k'
    if os.path.exists(new): sys.exit('%s is there already. Delete it first to make it again.' % new)
    say('Downloading the 227k patch from OldUnreal...')
    with tempfile.TemporaryDirectory() as tmp:
        target = os.path.join(tmp, K_PATCH[0])
        if not download(K_PATCH[3], target, K_PATCH[1], K_PATCH[2], '227k', 'sha256'): sys.exit('It could not be downloaded.')
        say('Copying the game...')
        half = new + '.making'
        if os.path.exists(half): shutil.rmtree(half)
        shutil.copytree(root, half, ignore=lambda d, names: ['Save'] if os.path.abspath(d) == os.path.abspath(root) else [])
        os.makedirs(os.path.join(half, 'Save'), exist_ok=True)
        raw = os.path.join(tmp, 'k')
        with tarfile.open(target) as t:
            wanted = [m for m in t.getmembers() if (m.isdir() or m.isfile()) and not m.name.startswith(('/', '..')) and '/../' not in m.name]
            t.extractall(raw, members=wanted)
        n = 0
        for d, _, names in os.walk(raw):
            rel = os.path.relpath(d, raw); top = rel.split(os.sep)[0].lower()
            if top in ('system64', 'systemarm64', 'compress'): continue
            for f in names:
                ext = os.path.splitext(f)[1].lower()
                if ext in ('.so', '.ini', '.dll', '.exe', '') or f.startswith('lib') or re.search(r'\.so\.|-bin-', f): continue
                folder = half
                for part in ([] if rel == '.' else rel.split(os.sep)): folder = subfolder(folder, part)
                old = find_file(folder, f)
                if old: os.remove(old)
                shutil.copyfile(os.path.join(d, f), os.path.join(folder, f)); n += 1
        # Lists of the first folder were made for it
        os.replace(half, new)
    say('Done: %s, %d files from the patch.' % (new, n))
    say('Install mods into it with:  python3 more-mods.py "%s" ~/Downloads' % new)
    say('On the Xbox, choose it with Change Game Folder.')

def get_fonts(root):
    """The fonts of Unreal Tournament's display, which OldUnreal's 227k patch brings along"""
    folder = subfolder(root, 'Textures'); name = 'LadderFonts.utx'
    if find_file(folder, name): return say('%s is there already.' % name)
    say('Downloading the 227k patch from OldUnreal, for one file in it...')
    with tempfile.TemporaryDirectory() as tmp:
        target = os.path.join(tmp, K_PATCH[0])
        if not download(K_PATCH[3], target, K_PATCH[1], K_PATCH[2], '227k', 'sha256'): sys.exit('It could not be downloaded.')
        with tarfile.open(target) as t:
            for m in t:
                if m.isfile() and os.path.basename(m.name).lower() == name.lower():
                    dst = os.path.join(folder, name)
                    with t.extractfile(m) as a, open(dst + '.new', 'wb') as b: shutil.copyfileobj(a, b)
                    os.replace(dst + '.new', dst); os.chmod(dst, 0o644)
                    return say('Done. Now choose "Get new files from server" on the Xbox.')
    sys.exit('It was not in there.')

def contents(archive):
    """The names of what is in an archive, without unpacking it if that is possible"""
    if is_zip(archive):
        with zipfile.ZipFile(archive) as z: names = z.namelist()
    else:
        with tempfile.TemporaryDirectory() as tmp: return list(unpack(archive, tmp))
    if any(n.lower().endswith(ARCHIVES) for n in names):
        with tempfile.TemporaryDirectory() as tmp: return list(unpack(archive, tmp)) + names
    return names

def recognise(archive):
    names = [os.path.basename(n.replace('\\', '/')).lower() for n in contents(archive)]
    for mod in BY_HAND:
        if any(re.match(mod[4], n) for n in names): return mod
    return None

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    remove, force = '--remove' in sys.argv, '--force' in sys.argv
    if not args:
        say(__doc__)
        for m in MODS: say('  %s %-13s %s  %5d KB  %s' % ('*' if m[3] else ' ', m[0], m[5], m[6] // 1024, m[4]))
        say('\n  * = recommended. "%s" and "campaigns" stand for all of them.\n\nCampaigns' % 'recommended')
        for c in CAMPAIGNS: say('    %-13s %s, %s' % (c[0], c[1], c[2]))
        say('\nTo download with the browser. Then run me with the folder they are in.')
        for m in BY_HAND: say('    %s: %s\n        %s' % (m[1], m[2], m[3]))
        return
    root = args.pop(0)
    if not os.path.isdir(root) or not any(f.lower() == 'system' for f in os.listdir(root)):
        sys.exit('There is no System folder in %s. Point me at the Unreal Gold folder.' % root)
    if '--227k' in sys.argv: return make_227k(root)
    if '--fonts' in sys.argv: return get_fonts(root)
    game = Game(root)
    if remove:
        for key in (list(game.done) if args == ['all'] else args):
            if key in game.done: game.remove(key)
            else: say('  %-13s is not installed. Installed: %s' % (key, ', '.join(game.done) or 'nothing'))
        say('\nThe Xbox keeps its own copy of these files, but without the lists it no longer uses them.'); return
    known, jobs = {m[0]: m for m in MODS}, []
    stories = [c[0] for c in CAMPAIGNS]
    for a in args or ['recommended']:
        if a == 'recommended': jobs += [(m[0], m, None) for m in MODS if m[3]]
        elif a == 'campaigns': jobs += [(k, None, None) for k in stories]
        elif a in known: jobs.append((a, known[a], None))
        elif a in stories: jobs.append((a, None, None))
        elif os.path.isfile(a): jobs.append((None, None, a))
        elif os.path.isdir(a):
            found = 0
            for f in sorted(os.listdir(a)):
                path = os.path.join(a, f)
                if not f.lower().endswith(ARCHIVES) or not os.path.isfile(path): continue
                try: hand = recognise(path)
                except Exception: continue
                if hand: jobs.append((None, None, path)); found += 1
            if not found: sys.exit('None of the mods I know is in %s. Give me the file itself to install another one.' % a)
        else: sys.exit('I do not know "%s". Run me without anything to see the list.' % a)
    if not seven_zip() and any(not (f or (m[8] if m else '.zip')).lower().endswith(('.zip', '.u', '.umod')) for _, m, f in jobs):
        sys.exit('Some of these are .7z files. Please run this first:  sudo apt install p7zip-full unar')
    failed = 0
    if any(not m and not f for _, m, f in jobs) and not find_file(subfolder(root, 'Textures'), 'LadderFonts.utx'):
        say('Campaigns made for Unreal Tournament show their text with its fonts. To get them:  python3 more-mods.py "%s" --fonts\n' % root)
    for key, mod, file in jobs:
        with tempfile.TemporaryDirectory(dir=root) as tmp:
            hand = None
            try:
                if not mod and not file: result = game.campaign(key, tmp)
                else:
                    if mod:
                        file = os.path.join(tmp, mod[8])
                        if not fetch(mod, file): raise OSError('could not be downloaded')
                    else:
                        hand = recognise(file) if file.lower().endswith(ARCHIVES) else None
                        key = hand[0] if hand else re.sub(r'\W+', '-', os.path.splitext(os.path.basename(file))[0]).lower()
                    into = os.path.join(tmp, 'x'); os.mkdir(into); files = unpack(file, into)
                    shelf = mod[2] if mod else hand[1] if hand else os.path.splitext(os.path.basename(file))[0].replace('_', ' ')
                    kind = mod[1] if mod else hand[5] if hand else 'both'
                    result = game.install(key, shelf, files, force or kind == 'campaign', kind) if files else 'left out: nothing for Unreal in it'
                    if key in game.done: game.keep_notes(key, into)
            except Exception as e: result = 'left out: %s' % e
        failed += result.startswith('left out'); say('  %-13s %s' % (key or os.path.basename(file), result))
    if any(key == k and k in game.done for key, _, _ in jobs for k in MAPS): say('\nThe levels are under New Game, Any level.')
    say('\n%d of %d installed.' % (len(jobs) - failed, len(jobs)))
    if failed < len(jobs): say('Now choose "Get new files from server" on the Xbox.')

if __name__ == '__main__': main()
