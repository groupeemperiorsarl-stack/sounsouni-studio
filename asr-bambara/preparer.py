"""Prépare les données de la nuit dans donnees/ :
1. vraie parole bambara publique (RobotsMali afvoices + bam-asr-early, CC-BY 4.0) : quelques morceaux
   différents chaque nuit (rotation), sans jamais prendre les phrases de l'examen ;
2. toutes les phrases du commerce lues par Gemini (R2 privé), sauf celles réservées à l'examen.
Sortie : donnees/entrainement.json (format NeMo) + donnees/examen_commerce.jsonl"""
import os, sys, io, json, tarfile, datetime, urllib.request
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import r2, lister, norm, lire_jsonl, ecrire_jsonl, DOSSIER, PREFIXE, SEAU
from phrases import examen

HF = 'https://huggingface.co'
# Réserve de vraie parole publique (licences libres, toutes compatibles avec un usage commercial) :
#  - RobotsMali/afvoices, partie « human-corrected » (CC-BY 4.0, ~159 h, conversations de tout le sud du Mali) ;
#  - RobotsMali/bam-asr-early (CC-BY 4.0, ~37 h : griots « jeli », Mali pensé, collecte RT…).
# Soloni a appris sur Kunkado (~40 h) : ces voix-là sont nouvelles pour lui.
JEUX = [('RobotsMali/afvoices', 'human-corrected/train-', 'text'), ('RobotsMali/bam-asr-early', '/train/', 'bam')]
NB_MORCEAUX = int(os.environ.get('MORCEAUX', '14'))   # 1 morceau ≈ 1 h 15 (afvoices) ou ≈ 2 h 30 (bam-asr-early)
OUT = os.path.join(DOSSIER, 'donnees'); os.makedirs(f'{OUT}/audio', exist_ok=True)

def vers16k(a, sr):
    if a.ndim > 1: a = a.mean(1)
    if sr != 16000:
        import librosa; a = librosa.resample(a.astype(np.float32), orig_sr=sr, target_sr=16000)
    return a.astype(np.float32)

def reserve():
    """Liste de tous les morceaux des jeux, dans un ordre fixe mélangé (les deux jeux alternent)."""
    tout = []
    for jeu, motif, col in JEUX:
        t = json.load(urllib.request.urlopen(f'{HF}/api/datasets/{jeu}/tree/main?recursive=true'))
        tout += sorted((jeu, f['path'], col) for f in t if f['type'] == 'file' and motif in f['path'] and f['path'].endswith(('.parquet', '.arrow')))
    import random; random.Random(7).shuffle(tout)
    return tout

def lignes(f):
    """Lit un morceau (.parquet ou .arrow) par petits paquets : (texte, durée, octets audio)."""
    import pyarrow as pa
    if f.endswith('.parquet'):
        import pyarrow.parquet as pq
        pf = pq.ParquetFile(f)
        for g in range(pf.num_row_groups): yield pf.read_row_group(g)
        return
    src = pa.memory_map(f)
    try: yield pa.ipc.open_stream(src).read_all()
    except Exception: yield pa.ipc.open_file(pa.memory_map(f)).read_all()

def propre(t):
    """Texte d'apprentissage : on enlève les bruits notés ([noise]…), on refuse les passages douteux ([?], [unk…])."""
    if not t or '[?]' in t or '[unk' in t.lower(): return ''
    return norm(t)

def parole(nuit):
    interdits = {x['texte'] for x in lire_jsonl(f'{DOSSIER}/test/parole.jsonl')}
    R = reserve(); debut = (nuit * NB_MORCEAUX) % len(R); man = []
    print(f'{len(R)} morceaux dans la réserve ; cette nuit : {NB_MORCEAUX} à partir du n° {debut}', flush=True)
    for j in range(NB_MORCEAUX):
        jeu, chemin, col = R[(debut + j) % len(R)]; f = '/tmp/morceau' + os.path.splitext(chemin)[1]; n0 = len(man)
        try: urllib.request.urlretrieve(f'{HF}/datasets/{jeu}/resolve/main/{chemin}', f)
        except Exception as e: print('morceau illisible', chemin, e); continue
        k = 0
        for t in lignes(f):
            T, D, A = t.column(col).to_pylist(), t.column('duration').to_pylist(), t.column('audio').to_pylist()
            for i in range(len(T)):
                k += 1
                if k > int(os.environ.get('MAX_LIGNES', '999999')): break
                txt = propre(T[i])
                if not txt or txt in interdits or not (0.8 <= (D[i] or 0) <= 20) or not A[i] or not A[i].get('bytes'): continue
                try: a, sr = sf.read(io.BytesIO(A[i]['bytes']))
                except Exception: continue
                p = f'{OUT}/audio/p{len(man)}.flac'; a = vers16k(a, sr); sf.write(p, a, 16000)
                man.append({'audio_filepath': p, 'duration': round(len(a) / 16000, 2), 'text': txt})
            del T, D, A, t
        os.remove(f); h = sum(x['duration'] for x in man[n0:]) / 3600
        print(f'{jeu.split("/")[1]} {chemin.split("/")[-1]} : +{len(man) - n0} phrases ({h:.1f} h), total {len(man)}', flush=True)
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
