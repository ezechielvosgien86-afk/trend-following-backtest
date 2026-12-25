# Suivre la tendance rapporte-t-il plus qu'acheter et garder ?

Un petit projet de finance quantitative (la finance par le calcul), en Python : une règle de tendance, testée sur un siècle de bourse américaine. Les données viennent de la bibliothèque de Kenneth R. French (université Dartmouth), très utilisée par les chercheurs. Je l'ai fait pour apprendre, avec une IA qui a écrit le code.

## La question

En bourse américaine, une règle de tendance toute simple rapporte-t-elle plus que d'acheter et garder, frais compris ?

La règle : chaque soir, si le marché est au-dessus de sa moyenne des 200 derniers jours de bourse, on est investi le lendemain. Sinon, l'argent reste de côté.

Pour répondre, on compare **le gain par an, frais compris**. Le risque est montré à côté, mais ce n'est pas lui qui décide : un seul critère évite de choisir après coup la mesure qui arrange.

## La réponse

**Rien ne prouve que la règle rapporte plus.** Sur le siècle entier, elle gagne 10,91 % par an, contre 10,15 % en gardant. Mais cet écart de 0,76 point est bien plus petit que sa marge d'erreur (± 2,19 points). Et si l'on commence en janvier 1932 ou plus tard et que l'on va jusqu'à la fin de 2025, elle gagne moins qu'acheter et garder, pour toutes les années de départ essayées.

**Elle a surtout réduit les grosses chutes.** Sur le siècle, sa pire chute est de -34 %, contre -84 % en gardant.

**Ces chiffres sont flatteurs.** Sur le siècle, parmi les six durées de moyenne essayées, de 50 à 300 jours, 200 jours a le gain le plus haut et la plus petite pire chute. Avec les cinq autres, la pire chute va de -40 à -51 %. Et les frais comptés ici sont les mêmes pour tout le siècle : 0,10 % par achat ou vente. Avec ceux d'autrefois, bien plus élevés, la règle rapporte moins que garder : 7,73 % par an, contre 10,14 %. Sur le siècle, cette perte est juste au bord de la marge d'erreur. En partant de 1933, la perte dépasse nettement cette marge.

## Le résultat en chiffres

De mars 1927 à décembre 2025, frais compris :

| Placement | Gain par an | Risque | Sharpe | Pire chute | 1 $ devient environ |
|---|---:|---:|---:|---:|---:|
| Acheter et garder | 10,15 % | 17,5 % | 0,46 | -84 % | 14 000 $ |
| **Règle des 200 jours** | **10,91 %** | **11,5 %** | **0,69** | **-34 %** | **28 000 $** |
| Mélange fixe, 72 % d'actions | 8,52 % | 12,7 % | 0,46 | -72 % | 3 200 $ |

- **Gain par an :** le taux qui, répété chaque année, mène au montant final.
- **Risque :** l'ampleur habituelle des hausses et des baisses sur un an. Dans le métier, on dit « volatilité ».
- **Sharpe :** ce que le placement gagne de plus que l'argent laissé de côté, divisé par son risque. Plus il est haut, mieux le risque est payé. Il se calcule avec la moyenne des rendements de chaque jour, pas avec le gain par an du tableau.
- **Pire chute :** la plus forte baisse depuis un sommet.
- **Mélange fixe :** il garde toujours 72 % d'actions, la part que la règle détient en moyenne. Il montre ce qu'on obtient en prenant simplement moins d'actions, sans suivre de tendance.
- **Point :** l'écart entre deux pourcentages. De 10 % à 11 %, il y a 1 point.

Le gagnant change avec la date de départ, mais l'écart reste dans la marge d'erreur :

| Départ | Règle | Acheter et garder | Écart, en points | Marge d'erreur |
|---|---:|---:|---:|---:|
| 1927, le siècle entier | 10,91 % | 10,15 % | +0,76 | ± 2,19 |
| 1933, après la crise de 1929 | 11,02 % | 11,56 % | -0,54 | ± 2,05 |
| 1993, les 33 dernières années | 8,35 % | 10,85 % | -2,50 | ± 4,10 |

Ce n'est pas propre à ces dates : sur les 98 départs possibles en janvier, de 1928 à 2025, la règle ne finit devant que pour quatre, ceux de 1928 à 1931.

Son avantage sur le Sharpe se réduit aussi : 0,71 contre 0,56 depuis 1933, puis 0,53 contre 0,52 depuis 1993. Depuis 2010, acheter et garder fait mieux : 0,76 contre 0,65. Avec les frais d'autrefois aussi, même sur le siècle : 0,46 contre 0,43.

La **marge d'erreur** mesure la part du hasard : 9 fois sur 10, le hasard seul crée un écart plus petit qu'elle. Un écart qui ne la dépasse pas ne prouve donc rien.

Face au mélange fixe, l'écart dépasse la marge d'erreur sur le siècle : +2,40 points par an (calculé avant d'arrondir), pour une marge de 1,67. Mais ce n'est plus vrai en partant de 1933, avec un jour de retard ou avec 0,25 % de frais. Et depuis 1993, la règle gagne moins que lui.

## En images

![Évolution de 1 $ placé en 1927, sur une échelle logarithmique : la règle des 200 jours finit à environ 28 000 $, acheter et garder à environ 14 000 $. L'écart se creuse surtout au début des années 1930.](figures/etape_3_comparaison.png)

Chaque ligne horizontale vaut dix fois la précédente. La règle prend son avance pendant la crise de 1929. Ensuite, cette avance grandit à chaque grande chute du marché, puis fond quand il remonte : la règle avait 5,7 fois plus d'argent au creux du 9 mars 2009, et 2 fois plus à la fin de 2025.

![Chutes depuis le dernier sommet : -84 % au pire pour acheter et garder, en juillet 1932, et -34 % pour la règle, en mars 1933.](figures/etape_4_chutes.png)

## La méthode

1. **Les données.** Le rendement de chaque jour (la hausse ou la baisse, en %) des actions américaines cotées en bourse, dividendes compris (l'argent que les entreprises versent à leurs actionnaires), du 1er juillet 1926 au 31 décembre 2025. Chaque entreprise pèse selon sa taille. La source est la bibliothèque de Kenneth R. French.
2. **Le signal.** Chaque soir, on compare le prix à la moyenne de ses 200 derniers jours. Ici, le prix est la valeur de 1 $ placé au départ, dividendes compris. 200 jours est la durée la plus citée pour suivre une tendance longue (Faber, mise à jour de 2013).
3. **Aucun coup d'œil au futur.** La décision du soir ne compte qu'à partir du lendemain. Si le marché repasse au-dessus de sa moyenne mardi, la règle a raté la hausse de mardi : elle achète mardi soir. Un test vérifie que changer les prix futurs ne change aucune décision passée.
4. **L'argent de côté.** Il rapporte le taux des bons du Trésor à un mois : des prêts d'un mois à l'État américain. Sur le siècle, cela fait environ 3,2 % par an.
5. **Les frais.** Chaque achat ou vente coûte 0,10 % du portefeuille, premier achat compris. La règle en fait 561 en un siècle, près de 6 par an.
6. **La comparaison.** Tous les placements partent le même jour, le 4 mars 1927, dès que la première moyenne de 200 jours est connue.
7. **Les contrôles.** Des tests vérifient les calculs sur de petits exemples. Les résultats ont aussi été refaits à part, sans ce code (voir « L'aide d'une IA »).

Un exemple sur quatre jours, qui sert aussi de test :

| Jour | La règle | Marché | Frais | Résultat |
|---:|---|---:|---:|---:|
| 1 | vient d'acheter | +1 % | 0,10 % | +0,90 % |
| 2 | reste investie | -2 % | aucun | -2,00 % |
| 3 | vient de vendre | +3 % | 0,10 % | -0,09 % |
| 4 | vient de racheter | +1 % | 0,10 % | +0,90 % |

Le jour 3, elle rate les +3 % : l'argent de côté rapporte 0,01 %, et la vente coûte 0,10 %.

![La règle de 2007 à 2012 : hors du marché pendant presque toute la chute de 2008, puis plusieurs sorties et retours en 2010 et 2011.](figures/etape_2_regle.png)

En gris, la règle est hors du marché : son argent est de côté, ou « en liquidités ». En 2008, elle évite la plus grosse partie de la chute. En 2010 et 2011, le marché hésite, et elle sort et revient souvent pour rien.

## Les variantes testées

Un résultat solide doit tenir quand on change un détail. Voici 19 essais, où un seul réglage change à la fois. Le réglage de base (siècle entier, 200 jours, 0,10 % de frais, achat le soir même) y figure trois fois, comme repère.

![Les 19 essais, un par ligne : la règle reste toujours dans la marge d'erreur autour d'acheter et garder.](figures/etape_5_essais.png)

- **Dans aucun essai, l'écart ne dépasse la marge d'erreur.** Mais depuis 2010, c'est de justesse : la règle perd 5,18 points par an, pour une marge de 5,35. Et avec chacune des cinq autres durées, la perte depuis 2010 dépasse la marge, tout juste avec 300 jours.
- **Durée de la moyenne :** sur le siècle, la règle reste un peu devant de 50 à 300 jours, mais 200 jours est la plus flatteuse des six. Et parmi toutes les durées de 50 à 300 jours, aucune n'a une pire chute plus petite que -34 %.
- **Période :** la règle est devant en 1927-1949 et en 1970-1989, derrière dans les cinq autres.
- **Frais :** les 0,10 % sont une hypothèse. Sur le siècle, la règle passe derrière au-delà de 0,22 % environ par achat ou vente. Depuis 1993, elle est derrière même sans frais.
- **Un jour de retard :** si elle attend le lendemain soir pour acheter ou vendre, son avance disparaît.
- **Pire chute :** celle de la règle est plus petite dans les 19 essais.

<details>
<summary><b>Les 19 essais en chiffres</b></summary>

« Règle » et « Garder » donnent le gain par an. L'écart et la marge d'erreur sont en points. L'écart est calculé avant d'arrondir : il peut différer de 0,01 de la soustraction. Les deux dernières colonnes donnent la pire chute de chacun.

| Réglage | Règle | Garder | Écart | Marge | Chute règle | Chute garder |
|---|---:|---:|---:|---:|---:|---:|
| Moyenne de 50 jours | 10,48 % | 10,12 % | +0,35 | ± 2,30 | -40 % | -84 % |
| Moyenne de 100 jours | 10,45 % | 10,12 % | +0,32 | ± 2,27 | -42 % | -84 % |
| Moyenne de 150 jours | 10,79 % | 10,12 % | +0,66 | ± 2,23 | -44 % | -84 % |
| Moyenne de 200 jours | 10,89 % | 10,12 % | +0,76 | ± 2,20 | -34 % | -84 % |
| Moyenne de 250 jours | 10,82 % | 10,12 % | +0,69 | ± 2,17 | -51 % | -84 % |
| Moyenne de 300 jours | 10,65 % | 10,12 % | +0,53 | ± 2,14 | -47 % | -84 % |
| 1927-1949 | 10,34 % | 5,52 % | +4,82 | ± 6,21 | -34 % | -84 % |
| 1950-1969 | 12,84 % | 13,12 % | -0,28 | ± 2,37 | -12 % | -28 % |
| 1970-1989 | 14,13 % | 11,30 % | +2,83 | ± 3,79 | -17 % | -48 % |
| 1990-2009 | 8,11 % | 8,36 % | -0,25 | ± 5,36 | -32 % | -55 % |
| 2010-2025 | 8,96 % | 14,14 % | -5,18 | ± 5,35 | -23 % | -34 % |
| 1933-2025 | 11,02 % | 11,56 % | -0,54 | ± 2,05 | -34 % | -55 % |
| 1993-2025 | 8,35 % | 10,85 % | -2,50 | ± 4,10 | -32 % | -55 % |
| Sans frais | 11,55 % | 10,15 % | +1,39 | ± 2,19 | -34 % | -84 % |
| Frais de 0,10 % | 10,91 % | 10,15 % | +0,76 | ± 2,19 | -34 % | -84 % |
| Frais de 0,25 % | 9,97 % | 10,15 % | -0,18 | ± 2,19 | -37 % | -84 % |
| Frais de 0,50 % | 8,42 % | 10,15 % | -1,73 | ± 2,20 | -43 % | -84 % |
| Achat le soir même | 10,91 % | 10,15 % | +0,76 | ± 2,19 | -34 % | -84 % |
| Achat le lendemain soir | 10,06 % | 10,16 % | -0,10 | ± 2,17 | -41 % | -84 % |

Les six durées partent toutes du même jour, quand la moyenne de 300 jours est connue. C'est pourquoi la règle des 200 jours y gagne 10,89 %, et non 10,91 %. De même, l'essai avec un jour de retard commence un jour plus tard : garder y gagne 10,16 %, et non 10,15 %.

</details>

**Et avec d'autres données ?** La première version du projet utilisait les prix de fonds, des paniers d'actions que l'on achète d'un coup. Ils venaient de Yahoo Finance, depuis 1993 au plus tôt :

- **Un fonds qui suit le S&P 500, environ 500 grandes entreprises américaines :** les 251 durées de moyenne, de 50 à 300 jours, ont été essayées. La règle gagne moins qu'acheter et garder avec chacune. Pour 84 d'entre elles, toutes entre 50 et 143 jours, la perte dépasse la marge d'erreur.
- **13 fonds, dont celui-ci :** cinq suivent des actions américaines, six suivent chacun un autre pays, et deux regroupent plusieurs pays. Avec 200 jours, la règle gagne plus sur un seul, l'Allemagne, de moins de 0,1 point par an. Sa pire chute est plus petite sur 12 des 13. L'exception est le Dow Jones, 30 grandes entreprises américaines : depuis 1998, elle y gagne 2,7 % par an contre 8,8 %, avec une pire chute un peu plus forte. C'est aussi le seul fonds où l'écart dépasse la marge d'erreur, et c'est la règle qui perd.

Les conditions de Yahoo, lues seulement après coup, interdisent de collecter ses prix automatiquement sans autorisation. La source a donc été remplacée : ni les prix de Yahoo, ni ces essais ne sont dans ce dossier.

## Pourquoi la règle perd souvent un peu, et se rattrape rarement

Elle vend quand le marché a déjà baissé. En général, le prix repasse vite au-dessus de sa moyenne, et elle rachète plus cher. En un siècle, c'est arrivé après 243 ventes sur 280, pour un prix 1,4 % plus haut en moyenne.

Elle se rattrape quand une longue crise suit la vente. Voici, pour chaque période, sa meilleure vente, avec la baisse évitée et la date. La dernière colonne rappelle l'écart de gain par an, en points :

| Période | Ventes | Rachats plus chers | Surcoût moyen | Meilleure vente | Écart |
|---|---:|---:|---:|---:|---:|
| 1927-1949 | 65 | 55 | 1,6 % | 58 % (mars 1931) | +4,82 |
| 1950-1969 | 52 | 43 | 0,8 % | 14 % (novembre 1969) | -0,28 |
| 1970-1989 | 48 | 40 | 1,0 % | 26 % (novembre 1973) | +2,83 |
| 1990-2009 | 69 | 63 | 1,4 % | 30 % (juin 2008) | -0,25 |
| 2010-2025 | 46 | 42 | 2,0 % | 10 % (avril 2022) | -5,18 |

Après la vente de novembre 1969, la règle ne rachète qu'en septembre 1970. La plus grande partie de la baisse évitée compte donc dans l'écart de 1970-1989.

Les petites pertes arrivent à toutes les périodes. Depuis 2010, elles coûtent plus cher, et aucune longue crise ne les a compensées.

## Les limites

**Ce qu'on peut en conclure**

- Le siècle entier n'est testé que sur un marché, avec peu de grandes crises. Sur les 13 fonds, plus récents, l'avance ne se répète presque jamais.
- L'avance sur le siècle vient surtout de la crise de 1929. En partant de 1933, la règle passe derrière.
- La durée de 200 jours est peut-être connue parce qu'elle a bien marché sur ces années-là, comme le signale Faber. Dans ce cas, son résultat est flatteur.
- Les 19 essais utilisent en grande partie les mêmes années : ce ne sont pas 19 preuves séparées. Les 13 fonds se recoupent aussi.
- D'autres calculs ont été faits sur les mêmes données, sans changer la réponse : 98 dates de départ, 90 périodes de dix ans, des crises retirées une par une, et le signal regardé en fin de mois. Sur les 90 périodes de dix ans, avec 0,10 % de frais, l'écart dépasse la marge d'erreur dans six : quatre en faveur de la règle, qui commencent de 1965 à 1968, et deux contre elle, 1947-1956 et 2010-2019. Le hasard seul en donnerait environ neuf.
- La pire chute n'est pas toujours plus petite : ni sur le Dow Jones, ni dans 2 des 90 périodes de dix ans, 1991-2000 et 2010-2019.
- La source des données a changé en cours de route, pour deux raisons : les conditions de Yahoo, et un siècle de données au lieu de 33 ans. Mais les résultats des deux sources étaient déjà connus, et le siècle est plus favorable à la règle. C'est pour cela que la page montre aussi la période depuis 1993, où elle perd.
- Le critère, le gain par an, a lui aussi été fixé quand de premiers calculs existaient déjà. Mais ce n'est pas le plus favorable à la règle, qui fait mieux sur le risque et la pire chute.
- La marge d'erreur est un calcul simplifié : 1,645 fois la volatilité de l'écart entre les deux placements, divisée par la racine carrée du nombre d'années. Il fait comme si chaque jour était indépendant des autres. On peut aussi rejouer l'histoire des milliers de fois, avec des jours tirés au sort. Sur le siècle, la marge est alors environ 10 % plus grande, et la conclusion ne change pas. Parmi les 19 essais, un seul en dépend, 2010-2025 : en tirant les jours par groupes de 20 ou plus, la marge devient plus petite, et la perte de la règle la dépasse.

**Ce que la simulation simplifie**

- La règle décide et achète au même prix, celui de la clôture (le dernier prix du jour). Ce n'est pas tout à fait possible en vrai, et cela compte beaucoup : avec un jour de retard, son avance disparaît.
- Les impôts sont ignorés, ce qui avantage la règle, car elle vend souvent.
- Les frais sont les mêmes pendant un siècle, ce qui avantage aussi la règle. Autrefois, acheter ou vendre coûtait bien plus cher : 0,84 % en moyenne de 1925 à 2000 (Jones, 2002). Avec cette moyenne jusqu'en 2000, puis 0,10 %, la règle gagne 7,73 % par an, contre 10,14 % en gardant. La perte, 2,42 points, dépasse un peu la marge d'erreur, 2,20. Mais avec des jours tirés au sort, elle est juste au bord. En partant de 1933, elle est bien au-delà : 3,76 points, pour une marge de 2,06. Même avec 0,50 % jusqu'en 1974 seulement, la règle passe derrière. Sur le siècle, sa pire chute reste pourtant bien plus petite que celle du marché, même avec 0,84 % jusqu'en 2000 : -46 %, contre -84 %. Mais avec ces frais, cette chute est plus forte que celle du marché dans 20 des 90 périodes de dix ans, au lieu de 2 avec 0,10 %.
- Avant les années 1970, aucun fonds ouvert au public ne permettait d'acheter tout le marché d'un coup : le résultat y est théorique. Et les premiers fonds ne suivaient que les grandes entreprises.
- Pour garder la même part d'actions, le mélange fixe achète ou vend un peu chaque jour. Ces frais, environ 0,04 point par an, ne sont pas comptés.

**Les données**

- Jusqu'en juillet 1962, elles ne contiennent que la bourse de New York (NYSE). Deux autres bourses américaines s'ajoutent ensuite : l'AMEX en 1962, puis le Nasdaq en 1972.
- Les entreprises disparues depuis y sont aussi : chaque mois, le calcul prend toutes les entreprises américaines cotées au début du mois. Sans elles, le gain du marché serait trop beau.
- L'inflation n'est pas retirée : 1 $ de 1927 ne vaut pas 1 $ d'aujourd'hui.
- Le taux de l'argent de côté est arrondi dans le fichier. Sur un siècle, les montants en dollars sont donc sans doute trop bas, d'environ 8 % : 1 $ laissé de côté y devient 23 $, contre 25 $ d'après le [CFA Institute](https://rpc.cfainstitute.org/research/foundation/2026/past-100-years-us-markets). L'écart entre la règle et acheter et garder en dépend peu, car le même arrondi joue sur les deux.

Ce projet sert à apprendre. Ce n'est pas un conseil d'investissement.

## Les sources

**Données :** [bibliothèque de Kenneth R. French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), université Dartmouth, fichier « Fama/French 3 Factors [Daily] ». Les données appartiennent à Eugene F. Fama et Kenneth R. French.

**Études :**

- Faber (2007), [A Quantitative Approach to Tactical Asset Allocation](https://doi.org/10.3905/jwm.2007.674809), *The Journal of Wealth Management*, 9(4), 69-79. Une règle proche : une moyenne de 10 mois, regardée une fois par mois. Dans la [mise à jour de 2013](https://mebfaber.com/wp-content/uploads/2016/05/SSRN-id962461.pdf), elle gagne un peu plus que le marché depuis 1901, avec moins de risque. Mais les frais ne sont pas comptés.
- Clare, Seaton, Smith et Thomas (2013), [Breaking into the blackbox: Trend following, stop losses and the frequency of trading – The case of the S&P500](https://doi.org/10.1057/jam.2013.11), *Journal of Asset Management*, 14(3), 182-194. Les auteurs concluent que des règles simples, dont celle des 200 jours, font mieux que garder le S&P 500. Leur comparaison va de juillet 1988 à juin 2011, avec 0,20 % de frais par achat ou vente. Pour la règle des 200 jours, en gain par an, leur conclusion est vraie si l'on regarde le signal en fin de mois (10,66 % contre 9,49 %), mais pas si on le regarde chaque jour, comme ici (7,68 %). Ces chiffres viennent de leur [version de travail de 2012](https://www.york.ac.uk/media/economics/documents/discussionpapers/2012/1211.pdf). Avec les données de ce projet, sur les mêmes années et avec les mêmes frais, on trouve presque pareil : 10,58 % en fin de mois, 9,57 % en gardant et 7,84 % chaque jour. Mais sur le siècle, avec 0,10 % de frais, la fin de mois ne fait pas mieux que garder : 9,49 % par an contre 10,15 %, avec une pire chute de -54 %.
- Zakamulin (2014), [The real-life performance of market timing with moving average and time-series momentum rules](https://doi.org/10.1057/jam.2014.25), *Journal of Asset Management*, 15(4), 261-278. L'étude refait les calculs avec des frais réalistes, et sans choisir la règle après coup. Sa conclusion, d'après son résumé : les résultats affichés d'habitude pour ce type de règles sont très surestimés.
- Sullivan, Timmermann et White (1999), [Data-Snooping, Technical Trading Rule Performance, and the Bootstrap](https://doi.org/10.1111/0022-1082.00163), *The Journal of Finance*, 54(5), 1647-1691. Quand on garde la meilleure règle parmi des milliers, son succès peut venir du hasard. Dans leur étude, la meilleure règle de 1897-1986 résiste à ce contrôle, mais son succès ne se répète pas de 1987 à 1996. C'est pour cela que cette page ne montre pas seulement le meilleur essai.
- Jones (2002), [A Century of Stock Market Liquidity and Trading Costs](https://doi.org/10.2139/ssrn.313681), document de travail, université Columbia. Ce que coûtait un achat ou une vente à la bourse de New York, de 1925 à 2000.

## Relancer le projet

Il faut [uv](https://docs.astral.sh/uv/), qui installe tout seul Python et les bibliothèques. Télécharge ce dossier, ouvre un terminal dedans, puis lance :

```bash
uv run python main.py
```

Le premier lancement télécharge les données et les range dans `data/`. Le programme affiche ensuite les tableaux de résultats de cette page et redessine les images dans `figures/`. Les chiffres peuvent bouger un peu si la source corrige le passé. Les autres chiffres cités dans le texte, comme les départs en janvier ou les tirages au sort, viennent de calculs faits à part.

Les tests utilisent des chiffres inventés, et marchent sans les données. Un seul relit les vraies données, si elles sont déjà téléchargées :

```bash
uv run pytest
```

| Fichier | Rôle |
|---|---|
| `market.py` | Étape 1 : les données et les rendements |
| `strategy.py` | Étapes 2 et 3 : la règle, puis la simulation avec frais |
| `metrics.py` | Étape 4 : le gain, le risque, la pire chute et la marge d'erreur |
| `robustness.py` | Étape 5 : les 19 essais et le détail des ventes |
| `charts.py` | Les graphiques |
| `main.py` | Lance tout |
| `tests/` | De petits exemples, vérifiables à la main, et le programme entier sur un marché inventé |

## L'aide d'une IA

J'ai fait ce projet pour apprendre les bases du métier, étape par étape, avec Claude, une IA d'Anthropic. Elle a écrit le code, les tests et cette page. Elle a aussi recalculé les résultats à part, sans le code du projet. De mon côté, j'ai lancé trois des programmes sur mon ordinateur. J'ai aussi calculé un petit exemple : 100 $ qui gagnent 10 %, puis perdent 10 %, deviennent 99 <span>$</span>, car les -10 % s'appliquent sur 110 $.

## Licence

Le code, cette page et les images sont sous [licence MIT](LICENSE). Les données n'en font pas partie : leurs auteurs permettent d'en tirer des statistiques et des graphiques, mais pas de les redistribuer. Chacun les télécharge donc chez soi.
