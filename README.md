# Situation des notaires — accès libre
Décompresser le ZIP, puis remplacer les fichiers dans le dépôt GitHub privé. Déployer app.py avec Streamlit Community Cloud. Aucun mot de passe applicatif ni secret obligatoire. Si l'application est privée sur Streamlit, la connexion à la plateforme peut rester nécessaire.

Le classeur SITUATION NOTAIRE.xlsx est la source initiale. Modifier les feuilles Base dossiers et Flux notaires puis remplacer le classeur dans GitHub pour actualiser la référence pour tous (en mode sans Supabase). L'import Excel et la saisie directe dans l'application permettent aussi de modifier les chiffres pendant la session. Sans base distante, ces modifications ne persistent pas après fermeture de session et ne sont pas partagées. Le fichier Excel original n'est pas modifié par la saisie web.

## Facultatif : sauvegarde partagée permanente
Créer une base Supabase, exécuter schema.sql puis définir dans Secrets Streamlit :
```toml
supabase_url = "https://VOTRE-PROJET.supabase.co"
supabase_key = "VOTRE-CLE-SERVICE-ROLE"
```
Ne jamais publier cette clé. Avec Supabase, les enregistrements dans l'application sont partagés et persistent ; importer le nouveau classeur dans l'application pour remplacer la situation enregistrée. Dernier enregistrement l'emporte.

Attention : toute personne autorisée à ouvrir l'application peut consulter et modifier les données, même sans mot de passe applicatif. Limiter l'accès via les paramètres de partage Streamlit et conserver le dépôt GitHub privé. Ne pas publier le classeur confidentiel dans un dépôt public.

## Présentation
Le dashboard affiche uniquement des cartes chiffrées colorées, sans graphiques. Le filtre Tous affiche la synthèse et chaque notaire. Les fonctions de modification et d’import Excel sont conservées.
