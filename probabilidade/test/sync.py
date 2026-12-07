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

# ============================================================
# 11. NEURÔNIO LIF
# ============================================================

def lif_neuron(
    X: list,
    Y: list,
    beta: float = 0.8,
    threshold: float = 1.5
) -> list:
    """
    Simula um neurônio Leaky Integrate-and-Fire.

    Entradas:
        X, Y: trens de spikes recebidos.
        beta: fator de decaimento da membrana.
        threshold: potencial necessário para disparar.

    Saída:
        Trem de spikes produzido pelo neurônio.
    """

    membrane = 0.0
    output = []

    for x, y in zip(X, Y):

        # Corrente sináptica recebida neste intervalo.
        current = x + y

        # Integração da corrente e decaimento da membrana.
        membrane = beta * membrane + current

        # Verificação do limiar de disparo.
        if membrane >= threshold:

            output.append(1)

            # Reinicialização após o disparo.
            membrane = 0.0

        else:
            output.append(0)

    return output


# ============================================================
# 12. AVALIAÇÃO DO NEURÔNIO
# ============================================================

def analyze_lif_class(samples: list) -> dict:
    """
    Executa o neurônio LIF sobre todas as amostras
    e calcula sua atividade média.
    """

    firing_rates = []

    for sample in samples:

        _, X, Y = sample["spikes"]

        output = lif_neuron(X, Y)

        # Frequência de disparos do neurônio de saída.
        firing_rate = sum(output) / len(output)

        firing_rates.append(firing_rate)

    mean_rate = sum(firing_rates) / len(firing_rates)

    return {
        "mean_output_rate": mean_rate,
        "total_samples": len(samples)
    }


# ============================================================
# 13. RELATÓRIO DA SNN
# ============================================================

def print_lif_report(label: int, samples: list):

    result = analyze_lif_class(samples)

    print("\n" + "=" * 55)
    print(f" ATIVIDADE DO NEURÔNIO LIF | CLASSE {label}")
    print("=" * 55)

    print(f"Amostras analisadas : {result['total_samples']}")
    print(f"Beta                : 0.8")
    print(f"Limiar              : 1.5")

    print(
        f"Taxa média de saída : "
        f"{result['mean_output_rate']:.6f}"
    )

    print("=" * 55)


print_lif_report(0, class0)
print_lif_report(1, class1)

from statistics import mean, stdev


# ============================================================
# 14. EXTRAÇÃO DE CARACTERÍSTICAS POR AMOSTRA
# ============================================================

def extract_features(sample: dict) -> dict:
    """
    Extrai duas características de cada amostra:

    1. Coincidência direta entre X e Y.
    2. Taxa de disparo do neurônio LIF.

    Ambas são medidas no mesmo intervalo temporal.
    """

    _, X, Y = sample["spikes"]

    # Frequência de coincidências simultâneas.
    coincidence_rate = sum(
        x * y for x, y in zip(X, Y)
    ) / len(X)

    # Resposta do neurônio LIF.
    output = lif_neuron(X, Y)

    lif_rate = sum(output) / len(output)

    return {
        "coincidence_rate": coincidence_rate,
        "lif_rate": lif_rate
    }


# ============================================================
# 15. ANÁLISE DA DISTRIBUIÇÃO DAS CARACTERÍSTICAS
# ============================================================

def analyze_feature_distribution(samples: list, feature: str) -> dict:

    values = [
        extract_features(sample)[feature]
        for sample in samples
    ]

    return {
        "mean": mean(values),
        "std": stdev(values),
        "min": min(values),
        "max": max(values)
    }


# ============================================================
# 16. CLASSIFICADOR SIMPLES POR LIMIAR
# ============================================================

def evaluate_threshold(class0: list, class1: list, feature: str):
    """
    Cria um classificador simples baseado em um limiar.

    O limiar é definido como o ponto médio entre as médias
    das duas classes.

    Esta avaliação usa as mesmas amostras para definir
    e testar o limiar. Portanto, é apenas exploratória.
    """

    values0 = [
        extract_features(sample)[feature]
        for sample in class0
    ]

    values1 = [
        extract_features(sample)[feature]
        for sample in class1
    ]

    mean0 = mean(values0)
    mean1 = mean(values1)

    threshold = (mean0 + mean1) / 2

    # A Classe 1 deve apresentar valores maiores.
    correct0 = sum(value < threshold for value in values0)
    correct1 = sum(value >= threshold for value in values1)

    accuracy = (
        correct0 + correct1
    ) / (len(class0) + len(class1))

    return {
        "threshold": threshold,
        "accuracy": accuracy,
        "correct": correct0 + correct1,
        "total": len(class0) + len(class1)
    }


# ============================================================
# 17. RELATÓRIO COMPARATIVO
# ============================================================

def print_feature_report(feature: str, description: str):

    result0 = analyze_feature_distribution(class0, feature)
    result1 = analyze_feature_distribution(class1, feature)

    evaluation = evaluate_threshold(class0, class1, feature)

    print("\n" + "=" * 65)
    print(f" CARACTERÍSTICA: {description}")
    print("=" * 65)

    print("\nClasse 0:")
    print(f"  Média          : {result0['mean']:.6f}")
    print(f"  Desvio-padrão  : {result0['std']:.6f}")
    print(f"  Mínimo         : {result0['min']:.6f}")
    print(f"  Máximo         : {result0['max']:.6f}")

    print("\nClasse 1:")
    print(f"  Média          : {result1['mean']:.6f}")
    print(f"  Desvio-padrão  : {result1['std']:.6f}")
    print(f"  Mínimo         : {result1['min']:.6f}")
    print(f"  Máximo         : {result1['max']:.6f}")

    print("\nClassificação exploratória:")
    print(f"  Limiar         : {evaluation['threshold']:.6f}")
    print(f"  Acertos        : {evaluation['correct']}/{evaluation['total']}")
    print(f"  Acurácia       : {evaluation['accuracy'] * 100:.2f}%")

    print("=" * 65)


# ============================================================
# 18. COMPARAÇÃO DOS DOIS MÉTODOS
# ============================================================

print_feature_report(
    "coincidence_rate",
    "Coincidência direta X-Y"
)

print_feature_report(
    "lif_rate",
    "Taxa de disparo do LIF"
)

# ============================================================
# 19. EXPERIMENTO: VARIAÇÃO DO DECAIMENTO DA MEMBRANA
# ============================================================

from random import shuffle


THRESHOLD = 1.5

BETA_VALUES = [0.0, 0.2, 0.5, 0.8, 0.95]


def extract_lif_rate(sample: dict, beta: float) -> float:
    """Calcula a taxa de saída do LIF para determinado beta."""

    _, X, Y = sample["spikes"]

    output = lif_neuron(
        X,
        Y,
        beta=beta,
        threshold=THRESHOLD
    )

    return sum(output) / len(output)


def extract_coincidence_rate(sample: dict) -> float:
    """Calcula a frequência de coincidências simultâneas."""

    _, X, Y = sample["spikes"]

    return sum(
        x * y for x, y in zip(X, Y)
    ) / len(X)


def split_dataset(samples: list, train_ratio: float = 0.7):
    """
    Divide uma classe em treinamento e teste.

    O embaralhamento evita que a divisão dependa
    da ordem original das amostras.
    """

    shuffled = samples.copy()
    shuffle(shuffled)

    split_index = int(len(shuffled) * train_ratio)

    return (
        shuffled[:split_index],
        shuffled[split_index:]
    )


def evaluate_feature(train0, train1, test0, test1, feature_fn):

    train_values0 = [feature_fn(s) for s in train0]
    train_values1 = [feature_fn(s) for s in train1]

    mean0 = mean(train_values0)
    mean1 = mean(train_values1)

    threshold = (mean0 + mean1) / 2

    test_values0 = [feature_fn(s) for s in test0]
    test_values1 = [feature_fn(s) for s in test1]

    # Identifica a direção da classificação usando o treinamento.
    class1_is_higher = mean1 > mean0

    if class1_is_higher:
        correct0 = sum(v < threshold for v in test_values0)
        correct1 = sum(v >= threshold for v in test_values1)
    else:
        correct0 = sum(v >= threshold for v in test_values0)
        correct1 = sum(v < threshold for v in test_values1)

    total_correct = correct0 + correct1
    total_samples = len(test0) + len(test1)

    return {
        "threshold": threshold,
        "accuracy": total_correct / total_samples,
        "mean_class0": mean(test_values0),
        "mean_class1": mean(test_values1),
        "direction": "Classe 1 > Classe 0"
            if class1_is_higher
            else "Classe 1 < Classe 0"
    }


# ------------------------------------------------------------
# Separação independente por classe
# ------------------------------------------------------------

train0, test0 = split_dataset(class0)
train1, test1 = split_dataset(class1)


# ------------------------------------------------------------
# Avaliação do detector direto de coincidências
# ------------------------------------------------------------

baseline = evaluate_feature(
    train0,
    train1,
    test0,
    test1,
    extract_coincidence_rate
)


# ------------------------------------------------------------
# Avaliação de diferentes valores de beta
# ------------------------------------------------------------

print("\n" + "=" * 75)
print(" COMPARAÇÃO DO DECAIMENTO DA MEMBRANA")
print("=" * 75)

print(f"{'Beta':<10} {'Média C0':<15} {'Média C1':<15} {'Acurácia':<15}")
print("-" * 75)

print(
    f"{'Direto':<10}"
    f"{baseline['mean_class0']:<15.6f}"
    f"{baseline['mean_class1']:<15.6f}"
    f"{baseline['accuracy'] * 100:<15.2f}%"
)

for beta in BETA_VALUES:

    result = evaluate_feature(
        train0,
        train1,
        test0,
        test1,
        lambda sample: extract_lif_rate(sample, beta)
    )

    print(
        f"{beta:<10.2f}"
        f"{result['mean_class0']:<15.6f}"
        f"{result['mean_class1']:<15.6f}"
        f"{result['accuracy'] * 100:<15.2f}%"
    )

print("=" * 75)
