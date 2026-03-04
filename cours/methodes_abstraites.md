# Comprendre `abc` et `@abstractmethod` en Python

## 🤔 Question initiale : À quoi sert `from abc import abstractmethod` ?

En résumé, `from abc import abstractmethod` sert à **forcer les classes filles** (ou sous-classes) à implémenter des méthodes spécifiques.

C'est un outil pour créer un "contrat" ou un "modèle" qu'une famille de classes doit respecter. Une méthode déclarée avec `@abstractmethod` n'a pas de code dans la classe de base ; elle doit obligatoirement être réécrite dans toute classe qui en hérite.

-----

## Explication Détaillée

L'utilisation de `@abstractmethod` est liée au concept de **Classes de Base Abstraites** (Abstract Base Classes ou ABC). Une ABC est une classe qui ne peut pas être instanciée directement. Son seul but est de servir de modèle pour d'autres classes.

### Les deux éléments clés

1.  **`ABC`** : Une classe spéciale du module `abc` dont on doit hériter pour créer une classe de base abstraite.
2.  **`@abstractmethod`** : Un "décorateur" que l'on place juste avant la définition d'une méthode dans une ABC pour la marquer comme abstraite.

-----

## Exemple Concret 📝

Imaginez que vous créez un programme pour gérer différents types de véhicules. Tous les véhicules doivent pouvoir "démarrer", mais la manière de le faire est différente pour chaque type.

```python
from abc import ABC, abstractmethod

# 1. Création de la classe de base abstraite (le "contrat")
class Vehicule(ABC):
    
    @abstractmethod
    def demarrer(self):
        # Pas besoin de code ici, c'est juste une déclaration
        pass

# 2. Création d'une classe fille qui respecte le contrat
class Voiture(Vehicule):
    # ✅ La méthode est bien implémentée
    def demarrer(self):
        print("La voiture démarre avec la clé. Vroum vroum !")

# 3. Création d'une autre classe fille qui oublie le contrat
class Velo(Vehicule):
    # ❌ Oups, on a oublié d'implémenter demarrer()
    def pedaler(self):
        print("Le cycliste commence à pédaler.")

# --- Essayons de créer des objets ---

# Ceci fonctionne parfaitement
ma_voiture = Voiture()
ma_voiture.demarrer()
# Résultat -> La voiture démarre avec la clé. Vroum vroum !

# Ceci va provoquer une erreur ! ❌
try:
    mon_velo = Velo()
except TypeError as e:
    print(f"ERREUR: {e}")
# Résultat -> ERREUR: Can't instantiate abstract class Velo with abstract method demarrer
```

-----

## ✅ Pourquoi l'utiliser ?

  * **Garantir une structure commune** : Vous vous assurez que toutes les sous-classes partagent une interface commune, ce qui rend votre code plus prévisible.
  * **Éviter les erreurs** : Cela empêche la création d'objets "incomplets" qui pourraient faire planter votre programme plus tard. L'erreur se produit immédiatement.
  * **Améliorer la clarté** : En lisant la classe de base abstraite, on sait tout de suite quelles sont les méthodes que les classes filles sont censées implémenter.
# Comprendre `abc` et `@abstractmethod` en Python

## 🤔 Question initiale : À quoi sert `from abc import abstractmethod` ?

En résumé, `from abc import abstractmethod` sert à **forcer les classes filles** (ou sous-classes) à implémenter des méthodes spécifiques.

C'est un outil pour créer un "contrat" ou un "modèle" qu'une famille de classes doit respecter. Une méthode déclarée avec `@abstractmethod` n'a pas de code dans la classe de base ; elle doit obligatoirement être réécrite dans toute classe qui en hérite.

-----

## Explication Détaillée

L'utilisation de `@abstractmethod` est liée au concept de **Classes de Base Abstraites** (Abstract Base Classes ou ABC). Une ABC est une classe qui ne peut pas être instanciée directement. Son seul but est de servir de modèle pour d'autres classes.

### Les deux éléments clés

1.  **`ABC`** : Une classe spéciale du module `abc` dont on doit hériter pour créer une classe de base abstraite.
2.  **`@abstractmethod`** : Un "décorateur" que l'on place juste avant la définition d'une méthode dans une ABC pour la marquer comme abstraite.

-----

## Exemple Concret 📝

Imaginez que vous créez un programme pour gérer différents types de véhicules. Tous les véhicules doivent pouvoir "démarrer", mais la manière de le faire est différente pour chaque type.

```python
from abc import ABC, abstractmethod

# 1. Création de la classe de base abstraite (le "contrat")
class Vehicule(ABC):
    
    @abstractmethod
    def demarrer(self):
        # Pas besoin de code ici, c'est juste une déclaration
        pass

# 2. Création d'une classe fille qui respecte le contrat
class Voiture(Vehicule):
    # ✅ La méthode est bien implémentée
    def demarrer(self):
        print("La voiture démarre avec la clé. Vroum vroum !")

# 3. Création d'une autre classe fille qui oublie le contrat
class Velo(Vehicule):
    # ❌ Oups, on a oublié d'implémenter demarrer()
    def pedaler(self):
        print("Le cycliste commence à pédaler.")

# --- Essayons de créer des objets ---

# Ceci fonctionne parfaitement
ma_voiture = Voiture()
ma_voiture.demarrer()
# Résultat -> La voiture démarre avec la clé. Vroum vroum !

# Ceci va provoquer une erreur ! ❌
try:
    mon_velo = Velo()
except TypeError as e:
    print(f"ERREUR: {e}")
# Résultat -> ERREUR: Can't instantiate abstract class Velo with abstract method demarrer
```

-----

## ✅ Pourquoi l'utiliser ?

  * **Garantir une structure commune** : Vous vous assurez que toutes les sous-classes partagent une interface commune, ce qui rend votre code plus prévisible.
  * **Éviter les erreurs** : Cela empêche la création d'objets "incomplets" qui pourraient faire planter votre programme plus tard. L'erreur se produit immédiatement.
  * **Améliorer la clarté** : En lisant la classe de base abstraite, on sait tout de suite quelles sont les méthodes que les classes filles sont censées implémenter.