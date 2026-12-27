"""İki bilinen kuralın seçimi. Yalnız üretilmiş veriler. Python 3.9+ CPU."""
from itertools import product
from fractions import Fraction
from math import comb


def iki_kural(x):
    # Beş bitin tekliği ve ikinci bit çıkarıldığında kalanların tekliği.
    return sum(x) % 2, (sum(x) - x[1]) % 2


def oylama(n, p):
    """n bağımsız işaretin kaçının doğru yolu gösterdiğinin tam dağılımı."""
    for k in range(n + 1):
        yield k, comb(n, k) * p ** k * (1 - p) ** (n - k)


def deney(n, p):
    """N ve U dönüşlerinde işaretler bağımsız. Beraberlikte ikisi de N seçer."""
    panel = [iki_kural(x) for x in product((0, 1), repeat=5)]
    celiski = [y for y in panel if y[0] != y[1]]
    if len(celiski) != 16:
        raise ValueError("Çelişki sayısı")
    j = tek = Fraction(0)
    for (k, a), (m, b) in product(oylama(n, p), repeat=2):
        # İlk dalda k tane N, ikinci dalda m tane U oyu var.
        i, h = int(2 * k < n), int(2 * m > n)
        j += a * b * sum(y[i] == y[0] and y[h] == y[1] for y in celiski) / len(celiski)
        tek += a * b * sum((y[i] == y[0]) + (y[h] == y[1]) for y in panel) / (2 * len(panel))
    return j, tek


def ornek():
    print("Yapay örnek · bilinen iki kural, bağımsız işaretler")
    print("İşaret adedi   İşaret isabeti    J    Ortalama tek dal doğruluğu")
    p = Fraction(3, 4)
    if deney(0, p) != (0, p) or deney(1, p)[0] != p * p:
        raise ValueError("İpucusuz veya tek işaretli sınama")
    for n in (0, 1, 3, 7):
        for isabet in ((p,) if n == 0 else (p, 1 - p)):
            j, tek = deney(n, isabet)
            if n:
                # Tek sayıda oylamada her iki dalın da doğru seçim olasılığı.
                olasilik = sum(w for k, w in oylama(n, isabet) if 2 * k > n)
                if j != olasilik ** 2:
                    raise ValueError("İki dalın ortak isabeti")
            etiket = f"{float(isabet):.0%}" if n else "yok"
            print(f"{n:8d} {etiket:16s} {float(j):8.2%} {float(tek):16.2%}")
    print("İki kural da sabit. Değişen tek şey seçimi etkileyen kanıt.")


if __name__ == "__main__":
    ornek()
