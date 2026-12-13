"""Comprobación adicional del valor p discreto bajo el modelo ideal sin límite de búsqueda.
La referencia coincide con el soporte teórico del estudio. Los 200 tiempos
observados se obtienen del JSON que vuelve a calcular dominios.py.
Uso: python -B contraste_discreto.py /ruta/al/paquete_1.4
"""

import sys, json, math
from fractions import Fraction
from pathlib import Path
from bisect import bisect_right

if not __debug__:
    raise RuntimeError("Ejecutar sin -O")


def bounds(obs, bits, last):
    M = 2**bits
    n = len(obs)
    assert 2 <= last <= M + 1 and 2 <= min(obs) <= max(obs) <= M + 1 and sorted(obs) == obs
    # A_t = n P(T>t) con denominador 2^(bits*(t-1)).
    survival_num = n
    best = Fraction(0)
    for t in range(2, max(obs) + 1):
        survival_num *= M + 1 - t
        denom = 1 << (bits * (t - 1))
        value = abs(Fraction(survival_num, denom) - (n - bisect_right(obs, t)))
        if value > best:
            best = value
            at = t
    # Desde el último observado la diferencia solo puede decrecer.
    if best == 0:
        return Fraction(0), None, "1", "1"
    d = best / n
    # U_t=n-K_t es el número de tiempos de primera repetición aún mayores que t.
    # D<d requiere |U_t - A_t| < n*d para cada t. Para un U_(t-1)=u conocido,
    # los u supervivientes siguen siendo independientes condicionalmente y
    # repiten en el siguiente paso con probabilidad (t-1)/M. Por tanto
    # U_t | U_(t-1)=u sigue Binom(u,(M-t+1)/M).
    # Se propagan intervalos que redondean hacia fuera en enteros de punto fijo.
    scale = 10**50
    alive = {n: (scale, scale)}
    survival_num = n
    for t in range(2, last + 1):
        survival_num *= M + 1 - t
        exponent = bits * (t - 1)
        # Enteros en el intervalo abierto (A_t - n*d,A_t + n*d).
        bexp = best.denominator.bit_length() - 1
        assert (1 << bexp) == best.denominator
        e = max(bexp, exponent)
        center = survival_num << (e - exponent)
        radius = best.numerator << (e - bexp)
        lo = max(0, ((center - radius) >> e) + 1)
        hi = min(n, ((center + radius - 1) >> e))
        if t == M + 1:
            alive = {0: (sum(a for a, b in alive.values()), sum(b for a, b in alive.values()))}
            break
        hits = {}
        for u, (low, high) in alive.items():
            # v supervivientes al paso siguiente, l=u-v repeticiones nuevas.
            if u < lo:
                continue
            mass = pow(M + 1 - t, u)
            shift = bits * u
            mask = (1 << shift) - 1
            for v in range(u, lo - 1, -1):
                if v <= hi:
                    a, b = hits.get(v, (0, 0))
                    hits[v] = (a + ((low * mass) >> shift), b + ((high * mass + mask) >> shift))
                if v > lo:
                    mass, remainder = divmod(mass * v * (t - 1), (M + 1 - t) * (u - v + 1))
                    assert remainder == 0
        alive = hits
    # 1-P(D<d hasta t) es cota inferior. 1-P(D<d hasta t y U_t=0)
    # es cota superior porque U_t=0 ya no puede cruzar la banda.
    lower = max(0, scale - sum(h for _, h in alive.values()))
    upper = scale - alive.get(0, (0, 0))[0]
    assert 0 <= lower <= upper <= scale

    def display(k):
        return str(k // scale) + "." + str(k % scale).zfill(50)

    return d, at, display(lower), display(upper)


def small_check():
    # Comprobación exhaustiva independiente por enumeración de los tiempos.
    from itertools import product, combinations_with_replacement

    cases = 0
    for bits in (1, 2, 3):
        m = 2**bits
        support = list(range(2, m + 2))
        cdf = {
            j: 1 - Fraction(math.prod(m - r for r in range(1, j)), m ** (j - 1))
            for j in range(1, m + 2)
        }
        pmf = {j: cdf[j] - cdf[j - 1] for j in support}
        for n in (2, 3, 4):

            def direct(values):
                return max(abs(Fraction(sum(v <= j for v in values), n) - cdf[j]) for j in support)

            prob = {}
            for values in product(support, repeat=n):
                q = direct(values)
                prob[q] = prob.get(q, 0) + math.prod(pmf[x] for x in values)
            assert sum(prob.values()) == 1
            for sample in combinations_with_replacement(support, n):
                d, at, lo, hi = bounds(list(sample), bits, m + 1)
                exact = sum(v for k, v in prob.items() if k >= direct(sample))
                assert d == direct(sample) and Fraction(lo) <= exact <= Fraction(hi)
                cases += 1
    return cases


if __name__ == "__main__":
    M = 2**16
    obs = sorted(
        r["evaluated"]
        for r in json.loads(
            (Path(sys.argv[1]) / "study/results/core/birthday_trials.json").read_text()
        )
    )
    n = len(obs)
    assert n == 200 and max(obs) < 10000
    cases = small_check()
    d, at, lower, upper = bounds(obs, 16, 2700)
    print(
        json.dumps(
            dict(
                model="200 independent uncensored first-repeat times on 65536 equiprobable values",
                observed_D=float(d),
                observed_max_at=at,
                lower_bound_inclusive=lower,
                upper_bound_inclusive=upper,
                last_step=2700,
                small_cases_verified=cases,
                scale="10^50",
                reference="P(D >= D_observed)",
            ),
            indent=2,
        )
    )
