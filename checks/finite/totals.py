"""Check the enumeration ranges, multiplicities and Section 8 totals."""
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Assertions are required")

root = Path(sys.argv[1])
expected = [
    ('ten-low', 595082, 91920648),
    ('ten-high', 2345413, 7036239),
    ('common', 713591, 2140773),
    ('low11', 3878011, 11634033),
    ('low11-edges', 20618367, 61855101),
    ('low12', 5500014, 16500042),
    ('low13', 39832, 119496),
    ('main-11', 6465702, 19397106),
    ('extra-11', 266657, 799971),
    ('main-12', 5471538, 16414614),
    ('extra-12', 443794, 1331382),
    ('main-13', 157745, 473235),
    ('extra-13', 115148, 345444),
]

atlas = (root/'atlas.log').read_text().strip().splitlines()
assert atlas == [f'order {i} graphs {n}' for i, n in enumerate(
    (2, 4, 11, 34, 156, 1044, 12346, 274668, 12005168), start=2)]
for name, count, tests in expected:
    lines = (root/(name+'.log')).read_text().splitlines()
    assert 'stride=1 ' in lines[0] and lines[0].endswith(f'selected={count}')
    assert lines[-1].startswith('seconds=')
    actual = total = 0
    sizes = []
    for line in lines[1:-1]:
        fields = dict(item.split('=') for item in line.split())
        n = int(fields.get('sets', fields.get('graphs')))
        m = int(fields['m'])
        sizes.append(m)
        assert int(fields['ordered']) == n * (1 << m)
        assert int(fields['bad']) == 0
        actual += n
        total += int(fields['tests'])
    assert (actual, total) == (count, tests)
    assert sizes == sorted(set(sizes))
    if name.startswith(('main-', 'extra-')):
        assert sizes == [19]
    print(name, 'edges', (min(sizes), max(sizes)), 'inputs', actual,
          'tests', total, 'failed', 0)
print('Tests over all batches', sum(x[2] for x in expected))
