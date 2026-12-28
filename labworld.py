"""Writes the level.dat of a fresh, normal test world, taking the other settings from an existing save (which is only read)."""
import gzip
import struct

NUM = {1: '>b', 2: '>h', 3: '>i', 4: '>q', 5: '>f', 6: '>d'}


class Reader:
    def __init__(self, data):
        self.d, self.i = data, 0

    def num(self, f):
        v = struct.unpack_from(f, self.d, self.i)[0]
        self.i += struct.calcsize(f)
        return v

    def text(self):
        n = self.num('>H')
        self.i += n
        return self.d[self.i - n:self.i]

    def value(self, t):
        if t in NUM:
            return self.num(NUM[t])
        if t == 8:
            return self.text()
        if t in (7, 11, 12):
            f = {7: '>b', 11: '>i', 12: '>q'}[t]
            return [self.num(f) for _ in range(self.num('>i'))]
        if t == 9:
            kind, n = self.num('>b'), self.num('>i')
            return kind, [self.value(kind) for _ in range(n)]
        out = {}
        while (kind := self.num('>b')):
            name = self.text()
            out[name] = (kind, self.value(kind))
        return out


def write(t, v):
    if t in NUM:
        return struct.pack(NUM[t], v)
    if t == 8:
        return struct.pack('>H', len(v)) + v
    if t in (7, 11, 12):
        return struct.pack('>i', len(v)) + b''.join(struct.pack({7: '>b', 11: '>i', 12: '>q'}[t], x) for x in v)
    if t == 9:
        return struct.pack('>bi', v[0], len(v[1])) + b''.join(write(v[0], x) for x in v[1])
    return b''.join(struct.pack('>b', k) + write(8, n) + write(k, x) for n, (k, x) in v.items()) + b'\0'


def fresh(source, target, seed):
    r = Reader(gzip.decompress(source.read_bytes()))
    r.num('>b')
    r.text()
    root = r.value(10)
    data = root[b'Data'][1]
    gen = data[b'WorldGenSettings'][1]
    gen[b'seed'] = (4, seed)
    gen[b'generate_features'] = (1, 1)
    gen[b'dimensions'][1][b'minecraft:overworld'][1][b'generator'] = (10, {
        b'type': (8, b'minecraft:noise'), b'settings': (8, b'minecraft:overworld'),
        b'biome_source': (10, {b'type': (8, b'minecraft:multi_noise'), b'preset': (8, b'minecraft:overworld')})})
    data.pop(b'Player', None)
    data[b'LevelName'] = (8, b'City Lab')
    data[b'allowCommands'] = (1, 1)
    data[b'GameType'] = (3, 1)
    data[b'initialized'] = (1, 0)
    target.write_bytes(gzip.compress(b'\x0a\0\0' + write(10, root)))