"""Outils communs : nettoyage du texte, stockage privé (Cloudflare R2 d'Issa), modèle de départ.
Clés R2 : seulement dans les secrets GitHub (R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY), jamais dans le dépôt."""
import os, re, json
DOSSIER = os.path.dirname(os.path.abspath(__file__))
R2_URL = 'https://4dc588e4145805b60b11dadd718aaec2.r2.cloudflarestorage.com'
SEAU = 'sounsouni-formations'
PREFIXE = 'asr-bambara/'          # tout est rangé ici, privé (jamais public)
SOLONI = 'RobotsMali/soloni-114m-tdt-ctc-v3'   # modèle de départ (CC-BY 4.0, RobotsMali)

def norm(s):
    s = s.lower().replace('’', "'").replace('`', "'")
    s = re.sub(r"\[[^\]]*\]", ' ', s)
    s = re.sub(r"[^\w\s'ɛɔɲŋ-]", ' ', s).replace('_', ' ')
    return ' '.join(s.split())

def r2():
    k, s = os.environ.get('R2_ACCESS_KEY_ID'), os.environ.get('R2_SECRET_ACCESS_KEY')
    if not (k and s): return None
    import boto3
    return boto3.client('s3', endpoint_url=R2_URL, aws_access_key_id=k, aws_secret_access_key=s, region_name='auto')

def lister(c, sous):
    out, tok = [], None
    while True:
        kw = dict(Bucket=SEAU, Prefix=PREFIXE + sous)
        if tok: kw['ContinuationToken'] = tok
        x = c.list_objects_v2(**kw)
        out += [o['Key'] for o in x.get('Contents', [])]
        if not x.get('IsTruncated'): return out
        tok = x['NextContinuationToken']

def lire_jsonl(p): return [json.loads(l) for l in open(p, encoding='utf-8') if l.strip()]
def ecrire_jsonl(p, L):
    with open(p, 'w', encoding='utf-8') as f:
        for x in L: f.write(json.dumps(x, ensure_ascii=False) + '\n')
