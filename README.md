# RapportComptesMaker

*Code généré par IA puis retouché par mes soins :)* 

Permet de générer automatiquement un rapport de comptes annuel de mon association sous format .tex (fichier Latex)
en prenant un .csv en entrée.

Vous pouvez mettre n'importe quel caractère dans votre CSV, normalement le rendu n'en sera pas affecté.



## Comment le faire fonctionner ? 
C'est assez simple, il faut deux choses :

- un fichier CSV (comme exemple.csv) rangé dans le **même** dossier que le script

- un exécutable Python (IDE ou ligne de commande python3) qui puisse lancer generer_rapport.py

Normalement vous serez ammenés à modifier seulement une partie du script située en début de programme qui est visible !

**Notes importantes sur le csv** : gardez bien les catégories "recette" et "depense" écrites de cette manière pour le type sinon le script risque de ne pas fonctionner