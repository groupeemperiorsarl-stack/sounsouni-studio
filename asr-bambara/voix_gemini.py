"""Chaque jour : fait lire par Gemini (clé gratuite GEMINI_API_KEY) des phrases du commerce pas encore lues,
coupe l'audio phrase par phrase (silences), garde seulement les paquets où le nombre de phrases correspond,
puis range le paquet du jour dans le R2 privé : asr-bambara/voix/AAAA-MM-JJ_HHMM.tar.gz
Arrêt propre dès que le quota gratuit est atteint (erreur 429)."""
import os, sys, json, time, base64, io, tarfile, datetime, random, urllib.request, urllib.error
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import r2, lister, PREFIXE, SEAU
from phrases import tout, cle

CLE = os.environ.get('GEMINI_API_KEY', '')
MODELES = ['gemini-2.5-flash-preview-tts', 'gemini-2.5-flash-tts', 'gemini-2.5-pro-preview-tts']
VOIX = ['Kore', 'Puck', 'Charon', 'Fenrir', 'Aoede', 'Leda', 'Orus', 'Zephyr', 'Algenib', 'Achird', 'Sulafat', 'Gacrux']
PAR_DEMANDE = int(os.environ.get('PAR_DEMANDE', '10'))
DEMANDES = int(os.environ.get('DEMANDES', '12'))

def tts(texte, voix):
    corps = {'contents': [{'parts': [{'text': texte}]}],
             'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': voix}}}}}
    for m in MODELES:
        u = f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={CLE}'
        q = urllib.request.Request(u, data=json.dumps(corps).encode(), headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(q, timeout=180) as r: d = json.load(r)
            b = d['candidates'][0]['content']['parts'][0]['inlineData']['data']
            return np.frombuffer(base64.b64decode(b), dtype='<i2').astype(np.float32) / 32768, 24000
        except urllib.error.HTTPError as e:
            if e.code == 429: raise
            if e.code in (400, 404): continue
            raise
    raise RuntimeError('aucun modèle de voix Gemini disponible')

def couper(a, sr, n, textes=None):
    """Coupe sur les plus longs silences : n morceaux exactement, sinon None."""
    f = int(sr * 0.02); e = np.array([np.sqrt((a[i:i + f] ** 2).mean() + 1e-12) for i in range(0, len(a) - f, f)])
    seuil = max(e.max() * 0.03, 1e-3); sil = e < seuil
    zones, i = [], 0
    while i < len(sil):
        if sil[i]:
            j = i
            while j < len(sil) and sil[j]: j += 1
            if i > 0 and j < len(sil): zones.append((j - i, (i + j) // 2))
            i = j
        else: i += 1
    if len(zones) < n - 1: return None
    coupes = sorted(c for _, c in sorted(zones, reverse=True)[:n - 1])
    z = sorted(zones, reverse=True)
    if n > 1 and z[n - 2][0] * 0.02 < 0.45: return None   # pauses trop courtes : douteux
    if len(z) >= n and n > 1 and z[n - 1][0] > 0.85 * z[n - 2][0]: return None   # une autre pause presque aussi longue : douteux
    bornes = [0] + [c * f for c in coupes] + [len(a)]
    out = []
    for x, y in zip(bornes, bornes[1:]):
        m = a[x:y]; k = np.where(np.abs(m) > seuil)[0]
        if len(k) == 0: return None
        m = m[max(0, k[0] - int(0.15 * sr)): k[-1] + int(0.2 * sr)]
        if len(m) < 0.6 * sr or len(m) > 20 * sr: return None
        out.append(m)
    if textes:   # chaque morceau doit avoir une durée en rapport avec la longueur de sa phrase
        r = [len(m) / sr / max(len(t), 1) for m, t in zip(out, textes)]; med = sorted(r)[len(r) // 2]
        if any(x > 2.2 * med or x < med / 2.2 for x in r): return None
    return out

def main():
    if not CLE: print('Pas de clé GEMINI_API_KEY : rien à faire.'); return
    c = r2()
    if c is None: print('Clés R2 absentes : les voix ne peuvent pas être rangées. Rien à faire.'); return
    faites = set()
    for k in lister(c, 'voix/'):
        if k.endswith('.json'): faites |= set(json.loads(c.get_object(Bucket=SEAU, Key=k)['Body'].read()))
    reste = [s for s in tout() if cle(s) not in faites]
    print(len(faites), 'phrases déjà lues ;', len(reste), 'restantes')
    if not reste:   # tout est lu : on recommence avec d'autres voix (variété)
        reste = tout(); random.shuffle(reste)
    buf = io.BytesIO(); tar = tarfile.open(fileobj=buf, mode='w:gz'); man, cles = [], []
    for d in range(DEMANDES):
        lot = reste[d * PAR_DEMANDE:(d + 1) * PAR_DEMANDE]
        if not lot: break
        voix = random.choice(VOIX)
        texte = ('Lis ces phrases en bambara, lentement et clairement, comme un commerçant de Bamako. '
                 'Fais une pause de deux secondes entre chaque phrase. Ne lis pas les numéros.\n\n' + '\n\n'.join(lot))
        try: a, sr = tts(texte, voix)
        except urllib.error.HTTPError as e:
            print('Quota Gemini atteint (', e.code, ') : arrêt pour aujourd\'hui.'); break
        except Exception as e:
            print('Erreur :', e); continue
        morceaux = couper(a, sr, len(lot), lot)
        if morceaux is None: print(f'demande {d + 1} : découpage incertain, paquet jeté'); continue
        for s, m in zip(lot, morceaux):
            k = cle(s); b = io.BytesIO(); sf.write(b, m, sr, format='FLAC'); b.seek(0)
            ti = tarfile.TarInfo(f'{k}_{voix}.flac'); ti.size = len(b.getvalue()); tar.addfile(ti, b)
            man.append({'audio': f'{k}_{voix}.flac', 'texte': s, 'cle': k, 'voix': voix}); cles.append(k)
        print(f'demande {d + 1} : {len(lot)} phrases gardées (voix {voix})'); time.sleep(25)
    if not man: print('Aucune phrase gardée aujourd\'hui.'); return
    mb = json.dumps(man, ensure_ascii=False).encode(); ti = tarfile.TarInfo('liste.json'); ti.size = len(mb); tar.addfile(ti, io.BytesIO(mb)); tar.close()
    nom = datetime.datetime.utcnow().strftime('%Y-%m-%d_%H%M')
    c.put_object(Bucket=SEAU, Key=f'{PREFIXE}voix/{nom}.tar.gz', Body=buf.getvalue())
    c.put_object(Bucket=SEAU, Key=f'{PREFIXE}voix/{nom}.json', Body=json.dumps(cles).encode())
    print(f'Rangé : {len(man)} phrases dans voix/{nom}.tar.gz')
    if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write(f'- Voix Gemini du jour : {len(man)} phrases\n')

if __name__ == '__main__': main()
