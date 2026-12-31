# Reprise par un autre agent

Le point de départ est la version 0.1.0a1. Les données sont fictives. Les tests locaux ne prouvent pas la compatibilité avec une installation réelle de Qubes.

## Agent avec accès à des fichiers seulement

Joindre le ZIP de Daedalus seul. Demander une revue avant toute modification. Si le ZIP n’a pas d’historique Git, initialiser un dépôt local isolé et enregistrer le contenu intact dans un premier commit avant de travailler. Pour restituer un correctif qui inclut les nouveaux fichiers, ajouter explicitement les chemins modifiés puis utiliser `git diff --cached --binary > ../contribution.patch` avant tout commit. Relire le diff.

## Agent avec Git

Le fichier bundle séparé préserve le commit de départ. Le cloner avec `git clone daedalus-0.1.0a1.bundle daedalus`. Depuis le clone, créer une branche dédiée avec `git switch -c agent/revue-inventaire`. Le bundle est un instantané autonome. Un agent sans accès à la forge peut renvoyer un correctif. Après commit local, utiliser `git format-patch --stdout main..HEAD > ../contribution.patch`. Le propriétaire inspecte le correctif, contrôle `git apply --check` sur une branche jetable et relance les tests avant toute intégration.

Pour la collaboration durable, créer un dépôt privé vide dédié et le peupler à partir du bundle. Protéger main avant d’ajouter des contributeurs. Un agent capable de lire un dépôt privé peut en recevoir tout l’historique. Ne jamais utiliser un clone de la base documentaire personnelle comme point de départ. Un lien local de forge n’est joignable que depuis l’environnement qui possède le tunnel.

## Consigne à transmettre

« Lis AGENTS.md et README.md, exécute les tests, examine les risques de divulgation et les hypothèses du collecteur. Choisis une seule amélioration, ajoute des tests, renvoie un patch et ton compte rendu. Utilise uniquement les données fictives. Ne publie rien et ne touche pas à une machine réelle. »
