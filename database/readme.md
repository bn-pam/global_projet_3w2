## API CatMeteo : Problèmes courants et solutions

### Problème de connexion à la base de données Azure SQL depuis l'invite de commande ou depuis le conteneur docker

**1. obtenir mon ip publique via le terminal :**
```bash
curl -4 icanhazip.com`
```

**2. se connecter à azure via la CLI :**
```bash
az login
```

**3. autoriser l'ip publique dans le firewall de la base de données Azure SQL :**
```bash
az sql server firewall-rule create \
    --resource-group <nom-du-groupe-de-ressources> \
    --server <nom-du-serveur-sql> \
    --name AllowMyIP \
    --start-ip-address <mon-ip-publique> \
    --end-ip-address <mon-ip-publique>
```


## Schéma de processus de collecte, nettoyage et insertion des données (flux de chargement)

```mermaid
graph LR
    subgraph Orchestration [Orchestrateur Principal : main.py]
        Start(Lancement main.py) --> Loop{Boucle : <br/>Pour chaque table}
    end
    
    subgraph Traitement [DataframeLoader]
        Loop --> Read[Lecture CSV / Parquet]
        Read --> Trans[.transform : <br/>Nettoyage & Typage]
    end

    subgraph Persistance [DatabaseLoader]
        Trans --> Check[get_valid_postal_codes : <br/>Vérification FK]
        Check --> SQL[Insertion via to_sql]
    end

    SQL --> Error{Erreur ?}
    
    Error -- OUI --> Rollback[session.rollback]
    Rollback --> Log[Journalisation erreur]
    Log --> Next(Passage à la <br/>table suivante)

    Error -- NON --> Next
    
    Next --> Loop

    %% Couleurs
    classDef main fill:#ffd54f,stroke:#ff8f00,stroke-width:2px,color:black;
    classDef loader fill:#ccf,stroke:#333,stroke-width:1px,color:black;
    classDef bdd fill:#315ef8,stroke:#333,stroke-width:1px,color:white;
    classDef alerte fill:#ffcdd2,stroke:#c62828,color:black;

    class Start,Loop,Next main;
    class Read,Trans loader;
    class Check,SQL bdd;
    class Rollback,Log alerte;
```