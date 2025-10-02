```mermaid

graph TD
    subgraph Input
        A[1. Terraform Config.tf : 
        Déclarer l'état désiré des ressources]
    end

    subgraph Terraform Process
        B{2. Terraform Plan / Apply}
        C[3. Terraform State .tfstate : Stocke l'état actuel connu des ressources]
    end

    subgraph Output_&_Action
        D[4. Calcul des changements : Créer/Modifier/Supprimer]
        E[5. Modification de l'Infrastructure Réelle via API Cloud/Service]
        F[6. Mise à jour du Fichier d'État .tfstate]
    end

    A --> B
    C --> B
    B -- "Comparer 
    l'état désiré : config.tf 
    &
    l'état actuel .tfstate" --> D
    D -- "Si 'apply'" --> E
    E -- "Message de succès 
    + inscription du nouvel état dans .tfstate" --> F
    F --> C

    style C fill:#f002,stroke:#333,stroke-width:2px
    style F fill:#0023,stroke:#333,stroke-width:1px

```