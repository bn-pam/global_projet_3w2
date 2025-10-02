```mermaid
graph TD
    A[Début du Script Bash] --> B{Charger .env};
    B -- Fichier .env trouvé --> C{Vérifier Variables Requises};
    B -- Fichier .env NON trouvé --> X1[ERREUR: Fichier .env manquant];

    C -- Variables OK --> D{Récupérer Object ID du Principal};
    C -- Variables Manquantes --> X2[ERREUR: Variable Manquante];

    D -- OID Trouvé --> E[Object ID Récupéré];
    D -- OID NON Trouvé --> X3[ERREUR: OID Introuvable];

    subgraph Récupération OID [get_principal_oid]
        D1[Input: Identifiant Principal, Type Principal] --> D2{Quel Type de Principal?};
        D2 -- user --> D3a[az ad user show];
        D2 -- group --> D3b[az ad group show];
        D2 -- servicePrincipal --> D3c[az ad sp show];
        D2 -- Autre Type --> D4e[ERREUR: Type non supporté];
        D3a --> D4a{Commande az OK?};
        D3b --> D4b{Commande az OK?};
        D3c --> D4c{Commande az OK?};
        D4a -- Oui --> D5a[Output: Object ID];
        D4a -- Non / Vide --> D6a[ERREUR: Impossible de trouver OID];
        D4b -- Oui --> D5b[Output: Object ID];
        D4b -- Non / Vide --> D6b[ERREUR: Impossible de trouver OID];
        D4c -- Oui --> D5c[Output: Object ID];
        D4c -- Non / Vide --> D6c[ERREUR: Impossible de trouver OID];
    end

    E --> F1{Appliquer ACL Racine};
    F1 -- Succès --> F2{Appliquer ACL Bronze};
    F1 -- Échec --> X4a[ERREUR: Application ACL Racine];
    F2 -- Succès --> F3{Appliquer ACL Silver};
    F2 -- Échec --> X4b[ERREUR: Application ACL Bronze];
    F3 -- Succès --> G[Script Terminé avec Succès];
    F3 -- Échec --> X4c[ERREUR: Application ACL Silver];

    subgraph Application ACL [apply_acl]
        ACL_IN[Input: ObjectID, Chemin, Perms Accès, Perms Défaut] --> ACL1{Construire Chaîne ACL};
        ACL1 -- Chaîne ACL créée --> ACL2[az storage fs access set];
        ACL2 -- Commande OK --> ACL_OUT_S[Succès: Permissions Appliquées];
        ACL2 -- Commande Échouée --> ACL_OUT_E[ERREUR: Application ACL];
    end

    X1 --> Z[Fin du Script :Échec];
    X2 --> Z;
    X3 --> Z;
    X4a --> Z;
    X4b --> Z;
    X4c --> Z;
    G --> Z_S[Fin du Script :Succès];

```