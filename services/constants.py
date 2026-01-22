ALIAS_VILLES = {
    "bobo": "Bobo-Dioulasso",
    "bobo-dioulasso": "Bobo-Dioulasso",
    "ouaga": "Ouagadougou",
    "ouagadougou": "Ouagadougou",
    "koudougou": "Koudougou",
    "fada": "Fada N'Gourma",
    # ajoute d'autres alias si besoin
}
CULTURES_LIST = [
    "maïs", "mais", "riz", "sorgho", "mil", "arachide", "niébé", "niebe",
    "coton", "oignon", "tomate", "tomates", "piment", "gombo", "soja", "sésame", "sesame", "tomate", "tomates",
    "piment", "piments",
    "oignon", "oignons",
    "gombo", "gombos",
    "maïs", "mais",
    "riz",
    "sorgho",
    "mil",
    "arachide", "arachides",
    "niébé", "niebe", "niebés",
    "coton",
    "soja",
    "sésame", "sesame", "sésames"

]

SOLS_LIST = [
    "sol sablo-limoneux", "sol limoneux", "sol argileux",
    "sol sableux", "sol ferrugineux", "sol hydromorphe",
    "sol ferralitique", "sol volcanique", "sol noir", "sol brun"
]

# Version simplifiée (sans "sol") pour la détection par mots
SOLS_KEYWORDS = [
    "sablo-limoneux", "limoneux", "argileux", "sableux",
    "ferrugineux", "hydromorphe", "ferralitique",
    "volcanique", "noir", "brun"
]

# mots-clés pour détecter ENGRAIS
ENGRAIS_KEYWORDS = {"engrais", "fertilisant", "fertilisation", "npk", "urée", "uree", "uree", "urée", "uree", "engraisser", "nutriment", "amendement"}

SYNONYMES_INTENT = {
    "planter": "INTENT_PERIODE",
    "semer": "INTENT_PERIODE",
    "météo": "INTENT_METEO",
    "temps": "INTENT_METEO",
    "pluie": "INTENT_METEO",
    "maladie": "INTENT_MALADIE",
    "parasite": "INTENT_MALADIE",
    "sol": "INTENT_SOL",
    "terre": "INTENT_SOL",
    # salutations kept simple
    "bonjour": "INTENT_SALUTATION",
    "salut": "INTENT_SALUTATION",
    # remerciement explicit
    "merci": "INTENT_REMERCIEMENT",
    "engrais": "INTENT_ENGRAIS",
    "fertiliser": "INTENT_ENGRAIS",
    "sèche": "INTENT_SAISON_SECHE",
    "nutriment": "INTENT_ENGRAIS",
    "npk": "INTENT_ENGRAIS",
    "améliorer": "INTENT_PRODUCTIVITE",
    "augmenter": "INTENT_PRODUCTIVITE",
    "optimiser": "INTENT_PRODUCTIVITE",
    "rendement": "INTENT_PRODUCTIVITE",
    "productivité": "INTENT_PRODUCTIVITE",
    "récolter": "INTENT_RECOLTE",
    "recolter": "INTENT_RECOLTE",
    "récolte": "INTENT_RECOLTE",
    "recolte": "INTENT_RECOLTE",
    "cueillir": "INTENT_RECOLTE",
    "moissonner": "INTENT_RECOLTE"

}