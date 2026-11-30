# -*- coding: utf-8 -*-
"""ZEPH1: walk every client file of a Forever map, read it from the local Forever install, and mark each one
against the local retail install (same / differ / new). Read only on both installs; writes under D:\\_zsdc\\forever.

  python closure.py <wdtFileDataID> <name>
"""
import io, os, sys, struct, subprocess, pickle, collections, time

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)
J = os.path.join
W = r'D:\_zsdc\forever\work'
RAW = J(W, 'raw')
TOOL = r'D:\_zsdc\forever\tool\fprobe.exe'
# refs()/chunks()/u32s() are the SLIM1A walker's
src = open(r'D:\_zsdc\slim\collect.py', encoding='utf-8').read()
exec(src[src.index('def chunks('):src.index('def fetch(')])

WDT, NAME = int(sys.argv[1]), sys.argv[2]
ST = J(W, NAME + '.state.pkl')
state = pickle.load(open(ST, 'rb')) if os.path.exists(ST) else {}


def body(f):
    try:
        return open(J(RAW, '%d.bin' % f), 'rb').read()
    except OSError:
        return None


def fetch(fids):
    todo = [f for f in fids if f not in state]
    for n in range(0, len(todo), 500):
        part = todo[n:n + 500]
        lst = J(W, 'list_%s.txt' % NAME)
        open(lst, 'w', newline='\n').write(''.join('%d\n' % f for f in part))
        t = time.time()
        r = subprocess.run([TOOL, 'forever.ini', 'retail.ini', lst, 'raw'], capture_output=True, cwd=W, timeout=3600)
        got = 0
        for line in r.stdout.decode('ascii', 'replace').split('\n'):
            p = line.split()
            if len(p) == 4:
                state[int(p[0])] = (p[1], int(p[2]), int(p[3]))
                got += 1
        pickle.dump(state, open(ST, 'wb'))
        print('  read %d-%d of %d: %d answered in %ds' % (n, n + len(part), len(todo), got, time.time() - t))
        if got != len(part):
            print('  tool stopped:', r.returncode, r.stderr.decode('utf-8', 'replace')[-600:])
            sys.exit(1)


seen = {WDT: 'wdt'}
frontier = {WDT: 'wdt'}
parent = {}
bad = []
while frontier:
    fetch(sorted(frontier))
    nxt = {}
    for f, k in frontier.items():
        b = body(f)
        if b is None or k == 'leaf':
            continue
        try:
            found = refs(f, k, b)
        except Exception as e:
            bad.append((f, k, repr(e)))
            continue
        for g, gk in found:
            if g not in seen and nxt.get(g, 'leaf') == 'leaf':
                nxt[g] = gk
                parent[g] = f
    seen.update(nxt)
    frontier = nxt
    print('level done: next', len(nxt), dict(collections.Counter(nxt.values())))

count = collections.Counter((seen[f], state[f][0]) for f in seen)
print('files', len(seen))
for k in sorted(count):
    print('  %-5s %-10s %6d' % (k[0], k[1], count[k]))
for s in ('same', 'differ', 'new', 'retailonly', 'none'):
    v = [state[f] for f in seen if state[f][0] == s]
    print('%-10s %6d files  forever %.1f MB  retail %.1f MB' % (s, len(v), sum(x[1] for x in v) / 2 ** 20, sum(x[2] for x in v) / 2 ** 20))
print('parse errors', len(bad), bad[:5])
pickle.dump(dict(seen=seen, state=state, parent=parent, bad=bad, wdt=WDT), open(J(W, NAME + '.closure.pkl'), 'wb'))
