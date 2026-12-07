from random import random

# ============================================================
# 1. CONFIGURAÇÃO DO EXPERIMENTO
# ============================================================

# Quantidade de intervalos temporais por amostra.
# Cada intervalo pode conter um spike (1) ou ausência de spike (0).
T = 1_000

# Probabilidades individuais de disparo.
p = 0.1
px = 0.1
py = 0.1

# Configuração das classes.
SAMPLES_PER_CLASS = 300

CLASS_PARAMETERS = {
    0: 0.05,
    1: 0.60
}


# ============================================================
# 2. GERAÇÃO DE EVENTOS BERNOULLI
# ============================================================

def bernoulli(p: float) -> int:
    """
    Gera uma variável aleatória de Bernoulli.

    Retorna:
        1: ocorrência de spike, com probabilidade p.
        0: ausência de spike, com probabilidade 1-p.
    """

    return 1 if random() < p else 0


# ============================================================
# 3. GERAÇÃO DE UM INTERVALO TEMPORAL
# ============================================================

def generate_bin(q: float) -> tuple:
    """
    Gera um intervalo temporal contendo três processos:
    R: processo de referência.
    X: primeiro processo dependente.
    Y: segundo processo dependente.

    X e Y possuem probabilidade individual de copiar R:

        a = sqrt(q)

    As decisões de cópia são independentes.

    Isso produz as relações:

        Cov(R, X) = a * p * (1-p)
        Cov(R, Y) = a * p * (1-p)
        Cov(X, Y) = q * p * (1-p)
    """

    # Geração inicial dos três processos independentes.
    r = bernoulli(p)
    x = bernoulli(px)
    y = bernoulli(py)

    # Probabilidade individual de copiar o processo de referência.
    copy_probability = q ** 0.5

    # X pode substituir seu valor pelo valor de R.
    if random() < copy_probability:
        x = r

    # Y também pode substituir seu valor pelo valor de R.
    if random() < copy_probability:
        y = r

    return r, x, y


# ============================================================
# 4. GERAÇÃO DE UMA AMOSTRA COMPLETA
# ============================================================

def generate_sample(q: float, label: int) -> dict:
    """
    Gera uma amostra contendo T intervalos temporais.

    A amostra possui três trens de spikes:
        R: referência.
        X: primeiro trem.
        Y: segundo trem.

    Também armazena o rótulo da classe.
    """

    # Cada elemento de bins representa um intervalo temporal.
    bins = [generate_bin(q) for _ in range(T)]

    # Organização dos intervalos em três sequências temporais.
    sample = {
        "spikes": [
            [b[0] for b in bins],
            [b[1] for b in bins],
            [b[2] for b in bins]
        ],
        "label": label
    }

    return sample


# ============================================================
# 5. ANÁLISE ESTATÍSTICA DE UMA AMOSTRA
# ============================================================

def analyze_sample(sample: dict) -> dict:
    """
    Calcula as taxas médias de disparo e as covariâncias
    entre os três processos de uma amostra.

    Taxa média:
        mean(X) = (1/T) * soma(X_t)

    Covariância:
        Cov(X,Y) = E[XY] - E[X]E[Y]
    """

    R, X, Y = sample["spikes"]

    # Médias individuais dos trens de spikes.
    mean_r = sum(R) / len(R)
    mean_x = sum(X) / len(X)
    mean_y = sum(Y) / len(Y)

    # Covariâncias entre os pares de processos.
    cov_rx = (
        sum(r * x for r, x in zip(R, X)) / len(R)
        - mean_r * mean_x
    )

    cov_ry = (
        sum(r * y for r, y in zip(R, Y)) / len(R)
        - mean_r * mean_y
    )

    cov_xy = (
        sum(x * y for x, y in zip(X, Y)) / len(X)
        - mean_x * mean_y
    )

    return {
        "means": (mean_r, mean_x, mean_y),
        "covariances": (cov_rx, cov_ry, cov_xy)
    }


# ============================================================
# 6. ANÁLISE ESTATÍSTICA DE UMA CLASSE
# ============================================================

def analyze_class(samples: list) -> dict:
    """
    Analisa todas as amostras de uma classe.

    Calcula a média das taxas de disparo e das covariâncias
    observadas nas diferentes amostras.

    Isso reduz a influência das flutuações de uma amostra
    individual.
    """

    results = [analyze_sample(sample) for sample in samples]

    # Médias das taxas de disparo.
    mean_rates = [
        sum(result["means"][i] for result in results)
        / len(results)
        for i in range(3)
    ]

    # Médias das covariâncias.
    mean_covariances = [
        sum(result["covariances"][i] for result in results)
        / len(results)
        for i in range(3)
    ]

    return {
        "means": mean_rates,
        "covariances": mean_covariances
    }


# ============================================================
# 7. GERAÇÃO DO DATASET
# ============================================================

dataset = []

for label, q in CLASS_PARAMETERS.items():

    for _ in range(SAMPLES_PER_CLASS):
        dataset.append(generate_sample(q, label))


# Separação das amostras por classe.
class0 = [
    sample for sample in dataset
    if sample["label"] == 0
]

class1 = [
    sample for sample in dataset
    if sample["label"] == 1
]


# ============================================================
# 8. VALORES TEÓRICOS ESPERADOS
# ============================================================

def theoretical_covariances(q: float) -> tuple:
    """
    Calcula as covariâncias teóricas do modelo.

    a = sqrt(q)

    Cov(R,X) = a * p * (1-p)
    Cov(R,Y) = a * p * (1-p)
    Cov(X,Y) = q * p * (1-p)
    """

    a = q ** 0.5
    reference_variance = p * (1 - p)

    cov_rx = a * reference_variance
    cov_ry = a * reference_variance
    cov_xy = q * reference_variance

    return cov_rx, cov_ry, cov_xy


# ============================================================
# 9. EXIBIÇÃO DOS RESULTADOS
# ============================================================

def print_class_report(label: int, samples: list):
    """
    Exibe o relatório estatístico de uma classe.
    """

    q = CLASS_PARAMETERS[label]
    a = q ** 0.5

    observed = analyze_class(samples)
    expected_covariances = theoretical_covariances(q)

    print("\n" + "=" * 65)
    print(f" RELATÓRIO DA CLASSE {label}")
    print("=" * 65)

    print(f"Quantidade de amostras : {len(samples)}")
    print(f"Intervalos por amostra : {T}")
    print(f"Probabilidade q        : {q:.4f}")
    print(f"Probabilidade de cópia : {a:.4f}")

    print("\nTAXAS MÉDIAS DE DISPARO")
    print("-" * 65)

    print(f"R: {observed['means'][0]:.6f} | Esperado: {p:.6f}")
    print(f"X: {observed['means'][1]:.6f} | Esperado: {p:.6f}")
    print(f"Y: {observed['means'][2]:.6f} | Esperado: {p:.6f}")

    print("\nCOVARIÂNCIAS")
    print("-" * 65)

    pairs = ["R-X", "R-Y", "X-Y"]

    for pair, measured, expected in zip(
        pairs,
        observed["covariances"],
        expected_covariances
    ):
        difference = measured - expected

        print(
            f"{pair}: {measured:.6f}"
            f" | Esperado: {expected:.6f}"
            f" | Diferença: {difference:+.6f}"
        )

    print("=" * 65)


# Relatórios das duas classes.
print_class_report(0, class0)
print_class_report(1, class1)


# ============================================================
# 10. INSPEÇÃO DE AMOSTRAS INDIVIDUAIS
# ============================================================

def print_sample_report(sample: dict):
    """
    Exibe as métricas de uma única amostra.
    """

    result = analyze_sample(sample)

    print("\n" + "-" * 50)
    print(f"AMOSTRA INDIVIDUAL | CLASSE {sample['label']}")
    print("-" * 50)

    print("Taxas médias:")
    print(f"  R: {result['means'][0]:.6f}")
    print(f"  X: {result['means'][1]:.6f}")
    print(f"  Y: {result['means'][2]:.6f}")

    print("Covariâncias:")
    print(f"  R-X: {result['covariances'][0]:.6f}")
    print(f"  R-Y: {result['covariances'][1]:.6f}")
    print(f"  X-Y: {result['covariances'][2]:.6f}")

    print("-" * 50)


# Uma amostra de cada classe.
print_sample_report(class0[0])
print_sample_report(class1[0])
