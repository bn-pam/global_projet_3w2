--requête pour récupérer la longueur de l'historique météo par code postal (check)
SELECT
    code_postal, annee,
    MIN(semaine) AS Semaine_Debut,
    MAX(semaine) AS Semaine_Fin,
    COUNT(semaine) AS Nombre_Semaines_Renseignees
FROM Stats_Climat
WHERE code_postal = 74000
-- modifier le code postal pour obtenir la ville souhaitée
GROUP BY code_postal, annee