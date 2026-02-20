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