# ✈️ Airport Climate Risk Analytics & Parametric Insurance

## 📌 Présentation du Projet
Ce projet présente un outil d'aide à la décision et de tarification actuarielle dédié à la gestion des risques climatiques pour les infrastructures aéroportuaires. L'objectif est de modéliser les pertes financières liées aux événements météorologiques extrêmes (comme les fortes tempêtes de vent) et de structurer un produit d'**assurance paramétrique** (indexée) comme outil de couverture.

## 🧮 Composantes Techniques & Actuarielles
Le projet est structuré autour de trois piliers fondamentaux :
1. **Modélisation Stochastique :** Génération de données climatiques combinant un régime standard (Loi de Weibull) et des scénarios catastrophes rares mais sévères (Loi de Pareto Généralisée - GPD), conformément à la **Théorie des Valeurs Extrêmes (EVT)**.
2. **Mesures de Risque Réglementaires :** Calcul empirique et dynamique de la **Value at Risk (VaR)** et de la **Tail Value at Risk (TVaR / Expected Shortfall)** pour quantifier l'exposition financière de l'aéroport.
3. **Ingénierie Financière (Pricing) :** Conception d'un contrat de couverture paramétrique avec calibrage du seuil de déclenchement (*Trigger*), du capital maximum assuré et calcul de la prime pure et chargée.

## 🛠️ Technologies Utilisées
* **Langage :** Python
* **Interface Graphique :** Streamlit
* **Modélisation & Statistiques :** NumPy, Pandas, SciPy (stats)
* **Visualisation Dynamic :** Plotly Express

## 🚀 Installation et Lancement en Local
Pour exécuter ce projet sur votre machine :
1. Clonez le dépôt.
2. Installez les dépendances : `pip install -r requirements.txt`
3. Lancez l'application : `python -m streamlit run app.py`