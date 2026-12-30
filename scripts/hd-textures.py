#!/usr/bin/env python3
"""Turns an HD texture pack made for Unreal 227 (.utx files) into replacement pictures that
Surreal X reads with Unreal Gold 226b.

    python3 hd-textures.py

is enough: it looks for your Unreal Gold folder and for the pack you downloaded, and asks before
it does anything. The pack can still be the .zip, .7z or .rar file it came as. To name them
yourself:

    python3 hd-textures.py  <the pack: a file or a folder>  <Unreal Gold folder>

Packs of .dds files for the DirectX 11 renderer work as well.

The game's own files are only read, never changed. The pictures go to
    <Unreal Gold folder>/Textures/<Package>/<Group>/<Name>.dds
and --remove takes them away again.

Options:
    --size 1024     largest picture kept: 512, 1024, 2048 or 4096
    --dry-run       only show what would be done
    --remove        delete the pictures this program made earlier
"""
import argparse, mmap, os, re, shutil, struct, subprocess, sys, zipfile

# Texture formats as the engine numbers them
P8, RGB8, BGRA8, BC1, BC2, BC3, BC4, BC5, BC7 = 0, 4, 5, 3, 6, 7, 8, 10, 12
BLOCK = {BC1: 8, BC2: 16, BC3: 16, BC4: 8, BC5: 16, BC7: 16}
NAMES = {P8: 'P8', RGB8: 'RGB8', BGRA8: 'BGRA8', BC1: 'BC1', BC2: 'BC2', BC3: 'BC3', BC4: 'BC4', BC5: 'BC5', BC7: 'BC7'}
LIST = 'hd-textures-list.txt'


class Package:
    def __init__(self, path):
        self.path = path
        self.file = open(path, 'rb')
        try:
            self.d = mmap.mmap(self.file.fileno(), 0, access=mmap.ACCESS_READ)
        except ValueError:
            self.file.close()
            raise ValueError('empty file')
        d = self.d
        if len(d) < 64 or d[:4] != b'\xc1\x83\x2a\x9e':
            raise ValueError('not an Unreal package')
        self.ver, _, _, nc, no, ec, eo, ic, io = struct.unpack_from('<HHIIIIIII', d, 4)
        self.names, p = [], no
        for _ in range(nc):
            if self.ver < 64:
                e = d.find(b'\0', p)
                n, p = d[p:e], e + 1
            else:
                l, p = self.index(p)
                n, p = d[p:p + max(l - 1, 0)], p + l
            self.names.append(n.decode('latin1'))
            p += 4
        self.imports, p = [], io
        for _ in range(ic):
            _, p = self.index(p)
            _, p = self.index(p)
            p += 4
            n, p = self.index(p)
            self.imports.append(self.names[n])
        self.exports, p = [], eo
        for _ in range(ec):
            cls, p = self.index(p)
            _, p = self.index(p)
            outer = struct.unpack_from('<i', d, p)[0]
            n, p = self.index(p + 4)
            flags = struct.unpack_from('<I', d, p)[0]
            size, p = self.index(p + 4)
            offset = 0
            if size > 0:
                offset, p = self.index(p)
            self.exports.append((cls, outer, self.names[n], flags, size, offset))

    def close(self):
        self.d.close()
        self.file.close()

    def index(self, p):
        d = self.d
        b = d[p]; p += 1
        negative, v = b & 0x80, b & 0x3f
        if b & 0x40:
            shift = 6
            while True:
                b = d[p]; p += 1
                v |= (b & 0x7f) << shift
                shift += 7
                if not b & 0x80 or shift > 34:
                    break
        return (-v if negative else v), p

    def class_name(self, ref):
        if ref < 0:
            return self.imports[-ref - 1]
        return self.exports[ref - 1][2] if ref > 0 else 'Class'

    def path_of(self, i):
        e = self.exports[i]
        parts, outer, guard = [e[2]], e[1], 0
        while outer > 0 and guard < 16:
            parts.append(self.exports[outer - 1][2])
            outer = self.exports[outer - 1][1]
            guard += 1
        return parts[::-1]

    def properties(self, p, end):
        """The simple values stored with an object, and where its own data starts."""
        d, out = self.d, {}
        while p < end:
            n, p = self.index(p)
            name = self.names[n].lower()
            if name == 'none':
                return out, p
            info = d[p]; p += 1
            kind, code = info & 15, (info >> 4) & 7
            if kind == 10:
                _, p = self.index(p)
            if code < 5: size = (1, 2, 4, 12, 16)[code]
            elif code == 5: size = d[p]; p += 1
            elif code == 6: size = struct.unpack_from('<H', d, p)[0]; p += 2
            else: size = struct.unpack_from('<I', d, p)[0]; p += 4
            if kind == 3:
                out[name] = bool(info & 128)
                continue
            if info & 128:
                b = d[p]
                p += 1 if b < 128 else 2 if b & 0xc0 == 0x80 else 4
            if kind == 1: out[name] = d[p]
            elif kind == 2: out[name] = struct.unpack_from('<i', d, p)[0]
            elif kind == 5: out[name] = self.index(p)[0]
            p += size
        raise ValueError('object data ends early')

    def mips(self, p, end, offsets):
        d, out = self.d, []
        count = d[p]; p += 1
        if count > 16:
            raise ValueError('strange number of sizes')
        for _ in range(count):
            if offsets:
                p += 4
            size, p = self.index(p)
            if size < 0 or p + size + 10 > end:
                raise ValueError('picture data ends early')
            at = p
            w, h = struct.unpack_from('<II', d, p + size)
            p += size + 10
            if not 0 < w <= 16384 or not 0 < h <= 16384:
                raise ValueError('strange picture size')
            out.append((w, h, at, size))
        return out, p

    def textures(self):
        for i, e in enumerate(self.exports):
            if e[4] > 0 and self.class_name(e[0]).lower() == 'texture' and not e[3] & 0x02000000:
                yield i

    def texture(self, i):
        e = self.exports[i]
        p, end = e[5], e[5] + e[4]
        props, p = self.properties(p, end)
        plain, p = self.mips(p, end, self.ver >= 63)
        packed = []
        if props.get('bhascomp') and p < end:
            packed, p = self.mips(p, end, self.ver >= 68)
        return props, plain, packed

    def palette(self, ref):
        if ref <= 0:
            return None
        e = self.exports[ref - 1]
        _, p = self.properties(e[5], e[5] + e[4])
        count, p = self.index(p)
        return self.d[p:p + count * 4] if count == 256 else None


def block_size(fmt, w, h):
    return max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * BLOCK[fmt]


def find_format(d, mips, stated):
    """The compression, going by the amount of data and what the blocks look like."""
    w, h, at, size = mips[0]
    if size == w * h:
        # One byte per pixel: palette, or one of the 16 byte block formats
        if stated == P8:
            return P8
        step = max(16, (size // 16 // 400) * 16)
        blocks = [d[q:q + 8] for q in range(at, at + size - 15, step)]
        bc3 = sum(b[:2] in (b'\xff\xff', b'\x00\xff', b'\xff\x00') and b[2:] in (b'\0' * 6, b'\xff' * 6) and b != b'\xff' * 8 for b in blocks)
        solid = sum(b in (b'\xff' * 8, b'\0' * 8) for b in blocks)
        if bc3 * 3 > len(blocks):
            return BC3
        if (bc3 + solid) * 3 > len(blocks):
            return BC2 if stated == BC2 else BC3 if stated == BC3 else BC2
        return stated if stated in (BC2, BC3, BC5, BC7) else BC7
    if size == w * h * 4:
        return BGRA8
    if size == w * h * 3:
        return RGB8
    if size == block_size(BC1, w, h):
        return BC4 if stated == BC4 else BC1
    if size == block_size(BC3, w, h):
        return stated if stated in (BC2, BC3, BC5, BC7) else BC3
    return None


def expand(fmt, data, palette):
    if fmt == BGRA8:
        return data
    if fmt == RGB8:
        out = bytearray(len(data) // 3 * 4)
        out[0::4], out[1::4], out[2::4] = data[0::3], data[1::3], data[2::3]
        out[3::4] = b'\xff' * (len(data) // 3)
        return bytes(out)
    # Colour 0 is the see-through one wherever a surface is cut out
    out = bytearray(len(data) * 4)
    for channel, source in ((0, 2), (1, 1), (2, 0)):
        out[channel::4] = data.translate(bytes(palette[source::4]))
    out[3::4] = data.translate(b'\0' + b'\xff' * 255)
    return bytes(out)


def dds_header(fmt, w, h, count):
    codes = {BC1: b'DXT1', BC2: b'DXT3', BC3: b'DXT5', BC4: b'ATI1', BC5: b'ATI2', BC7: b'DX10'}
    if fmt in codes:
        linear = block_size(fmt, w, h)
        pixel = struct.pack('<II4sIIIII', 32, 4, codes[fmt], 0, 0, 0, 0, 0)
        flags = 0xA1007
    else:
        linear = w * 4
        pixel = struct.pack('<IIIIIIII', 32, 0x41, 0, 32, 0xff0000, 0xff00, 0xff, 0xff000000)
        flags = 0x2100F
    head = b'DDS ' + struct.pack('<IIIIIII', 124, flags, h, w, linear, 0, count) + b'\0' * 44 + pixel
    head += struct.pack('<IIIII', 0x401008, 0, 0, 0, 0)
    if fmt == BC7:
        head += struct.pack('<IIIII', 98, 3, 0, 1, 0)
    return head


def subfolder(folder, name):
    """The folder of that name, in whatever capitals it has."""
    for entry in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if entry.lower() == name.lower() and os.path.isdir(os.path.join(folder, entry)):
            return os.path.join(folder, entry)
    return os.path.join(folder, name)


def game_packages(game):
    found = {}
    for sub in ('Textures', 'System'):
        folder = subfolder(game, sub)
        for entry in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
            stem, ext = os.path.splitext(entry)
            if ext.lower() in ('.utx', '.u'):
                found.setdefault(stem.lower(), os.path.join(folder, entry))
    return found


def remove(textures):
    path, count = os.path.join(textures, LIST), 0
    if not os.path.exists(path):
        print('Nothing to remove.')
        return
    folders = set()
    for line in open(path, encoding='utf-8'):
        target = os.path.normpath(os.path.join(textures, line.strip()))
        if line.strip() and target.startswith(os.path.normpath(textures) + os.sep) and target.lower().endswith('.dds') and os.path.isfile(target):
            os.remove(target)
            count += 1
            folder = os.path.dirname(target)
            while folder != os.path.normpath(textures):
                folders.add(folder)
                folder = os.path.dirname(folder)
    for folder in sorted(folders, key=len, reverse=True):
        try:
            os.rmdir(folder)
        except OSError:
            pass
    os.remove(path)
    print('Removed %d pictures. The game has its original textures again.' % count)


ARCHIVES = ('.zip', '.7z', '.rar', '.001')


def is_game(folder):
    system = subfolder(folder, 'System')
    if not os.path.isdir(system) or not os.path.isdir(subfolder(folder, 'Textures')):
        return False
    return any(f.lower() == 'unrealshare.u' for f in os.listdir(system))


def look_around(want_file, want_folder, places, depth):
    """Files and folders below some places that look like what is wanted."""
    found = []
    for place in places:
        place = os.path.realpath(os.path.expanduser(place))
        for root, folders, files in os.walk(place):
            level = root[len(place):].count(os.sep)
            if root != place and want_folder(root, files) and root not in found:
                found.append(root)
                folders[:] = []
                continue
            found += [os.path.join(root, f) for f in files if want_file(f) and os.path.join(root, f) not in found]
            folders[:] = [f for f in sorted(folders) if not f.startswith('.') and f not in ('snap', 'node_modules')] if level < depth else []
    return found


def find_games():
    return look_around(lambda f: False, lambda root, files: is_game(root), ['~', '/media', '/mnt', '/srv'], 4)


def find_packs(games):
    outside = [os.path.realpath(g) + os.sep for g in games]

    def folder(root, files):
        if any((os.path.realpath(root) + os.sep).startswith(g) for g in outside):
            return False
        return sum(f.lower().endswith('.utx') for f in files) >= 5

    def file(name):
        low = name.lower()
        return low.endswith(ARCHIVES) and 'unreal' in low and re.search(r'hd|textur|s3tc|4k', low) and 'tournament' not in low and 'ut99' not in low
    return look_around(file, folder, ['~/Downloads', '~/Desktop', '~'], 3)


def choose(question, options, typed):
    """Asks which one is meant. Enter takes the first."""
    print()
    print(question)
    for number, option in enumerate(options, 1):
        print('  %d) %s' % (number, option))
    while True:
        answer = input('Number, or %s: ' % typed if options else '%s: ' % typed.capitalize()).strip().strip('\'"')
        if options and answer == '':
            return options[0]
        if answer.isdigit() and 1 <= int(answer) <= len(options):
            return options[int(answer) - 1]
        path = os.path.expanduser(answer.replace('file://', '').replace('\\ ', ' '))
        if answer and os.path.exists(path):
            return path
        print('That is not there. Please try again.')


def unpack(archive):
    """Unpacks next to the archive, where there is most likely to be room."""
    target = os.path.splitext(archive)[0] + ' (unpacked)'
    free, size = shutil.disk_usage(os.path.dirname(os.path.realpath(archive))).free, os.path.getsize(archive)
    if free < size * 2:
        print('Unpacking needs about %.1f GB of free space, and there are %.1f GB.' % (size * 2 / 1e9, free / 1e9))
        return None
    print('Unpacking %s (this can take some minutes)...' % os.path.basename(archive), flush=True)
    if archive.lower().endswith('.zip'):
        try:
            with zipfile.ZipFile(archive) as z:
                z.extractall(target)
            return target
        except (zipfile.BadZipFile, NotImplementedError):
            pass
    for tool, command in (('7zz', ['x', '-y', '-o' + target, archive]), ('7z', ['x', '-y', '-o' + target, archive]), ('unar', ['-o', target, archive])):
        if shutil.which(tool):
            done = subprocess.run([tool] + command, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
            if done.returncode == 0:
                return target
    shutil.rmtree(target, ignore_errors=True)
    print('It could not be unpacked. This program usually helps:')
    print('    sudo apt install p7zip-full p7zip-rar')
    print('Then run this again.')
    return None


def loose_pictures(pack, textures, originals, args):
    """A pack of .dds files already has the right form. Copies those the game can use, without the
    sizes that are larger than asked for."""
    made, total, other = [], 0, 0
    for root, _, names in os.walk(pack):
        for name in names:
            low = name.lower()
            if not low.endswith('.dds'):
                continue
            path = os.path.join(root, name)
            parts = os.path.relpath(path, pack).split(os.sep)
            at = [i for i, part in enumerate(parts[:-1]) if part.lower() in originals]
            if not at or low.count('.') > 1:
                other += 1
                continue
            with open(path, 'rb') as f:
                data = f.read()
            if len(data) < 128 or data[:4] != b'DDS ':
                other += 1
                continue
            h, w = struct.unpack_from('<II', data, 12)
            count = max(struct.unpack_from('<I', data, 28)[0], 1)
            code, bits = data[84:88], struct.unpack_from('<I', data, 88)[0]
            start = 148 if code == b'DX10' else 128
            unit = 8 if code in (b'DXT1', b'ATI1', b'BC4U') else 16
            while count > 1 and max(w, h) > args.size:
                start += w * h * (bits // 8) if code == b'\0\0\0\0' else max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * unit
                w, h, count = max(w // 2, 1), max(h // 2, 1), count - 1
            head = bytearray(data[:148 if code == b'DX10' else 128])
            linear = w * (bits // 8) if code == b'\0\0\0\0' else max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * unit
            struct.pack_into('<IIII', head, 12, h, w, linear, 0)
            struct.pack_into('<I', head, 28, count)
            package = os.path.splitext(os.path.basename(originals[parts[at[-1]].lower()]))[0]
            target = os.path.join(package, *parts[at[-1] + 1:])
            if not args.dry_run:
                full = os.path.join(textures, target)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, 'wb') as out:
                    out.write(head + data[start:])
            made.append(target.replace(os.sep, '/'))
            total += len(head) + len(data) - start
            if len(made) % 250 == 0:
                print('%d pictures so far' % len(made), flush=True)
    if made and not args.dry_run:
        remember(textures, made)
    print()
    print('%s %d HD pictures, %.0f MB in all.' % ('Would copy' if args.dry_run else 'Copied', len(made), total / 1e6))
    if other:
        print('%d other pictures are not for this game or not used by it.' % other)
    if made and not args.dry_run:
        print(NEXT)
    return 0


NEXT = 'Now start Surreal X and choose "Get new files from server". That is all.'


def remember(textures, made):
    listing = os.path.join(textures, LIST)
    before = open(listing, encoding='utf-8').read().split('\n') if os.path.exists(listing) else []
    with open(listing, 'w', encoding='utf-8') as out:
        out.write('\n'.join(sorted(set(filter(None, before)) | set(made))) + '\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('pack', nargs='?')
    parser.add_argument('game', nargs='?')
    parser.add_argument('--size', type=int, default=1024, choices=(512, 1024, 2048, 4096))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--remove', action='store_true')
    args = parser.parse_args()
    if args.remove:
        args.game = args.game or args.pack
    asked = False
    if not args.game and args.pack and is_game(os.path.expanduser(args.pack)):
        args.pack, args.game = None, args.pack
    if not args.game:
        print('Looking for Unreal Gold...', flush=True)
        games = find_games()
        if len(games) == 1:
            args.game = games[0]
            print('Found it: ' + args.game)
        elif sys.stdin.isatty():
            args.game, asked = choose('Which one is your Unreal Gold folder?' if games else 'I could not find it.', games, 'type or drop the Unreal Gold folder here'), True
        else:
            print('Please name the pack and the game folder. See --help.')
            return 1
    game = os.path.expanduser(args.game)
    if not is_game(game):
        print('That does not look like the Unreal Gold folder (no System and Textures in it): ' + game)
        return 1
    textures = subfolder(game, 'Textures')
    if args.remove:
        remove(textures)
        return 0
    if not args.pack:
        if not sys.stdin.isatty():
            print('Please name the pack and the game folder. See --help.')
            return 1
        print('Looking for texture packs...', flush=True)
        packs = find_packs([game])
        if not packs:
            print()
            print('No pack found. A good one for the Xbox is "Unreal Gold HD LE" (about 2 GB) for Unreal 227, from')
            print('    https://sites.google.com/view/unrealhdtextures/download-hd-textures')
            print('Download it, leave it in your Downloads folder, and run this again.')
        args.pack, asked = choose('Which pack?' if packs else 'Or, if you have it somewhere else:', packs, 'type or drop the pack here'), True
    pack = os.path.realpath(os.path.expanduser(args.pack))
    if not os.path.exists(pack):
        print('There is nothing by that name: ' + pack)
        return 1
    if (pack + os.sep).startswith(os.path.realpath(game) + os.sep):
        print('Please keep the pack in a folder of its own, outside the game.')
        return 1
    if asked and not args.dry_run:
        print()
        print('Pack:  ' + pack)
        print('Game:  ' + game)
        print('Pictures up to %d x %d. The game\'s own files stay as they are.' % (args.size, args.size))
        if input('Start? [Y/n] ').strip().lower() not in ('', 'y', 'yes'):
            return 1

    temporary = None
    if os.path.isfile(pack):
        temporary = unpack(pack)
        if not temporary:
            return 1
        pack = temporary
    try:
        return convert(pack, game, textures, args)
    finally:
        if temporary:
            shutil.rmtree(temporary, ignore_errors=True)


def convert(pack, game, textures, args):
    files = sorted(os.path.join(root, f) for root, _, names in os.walk(pack) for f in names if f.lower().endswith(('.utx', '.u')))
    originals = game_packages(game)
    if not files:
        if any(f.lower().endswith('.dds') for _, _, names in os.walk(pack) for f in names):
            return loose_pictures(pack, textures, originals, args)
        inside = [os.path.join(root, f) for root, _, names in os.walk(pack) for f in names if f.lower().endswith(ARCHIVES)]
        if len(inside) == 1 and not args.dry_run:
            deeper = unpack(inside[0])
            if deeper:
                try:
                    return convert(deeper, game, textures, args)
                finally:
                    shutil.rmtree(deeper, ignore_errors=True)
            return 1
        print('There are no .utx or .dds files in there.')
        return 1

    made, total, unknown, small, failed, single = [], 0, 0, 0, [], 0
    formats = {}
    for number, path in enumerate(files, 1):
        package = os.path.splitext(os.path.basename(path))[0]
        if package.lower() not in originals:
            print('[%d/%d] %-20s not part of this game, skipped' % (number, len(files), package))
            continue
        try:
            old = Package(originals[package.lower()])
            new = Package(path)
        except Exception as e:
            print('[%d/%d] %-20s cannot be read: %s' % (number, len(files), package, e))
            failed.append(package)
            continue
        folder = os.path.splitext(os.path.basename(originals[package.lower()]))[0]

        by_path, by_name = {}, {}
        for i in old.textures():
            parts = old.path_of(i)
            by_path['.'.join(parts).lower()] = i
            by_name.setdefault(parts[-1].lower(), []).append(i)

        count, size_here = 0, 0
        for i in new.textures():
            parts = new.path_of(i)
            match = by_path.get('.'.join(parts).lower())
            if match is None:
                same = by_name.get(parts[-1].lower(), [])
                match = same[0] if len(same) == 1 else None
            if match is None:
                unknown += 1
                continue
            try:
                props, plain, packed = new.texture(i)
                old_props, old_plain, old_packed = old.texture(match)
                if packed:
                    mips, stated = packed, props.get('compformat', BC1)
                else:
                    mips, stated = plain, props.get('format', P8)
                old_best = max([m[0] for m in old_plain + old_packed] or [0])
                if not mips or mips[0][0] <= old_best:
                    small += 1
                    continue
                fmt = find_format(new.d, mips, stated)
                if fmt is None:
                    raise ValueError('format %d with %d bytes for %dx%d' % (stated, mips[0][3], mips[0][0], mips[0][1]))
                palette = new.palette(props.get('palette', 0)) if fmt == P8 else None
                if fmt == P8 and not palette:
                    raise ValueError('no palette')

                # Uncompressed pictures take four to eight times the room
                limit = args.size if fmt in BLOCK else max(args.size // 2, 512)
                keep = [m for m in mips if max(m[0], m[1]) <= limit] or [mips[-1]]
                if len(keep) == 1:
                    single += 1
                chain, w, h = [], keep[0][0], keep[0][1]
                for m in keep:
                    expected = block_size(fmt, w, h) if fmt in BLOCK else w * h * {P8: 1, RGB8: 3, BGRA8: 4}[fmt]
                    if (m[0], m[1]) != (w, h) or m[3] != expected:
                        break
                    chain.append(m)
                    if w == 1 and h == 1:
                        break
                    w, h = max(w // 2, 1), max(h // 2, 1)
                if not chain or chain[0][0] <= old_best and len(chain) > 1:
                    small += 1
                    continue

                target = os.path.join(folder, *old.path_of(match)) + '.dds'
                kind = fmt if fmt in BLOCK else BGRA8
                data = [dds_header(kind, chain[0][0], chain[0][1], len(chain))]
                for m in chain:
                    raw = new.d[m[2]:m[2] + m[3]]
                    data.append(raw if fmt in BLOCK else expand(fmt, raw, palette))
                data = b''.join(data)
                if not args.dry_run:
                    full = os.path.join(textures, target)
                    os.makedirs(os.path.dirname(full), exist_ok=True)
                    with open(full + '.tmp', 'wb') as out:
                        out.write(data)
                    os.replace(full + '.tmp', full)
                made.append(target.replace(os.sep, '/'))
                formats[NAMES[fmt]] = formats.get(NAMES[fmt], 0) + 1
                count += 1
                size_here += len(data)
            except (ValueError, IndexError, struct.error) as e:
                failed.append('%s.%s: %s' % (package, '.'.join(parts), e))
        total += size_here
        old.close()
        new.close()
        print('[%d/%d] %-20s %4d pictures, %6.1f MB' % (number, len(files), package, count, size_here / 1e6))

    if made and not args.dry_run:
        remember(textures, made)

    print()
    print('%s %d HD pictures, %.0f MB in all (%s).' % ('Would make' if args.dry_run else 'Made', len(made), total / 1e6,
          ', '.join('%d %s' % (n, f) for f, n in sorted(formats.items())) or 'none'))
    if small:
        print('%d were no larger than the originals and left out.' % small)
    if unknown:
        print('%d are not in this version of the game and left out.' % unknown)
    if single > 10:
        print('%d have no smaller copies and may sparkle in the distance.' % single)
    if failed:
        print('%d could not be converted:' % len(failed))
        for line in failed[:12]:
            print('   ' + line)
    if not made:
        print('If this is an HD pack, please send me what is printed above and one of its smaller .utx files.')
    elif not args.dry_run:
        print(NEXT)
    return 0


if __name__ == '__main__':
    sys.exit(main())
