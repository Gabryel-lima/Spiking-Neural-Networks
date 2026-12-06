from random import random

T = 10_000

p = 0.1       # Probabilidade de disparo do trem de referência R
px = 0.2      # Probabilidade inicial de disparo de X₀
py = 0.3      # Probabilidade inicial de disparo de Y₀
q = 0.5       # Parâmetro que controla a covariância entre X e Y


def bernoulli(p: float):
    """
    Amostra uma variável aleatória da distribuição Bernoulli(p).

    Entrada:
        p = P(X = 1)

    Saída:
        Uma realização x ∈ {0, 1}.
    """
    return 1 if random() < p else 0


def bernoulli_pmf(p: float, x: int):
    """
    Função massa de probabilidade (PMF) da distribuição Bernoulli.

    Calcula:
        P(X = x) = p^x * (1-p)^(1-x)

    Entrada:
        p = P(X = 1)
        x = estado desejado, 0 ou 1

    Saída:
        Probabilidade de X assumir o estado x.
    """
    if x not in (0, 1):
        raise RuntimeError(f"x deve ser 0 ou 1, não {x}")

    return p**x * (1 - p)**(1 - x)


def generate_bin():
    """
    Gera um intervalo (bin) dos três trens de spikes.

    1. Gera R, X₀ e Y₀ como processos Bernoulli independentes.
    2. X copia o estado de R com probabilidade sqrt(q).
    3. Y copia o estado de R com probabilidade sqrt(q).
    4. Retorna os estados finais (R, X, Y).

    As decisões de cópia de X e Y são independentes.
    """

    # Estados iniciais independentes.
    r = bernoulli(p)    # R  ~ Bernoulli(p)
    x = bernoulli(px)   # X₀ ~ Bernoulli(px)
    y = bernoulli(py)   # Y₀ ~ Bernoulli(py)

    # Probabilidade individual de copiar o trem de referência.
    # sqrt(q) é utilizada porque a covariância depende de a²,
    # sendo a a probabilidade individual de cópia.
    copy_probability = q ** 0.5

    # Decisão independente de cópia para X.
    if random() < copy_probability:
        x = r

    # Decisão independente de cópia para Y.
    if random() < copy_probability:
        y = r

    return r, x, y


# Exemplos independentes de estados iniciais e finais.
# Não representam o mesmo intervalo antes e depois da cópia.
print(
    f"Estados iniciais independentes: "
    f"({bernoulli(p)}, {bernoulli(px)}, {bernoulli(py)})"
)

print(f"Estados após o mecanismo de cópia: {generate_bin()}\n")


# --------------------------------------------------
# Probabilidades condicionais
# --------------------------------------------------

copy_probability = q ** 0.5

pr0 = 1 - p  # P(R = 0)

# Probabilidade de X terminar em 0, sabendo que R = 0.
px0_c_r0 = (1 - px) + px * copy_probability

# Probabilidade de Y terminar em 0, sabendo que R = 0.
py0_c_r0 = (1 - py) + py * copy_probability

print(f"P(R = 0): {pr0}")
print(f"P(X = 0 | R = 0): {px0_c_r0}")
print(f"P(Y = 0 | R = 0): {py0_c_r0}\n")


# --------------------------------------------------
# Geração dos trens e cálculo das estatísticas
# --------------------------------------------------

samples = [generate_bin() for _ in range(T)]

# Separa os estados de cada trem.
R = [sample[0] for sample in samples]
X = [sample[1] for sample in samples]
Y = [sample[2] for sample in samples]

# Médias amostrais: proporção de bins com spikes.
mean_x = sum(X) / T
mean_y = sum(Y) / T

# Média do produto X*Y: proporção de coincidências.
mean_xy = sum(x * y for x, y in zip(X, Y)) / T

# Covariância amostral.
cov_xy = mean_xy - mean_x * mean_y

print(f"Taxa média X: {mean_x:.4f}")
print(f"Taxa média Y: {mean_y:.4f}")
print(f"Covariância:  {cov_xy:.4f}")


# --------------------------------------------------
# Valores teóricos esperados pelo modelo
# --------------------------------------------------

mean_x_theoretical = px + copy_probability * (p - px)
mean_y_theoretical = py + copy_probability * (p - py)

cov_xy_theoretical = q * p * (1 - p)

print("\nValores teóricos:")
print(f"Taxa média X: {mean_x_theoretical:.4f}")
print(f"Taxa média Y: {mean_y_theoretical:.4f}")
print(f"Covariância:  {cov_xy_theoretical:.4f}")
