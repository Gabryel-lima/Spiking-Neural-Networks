# Guia de equações — Niebur (2007)

**Artigo:** Ernst Niebur, *Generation of Synthetic Spike Trains with Defined Pairwise Correlations*, Neural Computation, 19(7), 1720–1738 (2007).

**Objetivo deste arquivo:** reunir as equações do artigo por seção, explicar para que servem e mostrar traduções em Python. O código é ilustrativo: algumas expressões dependem de variáveis ou estruturas definidas anteriormente e não formam, isoladamente, um programa completo.

**Convenção:** o artigo trabalha com trens de spikes discretizados em intervalos temporais (*time bins*). Em cada intervalo, o estado de um trem é binário: `0` (sem spike) ou `1` (com spike).

---

## Notação

| Símbolo | Significado |
|---|---|
| $p$ | Probabilidade de spike do trem de referência $r$, em um bin. |
| $p_x,p_y$ | Probabilidades iniciais de spike dos processos $x$ e $y$. |
| $p_i$ | Probabilidade inicial do processo $i$. |
| $q$ | Parâmetro comum que controla a covariância entre pares de processos. |
| $\sqrt q$ | Probabilidade individual de copiar o estado do trem de referência, na versão com $q$ comum. |
| $q_i$ | Parâmetro individual do processo $i$, na seção 5. |
| $r_i$ | Probabilidade média final de spike do processo $i$. |
| $C_{xy},C_{ik}$ | Covariância entre os processos indicados. |
| $s_i$ | Estado do processo $i$ em um bin: 0 ou 1. |
| $N$ | Número de trens de spikes. |
| $B$ | Número de bins por trem. |
| $P(\cdot)$ | Probabilidade de um evento ou combinação de estados. |
| $\langle x\rangle$ | Valor esperado (média) do estado de $x$. |

**Probabilidade por bin não é automaticamente uma taxa em Hz.** Para converter uma probabilidade $p$ em taxa média, é necessário conhecer a largura temporal do bin $\Delta t$. Nesse caso, $f=p/\Delta t$.

---

# 2. Generating Two-Spike Trains

A seção constrói dois trens correlacionados, $x$ e $y$, a partir de processos Bernoulli inicialmente independentes e de um trem de referência $r$.

O trem de referência permanece inalterado. Em cada bin, cada processo inicial pode ter seu estado substituído pelo estado de $r$, com probabilidade $\sqrt q$. As decisões de cópia de $x$ e $y$ são independentes entre si.

## Distribuição de Bernoulli — relação usada na construção

$$
P(X=x)=p_x^x(1-p_x)^{1-x},\qquad x\in\{0,1\}
$$

**Nome:** função de massa de probabilidade (PMF) da distribuição de Bernoulli.

**Aplicação:** calcular a probabilidade de uma variável binária assumir 0 ou 1.

```python
def bernoulli_pmf(p, x):
    if x not in (0, 1):
        raise ValueError("x deve ser 0 ou 1")
    return p**x * (1 - p)**(1 - x)
```

A PMF calcula uma probabilidade; ela não sorteia um estado. Para gerar uma realização:

```python
from random import random

def bernoulli(p):
    return 1 if random() < p else 0
```

## Regra de cópia

$$
a=\sqrt q
$$

Aqui, $a$ é uma notação auxiliar: a probabilidade de cada processo copiar o estado do trem de referência.

```python
copy_probability = q**0.5

if random() < copy_probability:
    x = r

if random() < copy_probability:
    y = r
```

**Aplicação:** introduzir dependência entre os processos por meio de uma fonte comum, o trem de referência.

**Atenção:** o artigo usa $\sqrt q$ como probabilidade de cópia, e não $q$. Como os dois processos decidem copiar independentemente, a probabilidade de ambos copiarem é $(\sqrt q)^2=q$.

## Probabilidades condicionais — Tabela 1

As probabilidades abaixo descrevem o estado final de $x$, condicionado ao estado do trem de referência $r$.

| Condição | Probabilidade |
|---|---|
| $P(X=0\mid R=0)$ | $1-p_x+p_x\sqrt q$ |
| $P(X=1\mid R=0)$ | $p_x(1-\sqrt q)$ |
| $P(X=0\mid R=1)$ | $(1-p_x)(1-\sqrt q)$ |
| $P(X=1\mid R=1)$ | $p_x+(1-p_x)\sqrt q$ |

Para $y$, substitui-se $p_x$ por $p_y$.

```python
a = q**0.5

px0_given_r0 = 1 - px + px * a
px1_given_r0 = px * (1 - a)

px0_given_r1 = (1 - px) * (1 - a)
px1_given_r1 = px + (1 - px) * a
```

**Aplicação:** construir as probabilidades conjuntas dos estados $(r,x,y)$ apresentadas na Tabela 1.

---

# 3. Properties of Two Spike Trains

Esta seção calcula as médias, a covariância e os parâmetros iniciais necessários para produzir médias e covariâncias desejadas.

## Equação 3.1 — Normalização da distribuição conjunta

$$
\sum_{i=0}^{1}\sum_{j=0}^{1}\sum_{k=0}^{1}P_{ijk}=1
$$

**Nome:** condição de normalização.

**Aplicação:** verificar que a soma das probabilidades das oito combinações possíveis de três variáveis binárias ($r,x,y$) é 1.

```python
total_probability = sum(probabilities)
assert abs(total_probability - 1.0) < 1e-10
```

`probabilities` deve conter as oito probabilidades da Tabela 1.

## Equação 3.2 — Média de disparo de X

$$
r_x:=\langle x\rangle
=\sum_{i=0}^{1}\sum_{k=0}^{1}P_{i1k}
=p_x+\sqrt q(p-p_x)
$$

**Nome:** valor esperado ou média do estado de $x$.

**Aplicação:** calcular a probabilidade média de $x$ apresentar um spike depois da transformação.

```python
mean_x_theoretical = px + q**0.5 * (p - px)
```

## Equação 3.3 — Média de disparo de Y

$$
r_y:=\langle y\rangle
=\sum_{i=0}^{1}\sum_{k=0}^{1}P_{ik1}
=p_y+\sqrt q(p-p_y)
$$

**Nome:** valor esperado ou média do estado de $y$.

**Aplicação:** calcular a probabilidade média de $y$ apresentar um spike depois da transformação.

```python
mean_y_theoretical = py + q**0.5 * (p - py)
```

## Equação 3.4 — Covariância entre X e Y

$$
C_{xy}:=\langle xy\rangle-\langle x\rangle\langle y\rangle
$$

$$
\boxed{C_{xy}=p(1-p)q}
$$

**Nome:** covariância (*covariance*).

**Aplicação:** medir a associação entre os estados de $x$ e $y$, descontando o produto de suas médias.

Estimativa a partir de trens simulados:

```python
mean_x = sum(X) / T
mean_y = sum(Y) / T
mean_xy = sum(x * y for x, y in zip(X, Y)) / T

cov_xy_sample = mean_xy - mean_x * mean_y
```

Valor teórico previsto pelo artigo:

```python
cov_xy_theoretical = p * (1 - p) * q
```

O artigo observa que essa covariância não depende de $p_x$ nem de $p_y$. Seu valor máximo, considerando $p$ variável em [0, 1], ocorre em $p=1/2$, resultando em $C_{xy}=q/4$.

## Equação 3.5 — Variância do trem de referência

$$
\operatorname{var}(r)
=\left\langle(r-\langle r\rangle)^2\right\rangle
=p-p^2=p(1-p)
$$

**Nome:** variância (*variance*).

**Aplicação:** medir a dispersão do estado binário do trem de referência em relação à sua média.

```python
variance_r_theoretical = p * (1 - p)
```

Estimativa amostral:

```python
mean_r = sum(R) / T
variance_r_sample = sum((value - mean_r)**2 for value in R) / T
```

## Equação 3.6 — Recuperar a probabilidade inicial de X

$$
\boxed{p_x=\frac{\langle x\rangle-p\sqrt q}{1-\sqrt q}}
$$

**Nome:** inversão da equação da média de $x$.

**Aplicação:** determinar a probabilidade inicial necessária para atingir uma média final desejada.

```python
px = (mean_x_target - p * q**0.5) / (1 - q**0.5)
```

## Equação 3.7 — Recuperar a probabilidade inicial de Y

$$
\boxed{p_y=\frac{\langle y\rangle-p\sqrt q}{1-\sqrt q}}
$$

**Aplicação:** determinar a probabilidade inicial necessária para atingir uma média final desejada para $y$.

```python
py = (mean_y_target - p * q**0.5) / (1 - q**0.5)
```

## Equação 3.8 — Recuperar o parâmetro q

$$
\boxed{q=\frac{C_{xy}}{p-p^2}}
$$

**Aplicação:** calcular o parâmetro $q$ a partir da covariância desejada e da probabilidade do trem de referência.

```python
q = covariance_target / (p * (1 - p))
```

A divisão exige $0<p<1$. Além disso, o resultado precisa respeitar os limites de probabilidade e as restrições discutidas na seção 6.

---

# 4. Arbitrary Number of Spike Trains

A seção generaliza a construção para $N$ trens de spikes. Todos compartilham o mesmo trem de referência e, nesta seção, o mesmo parâmetro $q$.

## Equação 4.1 — Distribuição conjunta de N processos

$$
P(s_1,s_2,\ldots,s_N)
=(1-p)\prod_{i=1}^{N}P_{0s_i}^{(i)}
+p\prod_{i=1}^{N}P_{1s_i}^{(i)}
$$

**Nome:** distribuição conjunta dos estados dos $N$ processos.

**Aplicação:** calcular a probabilidade de uma combinação específica de estados em um bin, somando os dois casos possíveis do trem de referência: estado 0 e estado 1.

Tradução estrutural em Python:

```python
from math import prod

def joint_probability(states, p, conditional_probabilities):
    # conditional_probabilities[i][r][s]
    # = P(S_i=s | R=r)

    probability_r0 = (1 - p) * prod(
        conditional_probabilities[i][0][states[i]]
        for i in range(len(states))
    )

    probability_r1 = p * prod(
        conditional_probabilities[i][1][states[i]]
        for i in range(len(states))
    )

    return probability_r0 + probability_r1
```

## Equação 4.2 — Média de disparo do processo i

$$
r_i:=(1-p)P_{01}^{(i)}+pP_{11}^{(i)}
$$

$$
\boxed{r_i=(1-\sqrt q)p_i+\sqrt q\,p}
$$

Equivalente a:

$$
\boxed{r_i=p_i+\sqrt q(p-p_i)}
$$

**Nome:** média final do processo $i$.

**Aplicação:** calcular a probabilidade média de spike de cada trem da população.

```python
r_i = p_i + q**0.5 * (p - p_i)
```

## Equação 4.3 — Definição da covariância entre i e k

$$
C_{ik}:=P(s_i=1,s_k=1)-r_ir_k
$$

**Nome:** covariância entre os processos $i$ e $k$.

**Aplicação:** medir a associação entre dois trens específicos.

```python
cov_ik = probability_both_spike - r_i * r_k
```

## Equação 4.4 — Covariância expressa por probabilidades condicionais

$$
C_{ik}
=(1-p)P_{01}^{(i)}P_{01}^{(k)}
+pP_{11}^{(i)}P_{11}^{(k)}
-r_ir_k
$$

**Aplicação:** calcular a covariância a partir das probabilidades condicionais de ambos os processos, considerando os dois estados possíveis do trem de referência.

```python
cov_ik = (
    (1 - p) * P01_i * P01_k
    + p * P11_i * P11_k
    - r_i * r_k
)
```

## Equação 4.5 — Covariância para qualquer par de processos

$$
\boxed{C_{ik}=p(1-p)q}
$$

**Aplicação:** calcular a covariância teórica entre qualquer par quando todos os processos usam o mesmo parâmetro $q$.

```python
cov_ik_theoretical = p * (1 - p) * q
```

## Equação 4.6 — Recuperar a probabilidade inicial do processo i

$$
\boxed{p_i=\frac{r_i-p\sqrt q}{1-\sqrt q}}
$$

**Aplicação:** obter a probabilidade inicial de cada processo a partir da média final desejada.

```python
p_i = (r_i_target - p * q**0.5) / (1 - q**0.5)
```

## Equação 4.7 — Recuperar q a partir da covariância

$$
\boxed{q=\frac{C}{p-p^2}}
$$

**Aplicação:** obter o parâmetro comum $q$ a partir da covariância desejada.

```python
q = C / (p * (1 - p))
```

---

# 5. Arbitrary Cross-Correlations

Até a seção 4, todos os processos utilizavam a mesma probabilidade de cópia $\sqrt q$. Nesta seção, cada processo pode ter seu próprio parâmetro $q_i$, e sua probabilidade de cópia passa a ser $\sqrt{q_i}$.

## Equação 5.1 — Covariância variável entre processos

$$
\boxed{C_{ik}=p(1-p)\sqrt{q_iq_k}}
$$

**Nome:** covariância com parâmetros individuais de cópia.

**Aplicação:** permitir diferentes covariâncias entre pares de trens.

```python
cov_ik = p * (1 - p) * (q_i * q_k)**0.5
```

A média final do processo $i$ passa a ser:

```python
r_i = p_i + q_i**0.5 * (p - p_i)
```

E, isolando $q_k$ na equação 5.1, obtemos uma relação algébrica auxiliar:

$$
q_k=\frac{1}{q_i}
\left(\frac{C_{ik}}{p(1-p)}\right)^2
$$

```python
q_k = (cov_ik / (p * (1 - p)))**2 / q_i
```

Essa última expressão é um rearranjo da equação 5.1, não uma equação numerada separadamente no artigo.

---

# 6. Constraints on Rates and Correlations

Esta seção apresenta restrições: nem toda combinação de médias e covariâncias pode ser produzida pelo algoritmo. As probabilidades iniciais calculadas precisam permanecer no intervalo [0, 1].

## Equação 6.1 — Restrição sobre a covariância

$$
\boxed{C\leq p-p^2}
$$

**Aplicação:** impor um limite superior à covariância desejada, dado o parâmetro $p$.

```python
valid_covariance = C <= p * (1 - p)
```

## Equação 6.2 — Intervalo permitido para p

$$
\boxed{
\frac12-\sqrt{\frac14-C}
\leq p\leq
\frac12+\sqrt{\frac14-C}
}
$$

**Aplicação:** determinar o intervalo de valores de $p$ compatíveis com a desigualdade 6.1.

```python
lower_p = 0.5 - (0.25 - C)**0.5
upper_p = 0.5 + (0.25 - C)**0.5

valid_p = lower_p <= p <= upper_p
```

## Equação 6.3 — Primeira restrição sobre a média

$$
\boxed{r_i-p\sqrt q\geq0}
$$

**Aplicação:** garantir que o numerador da equação 4.6 não seja negativo.

```python
condition_63 = r_i - p * q**0.5 >= 0
```

## Equação 6.4 — Segunda restrição sobre a média

$$
\boxed{r_i-p\sqrt q\leq1-\sqrt q}
$$

**Aplicação:** garantir que a probabilidade inicial recuperada pela equação 4.6 não seja maior que 1.

```python
condition_64 = (
    r_i - p * q**0.5 <= 1 - q**0.5
)
```

## Equação 6.5 — Intervalo permitido para p em função de r_i e q

$$
\boxed{
1-\frac{1-r_i}{\sqrt q}
\leq p\leq
\frac{r_i}{\sqrt q}
}
$$

**Aplicação:** verificar se um valor de $p$ é compatível com a média final $r_i$ de cada processo.

```python
lower_p_i = 1 - (1 - r_i) / (q**0.5)
upper_p_i = r_i / (q**0.5)

valid_p_i = lower_p_i <= p <= upper_p_i
```

## Equação 6.6 — Menor média possível

$$
\boxed{r_{\min}=p\sqrt q}
$$

**Aplicação:** determinar o limite inferior para as médias finais possíveis, dados $p$ e $q$.

```python
r_min = p * q**0.5
```

## Equação 6.7 — Maior média possível

$$
\boxed{r_{\max}=1-(1-p)\sqrt q}
$$

**Aplicação:** determinar o limite superior para as médias finais possíveis.

```python
r_max = 1 - (1 - p) * q**0.5
```

## Equação 6.8 — Restrição superior para p

$$
\boxed{p\leq\frac{r_i^2}{C+r_i^2}}
$$

**Aplicação:** estabelecer um limite superior adicional para $p$, considerando a média $r_i$ e a covariância $C$.

```python
upper_bound_p = r_i**2 / (C + r_i**2)
valid = p <= upper_bound_p
```

## Equação 6.9 — Restrição não linear

$$
\boxed{
1-\frac{1-r_i}{\sqrt C}\sqrt{p-p^2}\leq p
}
$$

**Aplicação:** impor outra condição necessária para a existência de parâmetros válidos.

```python
condition_69 = (
    1 - ((1 - r_i) / (C**0.5)) * (p - p**2)**0.5
    <= p
)
```

## Equação 6.10 — Forma reorganizada da restrição

O artigo define:

$$
A:=\frac{1-r_i}{\sqrt C}
$$

e escreve:

$$
\boxed{p+A\sqrt{p-p^2}-1\geq0}
$$

**Aplicação:** reorganizar a desigualdade 6.9 para analisar a região de valores possíveis.

```python
A = (1 - r_i) / (C**0.5)

condition_610 = (
    p + A * (p - p**2)**0.5 - 1 >= 0
)
```

## Equação 6.11 — Equação de igualdade associada à fronteira

$$
\boxed{p=1-A\sqrt{p-p^2}}
$$

**Aplicação:** encontrar os pontos de igualdade que delimitam a região permitida para $p$. O artigo observa que a solução depende de $A$, portanto dos valores de $r_i$ e $C$.

```python
def equation_611_residual(p, A):
    return p - (1 - A * (p - p**2)**0.5)
```

A função retorna zero quando a igualdade é satisfeita. Para encontrar a raiz numericamente, seria necessário aplicar um método de busca de raízes.

**Observação:** as expressões da seção 6 envolvem divisões e raízes. Antes de avaliá-las numericamente, é preciso verificar os domínios: por exemplo, $C>0$ nas equações que dividem por $\sqrt C$, e $q>0$ nas expressões que dividem por $\sqrt q$. Os casos-limite devem ser tratados separadamente.

---

# 7. Discussion

A seção 7 discute as implicações do método e sua eficiência computacional. Ela não introduz novas equações numeradas.

## Complexidade computacional

O artigo afirma que o algoritmo requer operações da ordem de:

$$
O(N\times B)
$$

onde:

- $N$ é o número de trens de spikes;
- $B$ é o número de bins por trem.

**Aplicação:** estimar como o custo de geração cresce com a quantidade de trens e com o comprimento temporal de cada trem.

```python
for i in range(N):
    for t in range(B):
        # Gerar o estado do processo i no bin t
        pass
```

O ponto destacado pelo artigo é que o custo cresce linearmente com $N$, embora o número de pares de trens — e, portanto, o número de covariâncias pareadas possíveis — cresça quadraticamente.

O artigo também observa que a geração pode ser paralelizada por trem e por bin.

---

# Resumo funcional das equações

| Seção | Equação | Função principal |
|---|---:|---|
| 3 | 3.1 | Verificar normalização das probabilidades. |
| 3 | 3.2 | Calcular a média final de $x$. |
| 3 | 3.3 | Calcular a média final de $y$. |
| 3 | 3.4 | Calcular a covariância entre $x$ e $y$. |
| 3 | 3.5 | Calcular a variância do trem de referência. |
| 3 | 3.6–3.7 | Recuperar probabilidades iniciais a partir das médias finais. |
| 3 | 3.8 | Recuperar $q$ a partir da covariância. |
| 4 | 4.1 | Calcular a distribuição conjunta de $N$ processos. |
| 4 | 4.2 | Calcular a média final de cada processo. |
| 4 | 4.3–4.4 | Definir e expressar a covariância de um par. |
| 4 | 4.5 | Covariância comum entre quaisquer dois processos. |
| 4 | 4.6–4.7 | Recuperar os parâmetros iniciais. |
| 5 | 5.1 | Permitir covariâncias diferentes entre pares. |
| 6 | 6.1–6.11 | Delimitar combinações matematicamente permitidas. |
| 7 | — | Discutir eficiência, paralelização e aplicações. |

---

# Cuidados ao transformar as equações em código

1. **Não confundir PMF com amostragem.** `bernoulli_pmf()` calcula probabilidades; `bernoulli()` gera uma realização aleatória.

2. **Não confundir $q$ com a probabilidade individual de cópia.** Na seção 4, a probabilidade de cópia é $\sqrt q$.

3. **Não confundir média com sequência temporal.** Dois trens podem ter a mesma média e sequências de spikes diferentes.

4. **Não confundir covariância com coeficiente de correlação de Pearson.** O artigo usa covariância, não a covariância normalizada pelo produto dos desvios-padrão.

5. **Verificar os limites das probabilidades.** Valores calculados para $p_i$, $q$ e $p$ precisam respeitar os domínios matemáticos exigidos pelo algoritmo.

6. **Distinguir valor teórico de estimativa amostral.** Uma simulação finita normalmente produz valores próximos, mas não necessariamente idênticos, aos valores previstos pelas equações.

## Referência

Niebur, E. (2007). *Generation of Synthetic Spike Trains with Defined Pairwise Correlations*. Neural Computation, 19(7), 1720–1738. DOI: 10.1162/neco.2007.19.7.1720.
