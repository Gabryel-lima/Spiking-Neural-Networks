import random

T = 10_000

p = 0.1       # parâmetro p: P(R = 1)
px = 0.2      # parâmetro px: P(X₀ = 1)
py = 0.3      # parâmetro py: P(Y₀ = 1)
q = 0.5       # probabilidade de X/Y copiarem o estado de R


def bernoulli(p: float):
    """
    Amostragem de uma variável aleatória Bernoulli(p).

    Entrada:
        p = P(X = 1)

    Saída:
        uma realização x ∈ {0, 1}
    """
    return 1 if random.random() < p else 0


def bernoulli_pmf(p: float, x: bool):
    """
    Função massa de probabilidade (PMF) da distribuição Bernoulli.

    Calcula:
        P(X = x) = p^x (1-p)^(1-x)

    Entrada:
        p = P(X = 1)
        x = estado desejado, 0 ou 1

    Saída:
        probabilidade de X assumir o estado x
    """
    if x not in (0, 1):
        raise RuntimeError(f"x deve ser [0 ou 1], não {x}")

    return p**x * (1 - p)**(1 - x)


def bernoulli_process():
    # Realizações dos três processos Bernoulli independentes.
    #
    # R ~ Bernoulli(p)
    # X₀ ~ Bernoulli(px)
    # Y₀ ~ Bernoulli(py)

    r = bernoulli(p)
    x = bernoulli(px)
    y = bernoulli(py)

    # Com probabilidade q, X copia o estado de R.
    if random.random() < q:
        x = r

    # Com probabilidade q, Y copia o estado de R.
    if random.random() < q:
        y = r

    return r, x, y

print(f"Antes da correlação:  ({bernoulli(p)}, {bernoulli(px)}, {bernoulli(py)})")
print(f"Depois da correlação: {bernoulli_process()}")

"""
    R -> referência

    X0, Y0 -> estados inicialmente independentes

    X = { R com probabilidade de q 
          X0 com probabilidade de 1 - p 
        }

    Y = { R com probabilidade de q 
          Y0 com probabilidade de 1 - p
        }
    
"""
pr0 = 1 - p # P(R = 0) = 1 - p
px0_c_r0 = (1 - px) + px * q # P(X = 0 | R = 0) = (1 - px) + px * q
py0_c_r0 = (1 - py) + py * q # P(Y = 0 | R = 0) = (1 - py) + py * q

print(pr0, px0_c_r0, py0_c_r0)
