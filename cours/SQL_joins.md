```mermaid
graph TD
    A(JOINTURES SQL) --> B[INNER JOIN<br/><i>Jointure interne</i><br/>Lignes où la condition<br/>est vraie dans <u>les deux</u> tables];
    A --> C(OUTER JOINS);
    A --> E[CROSS JOIN<br/><i>Jointure croisée</i><br/>Produit cartésien :<br/><u>Toutes</u> les combinaisons de lignes];

    subgraph "OUTER JOINS (Jointures externes)"
        C --> D[LEFT JOIN<br/><i>Jointure gauche</i><br/><u>Toutes</u> les lignes de la table de <u>gauche</u>,<br/>+ correspondances de droite sinon NULL];
        C --> F[RIGHT JOIN<br/><i>Jointure droite</i><br/><u>Toutes</u> les lignes de la table de <u>droite</u>,<br/>+ correspondances de gauche sinon NULL];
        C --> G[FULL OUTER JOIN<br/><i>Jointure externe complète</i><br/><u>Toutes</u> les lignes des <u>deux</u> tables,<br/>avec NULL là où il n'y a pas de correspondance];
    end
    

```

```mermaid
graph TD
    A(JOINTURES SQL) --> B[INNER JOIN<br/><i>Intersection</i><br/>Uniquement les correspondances];
    
    A --> C(OUTER JOINS);
    subgraph "OUTER JOINS (Jointures externes)"
        C --> D[LEFT JOIN<br/><u>Tout</u> Gauche + Correspondances Droite];
        C --> F[RIGHT JOIN<br/><u>Tout</u> Droite + Correspondances Gauche];
        C --> G[FULL OUTER JOIN<br/><u>Tout</u> Gauche + <u>Tout</u> Droite];
    end

    A --> E[CROSS JOIN<br/><i>Produit cartésien</i>];

```
