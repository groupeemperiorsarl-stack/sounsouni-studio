"""Entraîne « Sounsouni Bambara AI » sur processeur (sans carte graphique) : seulement la tête CTC
(la tête TDT de Soloni demande une carte graphique) et les dernières couches de l'encodeur.
Départ : le meilleur modèle déjà rangé dans R2 (s'il existe), sinon Soloni de RobotsMali.
Arrêt propre avant la limite de temps (BUDGET_MIN). Sortie : candidat.nemo"""
import os, sys, glob, time, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from commun import r2, DOSSIER, PREFIXE, SEAU, SOLONI
from omegaconf import open_dict
import nemo.collections.asr as nemo_asr

COUCHES = int(os.environ.get('COUCHES', '4')); EPOQUES = int(os.environ.get('EPOQUES', '2'))
LR = float(os.environ.get('LR', '3e-5')); BUDGET = float(os.environ.get('BUDGET_MIN', '240')) * 60
torch.set_num_threads(os.cpu_count() or 4); torch.manual_seed(0)

def depart():
    c = r2()
    if c is not None:
        try:
            c.download_file(SEAU, PREFIXE + 'modeles/meilleur.nemo', '/tmp/meilleur.nemo'); print('Départ : meilleur modèle Sounsouni (R2)')
            return '/tmp/meilleur.nemo'
        except Exception: pass
    from huggingface_hub import snapshot_download
    print('Départ : Soloni (RobotsMali)'); return glob.glob(snapshot_download(SOLONI, allow_patterns=['*.nemo']) + '/*.nemo')[0]

m = nemo_asr.models.EncDecHybridRNNTCTCBPEModel.restore_from(depart(), map_location='cpu')
with open_dict(m.cfg):
    c = m.cfg.train_ds; c.manifest_filepath = f'{DOSSIER}/donnees/entrainement.json'; c.batch_size = 8; c.shuffle = True
    c.is_tarred = False; c.tarred_audio_filepaths = None; c.max_duration = 20; c.min_duration = 0.5; c.num_workers = 2; c.pin_memory = False
    for k in ['use_lhotse', 'use_bucketing', 'bucketing_strategy', 'batch_duration']:
        if k in c: c.pop(k)
m.setup_training_data(m.cfg.train_ds)
nl = len(m.encoder.layers)
for p in m.parameters(): p.requires_grad = False
for n, p in m.encoder.named_parameters(): p.requires_grad = any(f'layers.{i}.' in n for i in range(nl - COUCHES, nl))
for p in m.ctc_decoder.parameters(): p.requires_grad = True
params = [p for p in m.parameters() if p.requires_grad]
opt = torch.optim.AdamW(params, lr=LR, weight_decay=1e-3)
print(f'{sum(p.numel() for p in params) / 1e6:.0f} M réglages entraînés sur {sum(p.numel() for p in m.parameters()) / 1e6:.0f} M', flush=True)
m.train(); t0 = time.time(); step = 0; fini = False
for ep in range(EPOQUES):
    tot = n = 0
    for b in m._train_dl:
        enc, el = m.forward(input_signal=b[0], input_signal_length=b[1])
        loss = m.ctc_loss(log_probs=m.ctc_decoder(encoder_output=enc), targets=b[2], input_lengths=el, target_lengths=b[3])
        if torch.isfinite(loss):
            opt.zero_grad(); loss.backward(); torch.nn.utils.clip_grad_norm_(params, 1.0); opt.step(); tot += loss.item(); n += 1
        step += 1
        if step % 200 == 0: print(f'époque {ep + 1} pas {step} perte {tot / max(n, 1):.2f} ({(time.time() - t0) / 60:.0f} min)', flush=True)
        if time.time() - t0 > BUDGET: fini = True; break
    print(f'Fin époque {ep + 1} : perte {tot / max(n, 1):.2f}, {(time.time() - t0) / 60:.0f} min', flush=True)
    if fini: print('Limite de temps atteinte : arrêt propre.'); break
m.save_to(f'{DOSSIER}/candidat.nemo'); print('candidat.nemo enregistré')
