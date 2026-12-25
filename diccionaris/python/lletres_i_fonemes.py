"""
Quin tros de la transcripció correspon a unes lletres de la paraula.

    numèrics, acaba en "èrics", numˈəɾits  ->  ˈəɾits

No és cap pas del workflow: ho fa servir el corregir_transcripcions.py per a la
cerca per lletres. A la col_10 no hi diu enlloc quin fonema surt de cada lletra,
i aquí s'aparellen: es parteix la paraula en grafies ("ll", "ny", "qu"… compten
com una) i es busca el repartiment de fonemes que costa menys, on costar vol dir
apartar-se del que cada grafia acostuma a sonar (SONS).

NO ÉS CAP REGLA DE PRONÚNCIA. SONS només serveix per trobar la frontera entre
una grafia i la del costat: una transcripció estranya s'aparella igual, pagant.
Quan es paga molt a la vora de les lletres que es busquen (un estrangerisme, una
sigla), el tros surt marcat com a dubtós, i és qui ho mira qui ha de decidir.

    python3 diccionaris/python/lletres_i_fonemes.py      # se s'autocomprova
"""

import re

ACCENTS = "ˈˌ"
VOCALS_FONETIQUES = set("aeiouəɛɔ")
SEMIVOCALS = set("jw")
VOCALS_ESCRITES = set("aeiouàèéíòóúïüáäâåãëêìîöôøùûæ")

# "qu" i "gu" només són una grafia davant de e i i: a "quatre" i a "arguït" la u sona.
GRAFIES = re.compile(r"l·l|ll|ny|ss|rr|ch|[qg]u(?=[eéèií])|.", re.DOTALL)

# El que cada grafia acostuma a sonar, a qualsevol dels quatre dialectes.
SONS = {grafia: set(sons.split()) for grafia, sons in {
    "a": "a ə ɛ e", "à": "a", "á": "a", "e": "e ɛ ə a", "é": "e", "è": "ɛ ə e",
    "i": "i j", "í": "i", "ï": "i j", "o": "o ɔ u", "ó": "o", "ò": "ɔ",
    "u": "u w", "ú": "u", "ü": "w u", "y": "i j",
    "b": "b β p bb", "c": "k s ɡ", "ch": "k tʃ ʃ", "ç": "s z", "d": "d ð t", "f": "f v",
    "g": "ɡ ɣ ʒ dʒ tʃ k ɡɡ", "gu": "ɡ ɣ", "j": "ʒ dʒ j", "k": "k ɡ", "l": "l",
    "ll": "ʎ j", "l·l": "l ll", "m": "m ɱ n", "n": "n ŋ ɱ m ɲ", "ny": "ɲ", "p": "p b",
    "q": "k ɡ", "qu": "k ɡ", "r": "r ɾ", "rr": "r", "s": "s z ʃ ʒ", "ss": "s",
    "t": "t d", "v": "v b β", "w": "w b β v ɡw", "x": "ʃ ks ɡz tʃ ʒ ts dz dʒ s", "z": "z s dz",
    "ñ": "ɲ", "h": "χ",
}.items()}

# A partir d'aquí, el repartiment d'una grafia no és de fiar.
DUBTOS = 2

_costos = {}


def _cost(grafia, sons):
    """El que costa que aquesta grafia soni així (sense accents)."""
    clau = (grafia, sons)
    if clau not in _costos:
        _costos[clau] = _calcular_cost(grafia, sons)
    return _costos[clau]


def _calcular_cost(grafia, sons):
    usuals = SONS.get(grafia, ())
    if sons in usuals:
        return 0
    lletra = grafia[0].isalpha()
    vocal = grafia[0] in VOCALS_ESCRITES
    if not sons:
        # La i de "roig" i "caixa", i les consonants finals, callen sovint.
        return 0 if not lletra or grafia == "h" else 0.4 if grafia == "i" else 2.5 if vocal else 0.5
    if len(sons) == 1:
        if not lletra:
            return 0 if sons == " " else 3
        if sons == " ":
            return 4
        if vocal:
            return 1 if sons in VOCALS_FONETIQUES else 2 if sons in SEMIVOCALS else 4
        return 4 if sons in VOCALS_FONETIQUES else 2 if sons in SEMIVOCALS else 1
    # Dos fonemes: el de la grafia i un d'afegit, davant o darrere.
    return 1.5 + min(_cost(grafia, sons[0]) + (sons[1] in VOCALS_FONETIQUES),
                     _cost(grafia, sons[1]) + (sons[0] in VOCALS_FONETIQUES))


def aparellar(grafies, transcripcio):
    """(fronteres, costos): on comença a la transcripció el tros de cada grafia
    (i una de més, el final) i el que ha costat cadascuna.

    None si no hi ha manera: més de dos fonemes per grafia."""
    # L'accent va amb la vocal que té darrere: mai no en queda separat.
    inicis, sons = [], []
    inici = 0
    for posicio, simbol in enumerate(transcripcio):
        if simbol not in ACCENTS:
            inicis.append(inici)
            sons.append(simbol)
            inici = posicio + 1
    inicis.append(len(transcripcio))
    sons = "".join(sons)
    n, m = len(grafies), len(sons)

    infinit = float("inf")
    millor = [0] + [infinit] * m
    passos = []
    for i, grafia in enumerate(grafies):
        # Quants fonemes queden per a les grafies de darrere: ni més de dos per
        # a cadascuna, i d'aquí endavant no cal mirar el que no hi arribaria.
        minim = m - 2 * (n - i - 1)
        nou = [infinit] * (m + 1)
        pas = [0] * (m + 1)
        for j in range(max(0, minim), min(m, 2 * (i + 1)) + 1):
            triat, quants = infinit, 0
            for k in (1, 0, 2):
                if k <= j and millor[j - k] < infinit:
                    cost = millor[j - k] + _cost(grafia, sons[j - k:j])
                    if cost < triat:
                        triat, quants = cost, k
            nou[j], pas[j] = triat, quants
        millor = nou
        passos.append(pas)
    if millor[m] == infinit:
        return None

    fronteres, costos = [m], []
    for grafia, pas in zip(reversed(grafies), reversed(passos)):
        j = fronteres[-1]
        fronteres.append(j - pas[j])
        costos.append(_cost(grafia, sons[j - pas[j]:j]))
    return [inicis[j] for j in reversed(fronteres)], costos[::-1]


def llocs(paraula, lletres, mode):
    """On són les lletres dins de la paraula: [(de, a), ...]."""
    if mode == "exacta":
        return [(0, len(paraula))] if paraula == lletres else []
    if mode == "comenca":
        return [(0, len(lletres))] if paraula.startswith(lletres) else []
    if mode == "acaba":
        return [(len(paraula) - len(lletres), len(paraula))] if paraula.endswith(lletres) else []
    trobats, de = [], paraula.find(lletres)
    while de >= 0:
        trobats.append((de, de + len(lletres)))
        de = paraula.find(lletres, de + len(lletres))
    return trobats


def grafies_i_llocs(paraula, lletres, mode):
    """(grafies, [(primera, darrera), ...]) amb els llocs comptats en grafies.

    Els que en parteixen una pel mig no hi són: la "l" de "ll" no sona "ʎ" ni
    deixa de sonar-hi, i la "n" de "ny" tampoc."""
    grafies = GRAFIES.findall(paraula)
    fronteres, posicio = {0: 0}, 0
    for i, grafia in enumerate(grafies, 1):
        posicio += len(grafia)
        fronteres[posicio] = i
    return grafies, [(fronteres[de], fronteres[a]) for de, a in llocs(paraula, lletres, mode)
                     if de in fronteres and a in fronteres]


def trossos(grafies, on, transcripcio):
    """[(de, a, dubtós), ...] dins de la transcripció, un per cada lloc de
    grafies_i_llocs(). None si no s'han pogut aparellar."""
    aparellat = aparellar(grafies, transcripcio)
    if aparellat is None:
        return None
    fronteres, costos = aparellat
    # Les grafies del costat també compten: si la seva frontera balla, la nostra
    # també.
    return [(fronteres[de], fronteres[a], max(costos[max(0, de - 1):a + 1]) >= DUBTOS)
            for de, a in on]


def provar():
    for paraula, lletres, mode, transcripcio, esperat in (
            ("numèrics", "mèrics", "acaba", "numˈəɾits", ["mˈəɾits"]),
            ("numèrics", "mèrics", "acaba", "numˈɛɾiks", ["mˈɛɾiks"]),
            ("alfanumèrica", "mèri", "conte", "alfanumˈɛɾikɛ", ["mˈɛɾi"]),
            ("electromèric", "ct", "conte", "əlˌɛttɾomˈəɾik", ["tt"]),
            ("cotxe", "tx", "conte", "kˈotʃe", ["tʃ"]),
            ("roig", "ig", "acaba", "rˈɔtʃ", ["tʃ"]),
            ("platja", "tj", "conte", "plˈadʒə", ["dʒ"]),
            ("guerra", "guer", "comenca", "ɡˈɛrə", []),      # parteix la rr
            ("guerra", "gue", "comenca", "ɡˈɛrə", ["ɡˈɛ"]),
            ("quatre", "qua", "comenca", "kwˈatɾə", ["kwˈa"]),
            ("cavall", "l", "acaba", "kəβˈaʎ", []),
            ("cavall", "ll", "acaba", "kəβˈaʎ", ["ʎ"]),
            ("examen", "x", "conte", "əɡzˈamən", ["ɡz"]),
            ("al·lostèrics", "l·l", "conte", "əllostˈəɾits", ["ll"]),
            ("cantar", "ar", "acaba", "kəntˈa", ["ˈa"]),
            ("fulgurant", "ant", "acaba", "fulɣuɾˈan", ["ˈan"]),
            ("cloent-vos-em", "vos", "conte", "kluˈembuzəm", ["buz"]),
            ("banana", "an", "conte", "bənˈanə", ["ən", "ˈan"]),
            ("gos", "gos", "exacta", "ɡˈos", ["ɡˈos"])):
        grafies, on = grafies_i_llocs(paraula, lletres, mode)
        surt = [transcripcio[de:a] for de, a, _ in trossos(grafies, on, transcripcio)]
        assert surt == esperat, (paraula, lletres, surt, esperat)
    assert aparellar(["a"], "abc") is None
    print("lletres_i_fonemes: tot bé")


if __name__ == "__main__":
    provar()
