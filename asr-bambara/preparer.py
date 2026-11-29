"""Prépare les données de la nuit dans donnees/ :
1. vraie parole bambara publique (jeu « afvoices » publié par soynade-research, licence CC-BY-SA 4.0) : quelques morceaux
   différents chaque nuit (rotation), sans jamais prendre les phrases de l'examen ;
2. toutes les phrases du commerce lues par Gemini (R2 privé), sauf celles réservées à l'examen.
Sortie : donnees/entrainement.json (format NeMo) + donnees/examen_commerce.jsonl"""
import os, sys, io, json, tarfile, datetime, urllib.request
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import r2, lister, norm, lire_jsonl, ecrire_jsonl, DOSSIER, PREFIXE, SEAU
from phrases import examen

JEU = 'https://huggingface.co/datasets/soynade-research/Bambara-Speech-Translation-Data/resolve/main/data-{:05d}-of-00106.arrow'
NB_MORCEAUX = int(os.environ.get('MORCEAUX', '8'))
OUT = os.path.join(DOSSIER, 'donnees'); os.makedirs(f'{OUT}/audio', exist_ok=True)

def vers16k(a, sr):
    if a.ndim > 1: a = a.mean(1)
    if sr != 16000:
        import librosa; a = librosa.resample(a.astype(np.float32), orig_sr=sr, target_sr=16000)
    return a.astype(np.float32)

def parole(nuit):
    import pyarrow as pa
    interdits = {x['texte'] for x in lire_jsonl(f'{DOSSIER}/test/parole.jsonl')}
    debut = (nuit * NB_MORCEAUX) % 106; man = []
    for j in range(NB_MORCEAUX):
        n = (debut + j) % 106; f = f'/tmp/m{n}.arrow'
        urllib.request.urlretrieve(JEU.format(n), f)
        src = pa.memory_map(f)
        try: t = pa.ipc.open_stream(src).read_all()
        except Exception: t = pa.ipc.open_file(pa.memory_map(f)).read_all()
        T, D, A = t.column('text').to_pylist(), t.column('duration').to_pylist(), t.column('audio')
        for i in range(min(t.num_rows, int(os.environ.get('MAX_LIGNES', '999999')))):
            txt = norm(T[i] or '')
            if not txt or '[' in (T[i] or '') or txt in interdits or not (0.8 <= (D[i] or 0) <= 20): continue
            try: a, sr = sf.read(io.BytesIO(A[i].as_py()['bytes']))
            except Exception: continue
            p = f'{OUT}/audio/a{n}_{i}.flac'; a = vers16k(a, sr); sf.write(p, a, 16000)
            man.append({'audio_filepath': p, 'duration': round(len(a) / 16000, 2), 'text': txt})
        del t, src; os.remove(f); print(f'morceau {n} : total {len(man)} phrases', flush=True)
    return man

def commerce():
    c = r2(); man, exam = [], []
    if c is None: print('Clés R2 absentes : pas de phrases du commerce.'); return man, exam
    for k in lister(c, 'voix/'):
        if not k.endswith('.tar.gz'): continue
        tar = tarfile.open(fileobj=io.BytesIO(c.get_object(Bucket=SEAU, Key=k)['Body'].read()))
        liste = json.load(tar.extractfile('liste.json'))
        for x in liste:
            a, sr = sf.read(io.BytesIO(tar.extractfile(x['audio']).read())); a = vers16k(a, sr)
            p = f'{OUT}/audio/c_{x["audio"]}'; sf.write(p, a, 16000)
            e = {'audio_filepath': p, 'duration': round(len(a) / 16000, 2), 'text': norm(x['texte'])}
            (exam if examen(x['texte']) else man).append(e)
    print(f'commerce : {len(man)} pour apprendre, {len(exam)} pour l\'examen')
    return man, exam

if __name__ == '__main__':
    nuit = int(os.environ.get('NUIT', (datetime.date.today() - datetime.date(2026, 11, 29)).days))
    p = parole(nuit); m, e = commerce()
    # les phrases du commerce sont rares : on les montre 3 fois pour qu'elles pèsent assez
    ecrire_jsonl(f'{OUT}/entrainement.json', p + m * 3)
    ecrire_jsonl(f'{OUT}/examen_commerce.jsonl', [{'audio': x['audio_filepath'], 'texte': x['text']} for x in e])
    h = sum(x['duration'] for x in p + m * 3) / 3600
    print(f'Nuit {nuit} : {len(p)} phrases de parole + {len(m)} du commerce (x3) = {h:.1f} h d\'entraînement')
    json.dump({'nuit': nuit, 'parole': len(p), 'commerce': len(m), 'examen_commerce': len(e), 'heures': round(h, 2)}, open(f'{OUT}/stats.json', 'w'))
