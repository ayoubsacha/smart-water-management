# Adaptations de la proposition V2
Le texte intégral des deux scripts fournis est conservé dans upstream/ (la lecture textuelle peut normaliser les fins de ligne). Les copies opérationnelles conservent le modèle, la génération stochastique et le plan expérimental par défaut. Adaptations :
- --out obligatoire, refus d'une sortie non vide ; build séparé obligatoire par défaut.
- Validation de paramètres, de la présence de candidats par groupe et du compte des scénarios/graines.
- Plan complet et graines sauvegardés ; scenario_inputs.npz conserve profils et perturbations réellement utilisés, y compris cas échoués.
- Diagnostics temporels et vérité terrain CSV conservés également en mode DL.
- Demande prévue, livrée et non satisfaite PDA distinguées.
- Export optionnel CSV propre et CSV bruité distincts.
- Ajout d'identifiants de conduites et mapping capteur débit vers arête orientée.
- Comptes de splits effectifs dans le résumé ; correction de l'affichage des splits.
- Vérification indépendante des clés, valeurs, labels, fenêtres, splits, graphe, CSV et hachage.
- Le constructeur demande de conserver les segments INP/RPT et refuse toute réutilisation des résultats V1.

Aucune validation de performance sur données réelles, aucun apprentissage. Les modifications sont préparées mais n'ont pas été exécutées dans l'environnement de l'agent. Il n'y a pas de référence normale appariée par scénario de demande ; elle constitue une extension future et n'est pas inventée.
