"""Examen de la nuit : compare le candidat au meilleur modèle actuel sur les mêmes phrases
(vraie parole jamais vue, phrases du commerce réservées à l'examen, extraits des leçons).
Le candidat n'est gardé que s'il fait moins de fautes. Résultat ajouté à resultats.json (lu par la page tableau.html)."""
import os, sys, glob, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import r2, norm, lire_jsonl, DOSSIER, PREFIXE, SEAU, SOLONI
import jiwer, torch
import nemo.collections.asr as nemo_asr
torch.set_num_threads(os.cpu_count() or 4)

def charger(p):
    m = nemo_asr.models.EncDecHybridRNNTCTCBPEModel.restore_from(p, map_location='cpu'); m.eval()
    m.change_decoding_strategy(decoder_type='ctc', verbose=False); return m

def examens():
    E = {'parole': [(f'{DOSSIER}/test/{x["audio"]}', x['texte']) for x in lire_jsonl(f'{DOSSIER}/test/parole.jsonl')],
         'lecons': [(f'{DOSSIER}/test/{x["audio"]}', x['texte']) for x in lire_jsonl(f'{DOSSIER}/test/lecons.jsonl')]}
    f = f'{DOSSIER}/donnees/examen_commerce.jsonl'
    if os.path.exists(f) and os.path.getsize(f): E['commerce'] = [(x['audio'], x['texte']) for x in lire_jsonl(f)]
    return E

def noter(m, E):
    out = {}
    for k, L in E.items():
        h = m.transcribe([a for a, _ in L], batch_size=8, verbose=False)
        h = [norm(x.text if hasattr(x, 'text') else str(x)) for x in h]; r = [norm(t) for _, t in L]
        out[k] = {'mots': round(jiwer.wer(r, h), 4), 'lettres': round(jiwer.cer(r, h), 4), 'n': len(L)}
    return out

def score(n):   # moyenne pondérée des fautes de mots
    w = {'parole': 0.5, 'commerce': 0.3, 'lecons': 0.2}; s = sum(w[k] for k in n)
    return sum(w[k] * n[k]['mots'] for k in n) / s

E = examens(); c = r2()
ref = None
if c is not None:
    try: c.download_file(SEAU, PREFIXE + 'modeles/meilleur.nemo', '/tmp/meilleur.nemo'); ref = '/tmp/meilleur.nemo'; nom_ref = 'meilleur actuel'
    except Exception: pass
if ref is None:
    from huggingface_hub import snapshot_download
    ref = glob.glob(snapshot_download(SOLONI, allow_patterns=['*.nemo']) + '/*.nemo')[0]; nom_ref = 'Soloni d\'origine'
avant = noter(charger(ref), E); apres = noter(charger(f'{DOSSIER}/candidat.nemo'), E)
# 6/12/2026 : la tolérance de +0,5 point sur la vraie parole s'additionnait nuit après nuit (27,4 → 27,6 → 27,7 %).
# Désormais la vraie parole ne doit jamais dépasser le meilleur résultat jamais gardé + 0,5 point.
_h = json.load(open(f'{DOSSIER}/resultats.json')) if os.path.exists(f'{DOSSIER}/resultats.json') else []
plancher = min([e['apres']['parole']['mots'] for e in _h if e.get('garde')] + [avant['parole']['mots']])
garde = score(apres) < score(avant) and apres['parole']['mots'] <= min(avant['parole']['mots'], plancher) + 0.005
stats = json.load(open(f'{DOSSIER}/donnees/stats.json')) if os.path.exists(f'{DOSSIER}/donnees/stats.json') else {}
jour = datetime.datetime.utcnow().strftime('%Y-%m-%d')
range_ok = False
if garde and c is not None:
    c.upload_file(f'{DOSSIER}/candidat.nemo', SEAU, PREFIXE + 'modeles/meilleur.nemo')
    c.upload_file(f'{DOSSIER}/candidat.nemo', SEAU, PREFIXE + f'modeles/sounsouni-bambara-ai_{jour}.nemo')
    anciens = sorted(k for k in __import__('commun').lister(c, 'modeles/sounsouni-bambara-ai_'))
    for k in anciens[:-3]: c.delete_object(Bucket=SEAU, Key=k)   # on garde les 3 dernières versions
    range_ok = True
ligne = {'jour': jour, 'reference': nom_ref, 'avant': avant, 'apres': apres, 'garde': garde, 'range': range_ok,
         'r2': c is not None, 'donnees': stats, 'duree_min': int(os.environ.get('DUREE_MIN', '0') or 0)}
f = f'{DOSSIER}/resultats.json'
R = json.load(open(f)) if os.path.exists(f) else []
R.append(ligne); json.dump(R, open(f, 'w'), ensure_ascii=False, indent=1)
txt = (f"Nuit du {jour} : vraie parole {avant['parole']['mots']:.1%} → {apres['parole']['mots']:.1%} de mots faux ; "
       + (f"commerce {avant['commerce']['mots']:.1%} → {apres['commerce']['mots']:.1%} ; " if 'commerce' in apres else '')
       + ('nouvelle version GARDÉE' if garde else 'ancienne version gardée (pas mieux)') + ('' if c is not None else ' — clés R2 absentes, rien rangé'))
print(txt)
if os.environ.get('GITHUB_STEP_SUMMARY'): open(os.environ['GITHUB_STEP_SUMMARY'], 'a').write('- ' + txt + '\n')
