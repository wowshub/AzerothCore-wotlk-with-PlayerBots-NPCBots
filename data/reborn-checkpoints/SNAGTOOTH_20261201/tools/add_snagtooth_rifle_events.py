"""Append rifle muzzle and timing events to the exact SNAGFIT1B Snagtooth M2."""
from pathlib import Path
from hashlib import sha256
import struct

src = Path('workfix/snagtooth_20261201/Patch-YJ.mpq/custom/snagtooth/snagtooth.m2')
dst = Path('workfix/snagtooth_20261201/SNAGFIT1C/sn agtooth.m2'.replace(' ', ''))
old = src.read_bytes()
assert old[:4] == b'MD20'

def pair(data, offset):
    return struct.unpack_from('<II', data, offset)

def records(data, field, size):
    count, start = pair(data, field)
    assert 0 <= start <= len(data) and start + count * size <= len(data)
    return [data[start+i*size:start+(i+1)*size] for i in range(count)]

seq = records(old, 28, 64)
names = {struct.unpack_from('<H', rec)[0]: i for i, rec in enumerate(seq)}
assert len(seq) == 121 and names[49] == 111 and names[106] == 101
assert struct.unpack_from('<I', seq[names[49]], 4)[0] == 1233
assert struct.unpack_from('<I', seq[names[106]], 4)[0] == 900
attachments = records(old, 240, 40)
lookup = [struct.unpack('<H', entry)[0] for entry in records(old, 248, 2)]
events = records(old, 256, 36)
assert len(attachments) == 24 and len(lookup) == 35 and len(events) == 34
assert not {event[:4] for event in events}.intersection({b'$BWR', b'$BWP'})
right = attachments[lookup[1]]
assert struct.unpack_from('<IH', right) == (1, 103)
assert struct.unpack_from('<H', right, 4)[0] == 103

out = bytearray(old)
def append(payload, alignment=16):
    out.extend(bytes(-len(out) % alignment))
    start = len(out)
    out.extend(payload)
    return start

def replace_array(field, payload, count):
    struct.pack_into('<II', out, field, count, append(payload))

# Native rifle event routing reads socket 36 before releasing the projectile.
# Bone 103 is the model's right hand; preserve its attachment animation track.
socket = bytearray(right)
struct.pack_into('<I', socket, 0, 36)
struct.pack_into('<f', socket, 8, struct.unpack_from('<f', right, 8)[0] + 0.18)
attachments.append(bytes(socket))
lookup.extend([0xffff] * (37 - len(lookup)))
lookup[36] = len(attachments) - 1
replace_array(240, b''.join(attachments), len(attachments))
replace_array(248, struct.pack('<%dH' % len(lookup), *lookup), len(lookup))

def timed_event(tag, anim, millis):
    assert 0 < millis < struct.unpack_from('<I', seq[names[anim]], 4)[0]
    table = bytearray(8 * len(seq))
    struct.pack_into('<II', table, names[anim]*8, 1, append(struct.pack('<I', millis), 4))
    table_offset = append(table)
    # Event position and bone use the same authored right-hand socket.
    return (tag + struct.pack('<II', 0, 103) + right[8:20]
            + struct.pack('<HhII', 0, -1, len(seq), table_offset))

# Use the same release event family as the accepted Murloc hunter repair.
# Both events are sequence-specific; unrelated animations remain untouched.
events.append(timed_event(b'$BWP', 106, 430))
events.append(timed_event(b'$BWR', 49, 615))
replace_array(256, b''.join(events), len(events))

assert out[:28] == old[:28]
assert records(out, 28, 64) == seq
assert records(out, 44, 88) == records(old, 44, 88)
assert records(out, 240, 40)[:-1] == records(old, 240, 40)
assert records(out, 256, 36)[:-2] == records(old, 256, 36)
assert struct.unpack_from('<H', out, pair(out, 248)[1] + 36*2)[0] == 24
assert len(out) > len(old)
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_bytes(out)
print('before', sha256(old).hexdigest(), 'after', sha256(out).hexdigest(), 'bytes', len(out))
