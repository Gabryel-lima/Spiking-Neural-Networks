from random import random

T = 1_000

p = 0.1
px = 0.1
py = 0.1


def bernoulli(p: float):
    return 1 if random() < p else 0


def generate_bin(q: float):

    r = bernoulli(p)
    x = bernoulli(px)
    y = bernoulli(py)

    copy_probability = q ** 0.5

    if random() < copy_probability:
        x = r

    if random() < copy_probability:
        y = r

    return r, x, y


def generate_sample(q: float, label: int):

    bins = [generate_bin(q) for _ in range(T)]

    sample = {
        "spikes": [
            [b[0] for b in bins],
            [b[1] for b in bins],
            [b[2] for b in bins]
        ],
        "label": label
    }

    return sample

classe0 = [
    generate_sample(q=0.05, label=0)
    for _ in range(300)
]

classe1 = [
    generate_sample(q=0.60, label=1)
    for _ in range(300)
]
