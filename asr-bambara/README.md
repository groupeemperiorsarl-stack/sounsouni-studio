# Sounsouni Bambara AI

Reconnaissance de la voix en bambara (voix → texte) pour l'application Sounsouni.
Départ : **Soloni** de RobotsMali (licence CC-BY 4.0 : à citer, « basé sur Soloni de RobotsMali »).

## Chaque nuit, tout seul (`.github/workflows/asr-nuit.yml`, vers 1 h du matin)
1. `voix_gemini.py` : Gemini (clé gratuite) lit des phrases du commerce (`phrases.py`), découpées phrase par phrase → R2 privé `asr-bambara/voix/`.
2. `preparer.py` : vraie parole publique (RobotsMali afvoices « human-corrected » ~159 h + bam-asr-early ~37 h, CC-BY 4.0 ; environ 14 morceaux différents chaque nuit, tout est vu en 10 nuits) + phrases du commerce.
3. `entrainer.py` : entraînement **sur processeur** (pas de carte graphique) : tête CTC + 4 dernières couches. Départ = meilleur modèle du R2, sinon Soloni.
4. `evaluer.py` : examen (vraie parole jamais vue `test/parole.jsonl`, extraits des leçons `test/lecons.jsonl`, phrases du commerce réservées à l'examen). Gardé **seulement s'il fait moins de fautes** → R2 privé `asr-bambara/modeles/meilleur.nemo` (+ 3 dernières versions datées).
5. `resultats.json` → page **`tableau.html`** (GitHub Pages, se met à jour toute seule).

## Règles
- Le modèle entraîné n'est **jamais** déposé dans le dépôt public ni en artifact : seulement dans le R2 privé d'Issa.
- Secrets GitHub nécessaires : `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` (même clés que Supabase), `GEMINI_API_KEY` (déjà là).
- Usage raisonnable des machines GitHub : 1 machine par nuit (règles GitHub Actions : pas de charge disproportionnée).
- Le texte d'entraînement est toujours en minuscules sans ponctuation (`commun.norm`) : sinon Soloni apprend des signes inconnus et empire (essai du 29/11/2026 : 28,8 % → 38,4 %).
- Lancer à la main : onglet Actions → « Sounsouni Bambara AI (nuit) » → Run workflow.
