# Brouillons du blogue FxV (ne pas fusionner dans main)

Articles approuvés en attente de publication. Chaque mercredi, une tâche planifiée publie la semaine prévue :

    git fetch origin brouillons-blogue && git worktree add /tmp/br origin/brouillons-blogue
    FXV_REPO=/chemin/site-fxv python3 /tmp/br/blogue/publier.py AAAA-MM-JJ

Le calendrier et les métadonnées sont dans blogue/manifest.json.
