"""Phrases du commerce (bambara de la rue + mots français), pour fabriquer des voix d'entraînement.
Phrases écrites à la main + phrases fabriquées par modèles (produits, quartiers, nombres en bambara).
Chaque phrase a un numéro fixe (empreinte du texte) : une phrase sur dix sert seulement à l'examen."""
import hashlib, itertools, random

FIXES = """Ne ye commande kɛ kunu, a bɛ na waati jumɛn ?
Ne ka commande ma se fɔlɔ, i bɛ se ka n dɛmɛ wa ?
Livraison bɛ kɛ bi wa, walima sini ?
Ne b'a fɛ ka n ka colis ta point de retrait la.
Point de retrait min ka surun ne la, o bɛ min ?
N ye wari sara Orange Money fɛ, i y'a sɔrɔ wa ?
Ne bɛ se ka sara Moov Money fɛ wa ?
Ne b'a fɛ ka sara n'a nana, paiement à la livraison.
I ka livreur bɛ min sisan ?
Livreur y'i wele, i ma jaabi kɛ.
Ne ka téléphone numéro ye nin ye, i bɛ se ka n wele.
Nin minɛn ma ɲi, ne b'a fɛ k'a segin.
Ne b'a fɛ ka nin minɛn falen ni wɛrɛ ye.
Wari bɛ segin ne ma wa, ni minɛn ma ɲi ?
Taille min bɛ n bolo, o ye trente-neuf ye.
Kulɛri wɛrɛ bɛ yen wa ? Ne b'a fɛ ka bulaman ta.
Promotion bɛ yen bi wa ?
Ni ne ye caman san, songɔ bɛ jigin wa ?
I ka boutique bɛ min Bamako ?
Ne b'a fɛ ka n ka boutique dayɛlɛ Sounsouni kan.
Ne bɛ se ka n ka minɛnw feere application kɔnɔ wa ?
Ne ma se ka don n ka compte kɔnɔ, code ma na.
Ne ye n ka mot de passe ɲinɛ.
Application bɛ Play Store kan wa ?
Ne ye minɛn dɔ ye Alibaba kan, i bɛ se k'a lase Bamako wa ?
Colis bɛ bɔ Chine, a bɛ tile joli kɛ sira la ?
Pôle Sounsouni Chine bɛ min ?
Douane wari bɛ sara wa, walima a bɛ songɔ kɔnɔ ?
Ne b'a fɛ ka kilo kelen ci Chine ka na Bamako.
Avion la, kilo kelen songɔ ye joli ye ?
Bateau la, a bɛ kalo joli kɛ ?
Ne ka colis sera wa ? Numéro de suivi filɛ nin ye.
I ye n ka commande annuler mun na ?
Ne b'a fɛ ka facture sɔrɔ.
I ni ce, i ka kɛnɛ wa ? Ne bɛ ka minɛn dɔ ɲini.
Aw ni sɔgɔma, aw bɛ bazin feere wa ?
Nin sanbara in songɔ ye joli ye ?
A ka gɛlɛn kojugu, i bɛ se ka dɔ bɔ a la wa ?
A' ye n dɛmɛ, n ka commande tununna.
Barika, ne y'a sɔrɔ, a ka ɲi kosɛbɛ.
Ne bɛna avis dɔ to i ye, i ka baara ka ɲi.
Ne b'a fɛ ka nin minɛn mara favoris la.
Panier kɔnɔ, minɛn saba bɛ yen.
Ne b'a fɛ ka adresse yɛlɛma.
Ne sigilen bɛ Kalaban Coura, ACI ka surun.
I bɛ se ka na n ta n ka baarakɛyɔrɔ la wa ?
Ne bɛna sini sɔgɔma, i kana taa fɔlɔ.
Express livraison bɛ kɛ lɛrɛ joli kɔnɔ ?
Ne b'a fɛ ka étiquette dilan n ka minɛnw kama.
Caisse Gestion Pro bɛ baara kɛ cogo di ?""".split('\n')

PRODUITS = ['bɔrɔ', 'sanbara', 'fini', 'telefɔni', 'chargeur', 'écouteurs', 'montre', 'sac à main', 'parfum', 'crème',
            'pagne', 'bazin', 'malo', 'sukaro', 'tulu', 'tile kuran pano', 'batterie', 'ventilateur', 'télévision',
            'chaussures', 'robe', 'chemise', 'casquette', 'lunettes', 'savon', 'mèches', 'perruque', 'ordinateur', 'clé USB', 'tasse']
QUARTIERS = ['Kalaban Coura', 'Badalabougou', 'Hamdallaye', 'ACI 2000', 'Kati', 'Sébénikoro', 'Lafiabougou', 'Magnambougou',
             'Sotuba', 'Faladié', 'Niamakoro', 'Banankabougou', 'Djicoroni', 'Missira', 'Médina Coura', 'Sogoniko',
             'Torokorobougou', 'Daoudabougou', 'Kalaban Coro', 'Senou', 'Yirimadio', 'Bacodjicoroni', 'Quinzambougou', 'Lafiabougou Koda']
NOMBRES = ['kelen', 'fila', 'saba', 'naani', 'duuru', 'wɔɔrɔ', 'wolonwula', 'seegin', 'kɔnɔntɔn', 'tan']
PRIX = ['waa kelen', 'waa fila', 'waa saba', 'waa duuru', 'waa tan', 'waa tan ni duuru', 'waa mugan', 'waa bi saba', 'waa bi duuru', 'waa kɛmɛ']
JOURS = ['bi', 'sini', 'kunu', 'ntɛnɛn', 'tarata', 'araba', 'alamisa', 'juma', 'sibiri', 'kari']

MODELES = [
    'Ne b\'a fɛ ka {p} {n} san.',
    '{P} songɔ ye joli ye ?',
    'I bɛ se ka {p} lase {q} wa ?',
    'Ne sigilen bɛ {q}, livraison bɛ joli ye ?',
    '{P} in songɔ ye {x} ye.',
    'Ne ye {p} {n} commande kɛ {j}.',
    'I ka {p} bɛ yen wa ? Ne b\'a fɛ ka {n} ta.',
    'Livreur bɛ se {q} waati jumɛn ?',
    'N ye {x} sara Orange Money fɛ {p} kama.',
    'Point de retrait min bɛ {q}, ne bɛna taa n ka {p} ta yen.',
    '{P} {n} ni livraison, a bɛɛ lajɛlen ye {x} ye.',
    'Ne ka {p} ma se {q} fɔlɔ.',
    'Ne b\'a fɛ ka {p} segin, a ma ɲi.',
    'I bɛ {p} feere {x} wa ?',
    'A' + "'" + ' ye {p} {n} lase n ma {q} {j}.',
]

def tout():
    """Toutes les phrases, dans un ordre fixe (mélangé une fois pour toutes)."""
    out = list(FIXES)
    r = random.Random(2026)
    for m in MODELES:
        for _ in range(60):
            p = r.choice(PRODUITS)
            out.append(m.format(p=p, P=p[0].upper() + p[1:], q=r.choice(QUARTIERS), n=r.choice(NOMBRES), x=r.choice(PRIX), j=r.choice(JOURS)))
    vu, res = set(), []
    for s in out:
        if s not in vu: vu.add(s); res.append(s)
    r.shuffle(res)
    return res

def cle(s): return hashlib.sha1(s.encode()).hexdigest()[:10]
def examen(s): return int(cle(s), 16) % 10 == 0   # une phrase sur dix : examen seulement

if __name__ == '__main__':
    t = tout(); print(len(t), 'phrases dont', sum(map(examen, t)), 'pour l\'examen'); print('\n'.join(t[:12]))
