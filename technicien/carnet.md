# Carnet du studio — leçons apprises en travaillant
Lu par toutes les IA du studio (technicien, assistant de discussion, mise au format) avant de travailler. Une leçon = symptôme → cause → remède.
Écrit par le technicien (outil « noter » et bilan de fin de recherche) et par l'assistant de discussion (action « note »). Rangé automatiquement quand il devient trop long.

## fabrication
- 2026-10-22 · Claude · Étape « voix » bloquée plus de 30 min dans « Outils » → l'installation pip attendait un serveur sans fin → arrêter la fabrication et la relancer ; depuis, cache des outils + délai maximum de 25 min sur l'installation.
- 2026-10-22 · Claude · Le commentaire « vidéo » lançait une mini-vidéo → deux modes portaient le même nom → le mode des mini-vidéos s'appelle « minivideo » ; vérifier le mode lu dans le journal de « Demande d'épisode ».
- 2026-10-21 · Claude · Choix des planches jamais gardés sur GitHub → « git pull --rebase » sans « --autostash » échouait en silence → toujours « --autostash » quand on enregistre pendant une fabrication.
- 2026-10-22 · Claude · « Bloqué par GitHub » / fabrications refusées → plus de minutes ou problème de facturation → le dépôt est public (minutes gratuites) ; si ça revient, regarder la page de facturation, ce n'est pas le code.
- 2026-10-21 · Claude · Une vidéo refaite après une petite correction ne refait que les morceaux de 12 s changés → si tout est refait, regarder si les poses ont changé (poses.stamp) : c'est normal après un import d'images.
- 2026-10-22 · Gemini · Outil `demande` renvoie 404 pour un numéro d'épisode → le numéro d'épisode n'est pas le numéro du ticket GitHub → utiliser `demandes` pour trouver le vrai numéro de ticket.
- 2026-10-22 · Claude · Une étape attend longtemps dans « Outils » alors que le travail lui-même dure quelques secondes → « apt-get install ffmpeg » mettait jusqu'à 16 min sur certaines machines (serveur Ubuntu lent), et toute la fabrication attend la plus lente → ffmpeg est maintenant pris tout prêt sur GitHub (.github/scripts/ffmpeg.sh, 16 s) ; pour vérifier, comparer l'heure de début de « Outils » et la fin de l'installation dans le journal de chaque machine.
- 2026-10-22 · Gemini · Aperçu bloqué par JSONDecodeError → une virgule en trop dans le fichier .choix.json de l'épisode → enlever la virgule dans le JSON.
- 2026-10-23 · Gemini · Étape voix qui plante avec ModuleNotFoundError cv2 → un outil image importé en haut d'un fichier commun → importer cv2 et render uniquement au besoin dans les fonctions de rendu (déjà intégré par Claude).
- 2026-10-23 · Gemini · L'aperçu réussit mais la vidéo échoue → l'étape voix n'est pas testée lors de la génération d'aperçu → vérifier les imports dans le moteur audio indépendamment du succès des images.
- 2026-11-03 · Cerebras · symptôme → modification de code échoue parce que la chaîne « ancien » ne correspond pas exactement au fichier → cause → utilisation d'un texte de recherche inexact, incluant ou excluant des espaces ou des guillemets → remède → lire le fichier avec l'outil « lire » et copier‑coller la ligne exacte avant de lancer « essayer_code ».
- 2026-11-04 · Cerebras · symptôme → la fabrication s'arrête en attente d'un outil externe indisponible → cause → dépendance à un serveur ou à un binaire absent sur le runner → remède → inclure les dépendances critiques (ex. ffmpeg) dans le dépôt ou fournir un script d'installation rapide
- 2026-11-04 · Gemini · symptôme → l'outil lancer refuse de démarrer une vidéo → cause → protection de sécurité interdisant le lancement automatique de tâches lourdes → remède → utiliser l'outil proposer avec action='video' pour solliciter l'accord explicite de l'utilisateur.
- 2026-11-04 · Cerebras · demande de confirmation redondante → le technicien a posé deux fois la même question à l'utilisateur → implémenter un suivi d'état pour ne pas répéter les prompts déjà posés.

## format
- 2026-10-22 · Claude · Groq répond 429 « try again in Xs » → limite par minute → attendre le temps demandé ; « per day » → passer à l'IA suivante (Cerebras, OpenRouter, Gemini, puis modèle libre sur la machine).
- 2026-10-22 · Claude · Réplique « Je… je… » prise pour une réplique inventée → mots trop courts → ne compter que les mots de 3 lettres et plus.
- 2026-10-22 · Claude · Un personnage absent du décor qui parle → il est mis « au téléphone » (écran d'appel), jamais dans le décor.
- 2026-10-26 · Gemini · Relecture anormalement longue (10-15 min) → Échec de validation JSON (Erreur 400) sur le modèle principal → Attendre le basculement automatique vers le modèle suivant sans interrompre.
- 2026-11-08 · Assistant · Plan sans dialogue invisible → absence de durée dans le script → toujours écrire une durée explicite (ex: PLAN: 2 s · ...) pour les plans muets.

## ia
- 2026-10-22 · Claude · Gemini 503 / « surchargé » → les modèles gratuits changent souvent de nom → essayer la liste des modèles « flash » l'un après l'autre, et attendre 30 s entre deux tours.
- 2026-10-22 · Claude · Modèle libre sur la machine : les fichiers tout prêts de llama.cpp ne sont plus publiés → le compiler depuis les sources ; réponse longue coupée par Node après 5 min → lire la réponse petit à petit (streaming).
- 2026-10-23 · Gemini · Quota journalier Gemini épuisé → limite de l'offre gratuite → attendre le reset de 8h du matin (heure Bamako) ou changer de modèle.
- 2026-10-26 · Gemini · L'outil `regarder` échoue sur un fichier technique → Indisponibilité temporaire ou JSON mal formé → Consulter le `journal` de la fabrication pour voir le texte brut produit par l'étape.
- 2026-11-02 · Gemini · Numéro d'épisode introuvable dans `demandes` → l'outil ne liste que les tickets récents ou actifs → utiliser `chercher` dans `docs/SAISON.md` pour retrouver le synopsis prévu.
- 2026-11-04 · Cerebras · symptôme → l'outil « proposer » reste bloqué en attente de confirmation de fusion → cause → aucune automatisation du flux de validation après un test réussi → remède → automatiser la proposition et la fusion dès que le test indique succès complet

## images
- 2026-10-22 · Claude · LivePortrait plante sans « onnx » → paquet manquant → ajouté à l'installation (studio/lp/install.sh).
- 2026-10-22 · Claude · Boutons « 🎞 Planche » qui montraient planche_1 / planche_2 (planches d'épisode) → nom mal filtré → seules les planches « planche_<perso>_<tour|action>_… » sont des mini-vidéos.
- 2026-10-23 · Costumier (gemini-3.8-flash) · Lors d'une fête ou d'une cérémonie, toujours prévoir une tenue habillée pour chaque invité régulier et garder les couples ensemble dans les plans larges.
- 2026-10-23 · Costumier (gemini-3.8-flash) · Pour une fête ou un mariage, penser à habiller tous les invités principaux dès l'écriture du script.
- 2026-10-23 · Costumier (gemini-3.8-flash) · Pour une soirée de fête, toujours déclarer une tenue d'invité pour chaque personnage présent dès le début de la scène.
- 2026-10-24 · Gemini · Incertitude sur la réussite d'un import → l'outil etat confirme la fin technique mais pas le résultat produit → utiliser fichiers_demande pour valider la présence des images découpées (image_X_Y.jpg) et des planches.
- 2026-11-08 · Costumier (gemini-3.6-flash) · Préciser systématiquement le véhicule dans les plans (ex: sur moto) pour que l'application génère la bonne posture.

## mise-en-scene
- 2026-10-24 · Assistant · Réplique qui répond à une pensée → un personnage ne peut pas entendre la pensée d'un autre → faire dire la réplique à voix haute si quelqu'un doit y réagir.
- 2026-10-26 · Assistant · Pensée intérieure avec émotion colère → l'animation prend une pose de cri ou de doigt pointé vers l'autre → toujours utiliser une émotion intérieure (triste, pensif, troublé) avec regard vers le bas.
- 2026-10-27 · Assistant · Détails d'un tête-à-tête connus par un tiers → Mimi n'a vu qu'un écran → faire expliquer la scène par le personnage concerné.
- 2026-10-28 · Assistant · Personnage présent physiquement → voix normale → pas de téléphone.
- 2026-10-28 · Assistant · Réaction d'un personnage → présence obligatoire dans le décor.
- 2026-10-31 · Assistant · Awa sérieuse ou fâchée → éviter awa_v_action_659144_01 (yeux fermés) → préférer awa_bras_croises ou awa_debout.
- 2026-11-01 · Assistant · Banc de Modibo ou grill de Diasabi présents → utiliser le décor KIOSQUE et non RUE pour ne pas placer le mobilier au milieu de la circulation.
- 2026-11-02 · Assistant · Personnage présent sur place avec voix au téléphone → génère un faux écran d'appel → réserver voix: au téléphone aux vrais appels distants.
- 2026-11-08 · Assistant · Notification Sounsouni → un tiers ne reçoit jamais les alertes des commandes d'autrui → montrer l'écran uniquement chez le client ou le livreur qui vient de terminer sa course.
- 2026-11-30 · Assistant · Célébration finale → personnages ayant aidé absents → vérifier la liste des présents dans chaque plan large de fin.

## son
- 2026-10-22 · Claude · Cri des grillons / cigales trop fort et stressant (épisode 18, scène de nuit d'Awa) → l'ancien son cricket.wav ressemblait à une alarme (earshot : « error buzz ») et restait à 10 dB seulement sous les voix → grillons fabriqués en code (studio/ambiances.py) et ambiance toujours 24 dB sous les voix (réglage ambiance_sous_voix) ; l'oreille (ecoute.txt) signale une scène aux aigus perçants.

## pour-claude
- 2026-11-03 · Cerebras · symptôme → la modification fonctionnelle reste en branche séparée sans être appliquée → cause → omission de l'étape de fusion après un test réussi → remède → toujours proposer ou exécuter « fusionner » immédiatement après un essai réussi pour finaliser le correctif.
- 2026-11-04 · Cerebras · fusion du correctif → les builds en cours ne prennent pas la mise à jour du code fusionné → redémarrer le runner ou déclencher un nouveau workflow après chaque fusion.

## voix
- 2026-11-03 · Cerebras · symptôme → échec de l'étape voix à cause d'un chemin TTS_PY inexistant → cause → variable STUDIO_TTS_PY pointe vers un répertoire qui n'existe pas sur le runner → remède → définir TTS_PY à « python » ou fournir un fallback valide dans studio/voices.py.
- 2026-11-04 · Cerebras · symptôme → certaines parties voix échouent malgré un correctif partiel → cause → le paramètre TTS n'est pas propagé à tous les sous‑processus du pipeline → remède → centraliser la configuration du TTS dans un module partagé et le recharger avant chaque appel
- 2026-11-04 · Cerebras · fallback du chemin TTS non appliqué aux sous‑processus → certaines parties continuent d’utiliser l’ancien chemin → centraliser la configuration du TTS dans un module partagé et recharger avant chaque appel.
