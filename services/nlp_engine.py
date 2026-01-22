# -------------------------
# NLP : spaCy + matcher
# -------------------------
import spacy
from spacy.matcher import Matcher

nlp = spacy.load("fr_core_news_sm")
matcher = Matcher(nlp.vocab)

# Période / planter
matcher.add("INTENT_PERIODE", [
    [{"LEMMA": {"IN": ["planter", "semer", "cultiver"]}}],
    [{"LOWER": {"IN": ["période", "quand", "moment"]}}]
])

# Météo
matcher.add("INTENT_METEO", [
    [{"LOWER": {"IN": ["météo", "temps", "climat", "pluie"]}}],
    [{"LOWER": {"IN": ["prévision", "prevision", "prévisions", "previsions"]}}, {"LOWER": {"IN": ["météo", "temps", "climat"]}}],
    [{"LOWER": {"IN": ["météo", "temps"]}}, {"LOWER": {"IN": ["demain", "semaine", "prochain", "futur"]}}]
])

# Maladie / lutte / parasites (élargi)
matcher.add("INTENT_MALADIE", [
    [{"LEMMA": {"IN": ["maladie", "parasite", "infection", "symptôme", "traiter", "lutter", "combattre", "protéger"]}}],
    [{"LOWER": {"IN": ["chenille", "chenilles", "puceron", "pucerons", "limace", "larve"]}}]
])

# Sol
matcher.add("INTENT_SOL", [
    [{"LEMMA": {"IN": ["sol", "terrain", "terre"]}}]
])

# Recommandation générale / productivité / rendement
matcher.add("INTENT_PRODUCTIVITE", [
    [{"LEMMA": {"IN": ["améliorer", "augmenter", "optimiser", "booster"]}}],
    [{"LEMMA": {"IN": ["rendement", "productivité", "productivite"]}}]
])


# Salutations (retirer "merci" d'ici)
matcher.add("INTENT_SALUTATION", [
    [{"LOWER": {"IN": ["bonjour", "salut", "bonsoir", "hey", "hello"]}}],
    [{"LOWER": {"IN": ["hi"]}}]
])

# Remerciements (nouveau intent)
matcher.add("INTENT_REMERCIEMENT", [
    [{"LOWER": {"IN": ["merci", "merci beaucoup", "merci bien", "thanks"]}}],
])

# Au revoir
matcher.add("INTENT_AUREVOIR", [
    [{"LOWER": "au"}, {"LOWER": "revoir"}],
    [{"LOWER": "a"}, {"LOWER": "bientot"}],
    [{"LOWER": "à"}, {"LOWER": "bientôt"}],
    [{"LOWER": "a"}, {"LOWER": "plus"}],
    [{"LOWER": "à"}, {"LOWER": "plus"}],
    [{"LOWER": {"IN": ["bye", "adieu", "ciao", "à+", "a+" ]}}]
])

# Engrais (élargi)
# Engrais (élargi) - patterns supplémentaires
matcher.add("INTENT_ENGRAIS", [
    [{"LOWER": {"IN": ["engrais", "fertilisant", "fertilisation", "npk", "uree", "urée", "amendement"]}}],
    [{"LOWER": {"IN": ["quel", "quels", "quelle", "quelles"]}}, {"LEMMA": {"IN": ["engrais", "fertiliser", "fertilisation"]}}],
    [{"LOWER": "engrais"}, {"LOWER": {"IN": ["pour", "adapté", "adaptés", "contre", "chez", "sur"]}}, {"OP": "*"}]
])


# Saison sèche
matcher.add("INTENT_SAISON_SECHE", [
    [{"LOWER": {"IN": ["sèche", "seche", "sécheresse", "secheresse"]}}],
    [{"LOWER": {"IN": ["saison", "période", "periode"]}}, {"LOWER": {"IN": ["sèche", "seche"]}}]
])

matcher.add("INTENT_ARROSAGE", [
    [{"LOWER": {"IN": ["arroser", "arrosage"]}}, {"LOWER": "mes"}, {"IS_ALPHA": True}],
    [{"LOWER": {"IN": ["fréquence", "quantité"]}}, {"LOWER": "d"}, {"LOWER": "arrosage"}],
    [{"LOWER": "combien"}, {"LOWER": "arroser"}],
    [{"LOWER": "à"}, {"LOWER": "quelle"}, {"LOWER": "fréquence"}, {"LOWER": "arroser"}],
])


matcher.add("INTENT_ENGRAIS_SOL", [
    [{"LOWER": "engrais"}, {"LOWER": {"IN": ["pour", "sur"]}}, {"LOWER": "un"}, {"IS_ALPHA": True}],
    [{"LOWER": "engrais"}, {"LOWER": {"IN": ["pour", "sur"]}}, {"IS_ALPHA": True}],
    [{"LOWER": "quel"}, {"LOWER": "engrais"}, {"LOWER": {"IN": ["pour", "sur"]}}, {"IS_ALPHA": True}],
    [{"LOWER": "engrais"}, {"LOWER": "sol"}],
    [{"LOWER": {"IN": ["type", "types"]}}, {"LOWER": "engrais"}, {"LOWER": "sol"}]
])


matcher.add("INTENT_SOL_PAR_CULTURE", [
    [{"LOWER": "sol"}, {"LOWER": "pour"}, {"IS_ALPHA": True}],
    [{"LOWER": "type"}, {"LOWER": "de"}, {"LOWER": "sol"}, {"LOWER": "pour"}],
    [{"LOWER": "sol"}, {"LOWER": {"IN": ["adapte", "adapté"]}}, {"LOWER": "pour"}],
])

matcher.add("INTENT_CULTURES_PAR_SOL", [
    [{"LOWER": {"IN": ["culture", "cultures"]}}, {"LOWER": {"IN": ["pour", "adapté", "adaptée"]}}, {"LOWER": "un"}, {"IS_ALPHA": True}],
    [{"LOWER": "culture"}, {"LOWER": "sol"}],
    [{"LOWER": "adapté"}, {"LOWER": "à"}, {"LOWER": "un"}, {"IS_ALPHA": True}],
])

# Récolte
matcher.add("INTENT_RECOLTE", [
    [{"LEMMA": {"IN": ["récolter", "recolter", "récolte", "recolte", "cueillir", "moissonner"]}}],
    [{"LOWER": {"IN": ["période", "periode", "moment", "quand"]}}, {"LOWER": {"IN": ["récolter", "recolter", "récolte", "recolte"]}}],
    [{"LOWER": "quand"}, {"LOWER": {"IN": ["récolter", "recolter", "récolte", "recolte"]}}],
])

def get_nlp():
    return nlp

def get_matcher():
    return matcher
