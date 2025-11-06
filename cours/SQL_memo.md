#### Commande `SUM CASE WHEN` en SQL
La commande `SUM CASE WHEN` en SQL est utilisée pour effectuer des calculs conditionnels dans une requête. Elle permet de sommer des valeurs en fonction de conditions spécifiques définies dans une clause `CASE WHEN`.
Voici un exemple de syntaxe pour utiliser `SUM CASE WHEN` :

ici on donne le nombre de lignes orphelines en fonction de deux conditions sur la colonne EVENT_ID
```sql
SELECT count(*) as nb_lignes_orphelines,
    SUM(CASE WHEN WD.EVENT_ID LIKE 'AUC%' THEN 1 ELSE 0 END) as nb_like_auc,
    SUM(CASE WHEN WD.EVENT_ID LIKE 'LRM%' THEN 1 ELSE 0 END) as nb_like_lrm,
FROM
    table_name
WHERE 
    W.SESSION_ID is null; 
```


