"""Deterministic discrete time. Run with python3 experiment.py."""
from itertools import product


def state(index):
    if index < 1:
        raise ValueError(index)
    depth, byte = divmod(index - 1, 256)
    return bytes([byte]) * (depth + 1)


def simulate(schedule, target=b'AAA'):
    index = work = 0
    first = None
    for tick, action in enumerate(schedule, 1):
        if action == 'R':
            index = 0
        elif action == '+':
            index += 1
            work += 1
            if state(index) == target and first is None:
                first = tick
        elif action != '.':
            raise ValueError(action)
    return len(schedule), work, index, first


def check(actual, expected):
    if actual != expected:
        raise AssertionError((actual, expected))


def verify():
    # Independent enumeration by depth and byte, then a run-length oracle.
    words = [bytes([b])*k for k in range(1, 17) for b in range(256)]
    for n, word in enumerate(words, 1):
        check(state(n), word)
    count = 0
    for seq in product('+.R', repeat=8):
        path = ''.join(seq)
        for threshold in range(1, 10):
            hit = next((t for t in range(1, 9)
                        if path[:t].split('R')[-1].count('+') >= threshold), None)
            check(simulate(path, words[threshold-1])[-1], hit)
            count += 1
    print('Verified states:', len(words), 'schedule-target pairs:', count)


if __name__ == '__main__':
    verify()
    print('case ticks work final_index first_hit')
    for name, seq, expected in [
        ('before', '+'*577, None),
        ('continuous', '+'*600, 578),
        ('resume', ('+'*100+'.')*6, 583),
        ('restart', ('+'*100+'R')*6, None),
        ('wait', '+'*577+'.'*29, None),
        ('after_reset', '+'*578+'R', 578)]:
        result = simulate(seq)
        check(result[-1], expected)
        print(name, *result)
    check(simulate('+'*4096, b'AB')[-1], None)
