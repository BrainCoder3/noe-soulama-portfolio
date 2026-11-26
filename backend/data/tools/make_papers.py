"""Restructure the portfolio articles into the layout of a scientific paper (EN + FR).

Existing measurements and sentences are kept verbatim (referenced by block index in the
original file); only the structure, headings and the added sections are new:
author line, abstract, keywords, introduction with contributions, related work with real
references, numbered sections, numbered tables/figures, conclusion, code availability,
disclosure, references.

Usage:  python make_papers.py <original_articles.json> <output_articles.json>
"""
import json, sys, copy

SRC, DST = sys.argv[1], sys.argv[2]
orig = {a["slug"]: a for a in json.load(open(SRC, encoding="utf8"))}

AUTHOR = {
    "en": "Doubié Judicael Noé Soulama · ENSA Tétouan, Abdelmalek Essaâdi University (Morocco) · Technical report, {date} · Not peer-reviewed",
    "fr": "Doubié Judicael Noé Soulama · ENSA de Tétouan, Université Abdelmalek Essaâdi (Maroc) · Rapport technique, {date} · Non évalué par des pairs",
}
MONTHS = {"2026-10": ("October 2026", "octobre 2026"), "2026-11": ("November 2026", "novembre 2026")}


def H(en, fr): return {"type": "h2", "text_en": en, "text_fr": fr}
def P(en, fr): return {"type": "p", "text_en": en, "text_fr": fr}
def L(en, fr): return {"type": "list", "items_en": en, "items_fr": fr}
def C(en, fr): return {"type": "callout", "text_en": en, "text_fr": fr}


CONTRIB = P("The contributions of this report are:", "Les contributions de ce rapport sont :")


def build(slug, title, subtitle, abstract, keywords, sections, refs, disclosure=None):
    a = copy.deepcopy(orig[slug])
    old = a["blocks"]
    en_date, fr_date = MONTHS[a["date"]]
    blocks = [P(AUTHOR["en"].format(date=en_date), AUTHOR["fr"].format(date=fr_date)),
              H("Abstract", "Résumé"), P(*abstract),
              P("Keywords: " + keywords[0], "Mots-clés : " + keywords[1])]
    for item in sections:
        blocks.append(copy.deepcopy(old[item]) if isinstance(item, int) else item)
    blocks.append(H("Code and data availability", "Disponibilité du code et des données"))
    blocks.append(P(f"All code, configurations and result files are public: {a['repo_url']}",
                    f"Le code, les configurations et les fichiers de résultats sont publics : {a['repo_url']}"))
    if disclosure:
        blocks.append(H("Disclosure", "Déclaration"))
        blocks.append(P(*disclosure))
    blocks.append(H("References", "Références"))
    blocks.append(L(refs, refs))
    # number tables and figures in reading order
    nt = nf = 0
    for b in blocks:
        if b["type"] == "table":
            nt += 1
            b["caption_en"] = f"Table {nt}. " + b["caption_en"]
            b["caption_fr"] = f"Tableau {nt}. " + b["caption_fr"]
        elif b["type"] == "figure":
            nf += 1
            b["caption_en"] = f"Figure {nf}. " + b["caption_en"]
            b["caption_fr"] = f"Figure {nf}. " + b["caption_fr"]
    a["title"] = {"en": title[0], "fr": title[1]}
    a["subtitle"] = {"en": subtitle[0], "fr": subtitle[1]}
    a["blocks"] = blocks
    words = sum(len(" ".join(str(v) for k, v in b.items() if k.endswith("_en")).split()) for b in blocks)
    a["reading_minutes"] = max(4, round(words / 220))
    return a


papers = []

# ---------------------------------------------------------------- 1. streaming monitor
papers.append(build(
    "watching-a-model-without-the-answers",
    ("Label-free monitoring of a streaming classifier: detecting input degradation from model confidence",
     "Surveiller un classifieur en flux sans étiquettes : détecter la dégradation des entrées à partir de la confiance du modèle"),
    ("A Kafka and Docker pipeline that watches a classifier while its inputs degrade, and raises an alert from the model's own confidence, without ground-truth labels.",
     "Un pipeline Kafka et Docker qui surveille un classifieur pendant que ses entrées se dégradent, et donne l'alerte à partir de la confiance du modèle, sans étiquettes de vérité."),
    ("Deployed models rarely receive true labels in time, so their failures under changing inputs often go unnoticed. This report studies a simple label-free monitor placed after a classifier in a streaming pipeline built on Apache Kafka and Docker Compose. The monitor compares the mean confidence of windows of 50 predictions with a clean baseline, and raises an alert after two consecutive abnormal windows. On a controlled stream of 1,600 images degraded by Gaussian noise in four phases, the monitor produced no false alarm in the first clean phase over 20 random seeds, and detected both the degradation and the recovery after 100 events in every run. The same code, run on a real Kafka broker, reproduced the offline result exactly. A comparison with two classic sequential detectors, with thresholds calibrated on separate clean streams, shows that a CUSUM detects the mild noise about three times faster (35 events in median) at the same zero false-alarm level. The study is limited to a small digit dataset, synthetic noise and a single-node broker, and a confidence-based signal cannot detect models that are confidently wrong.",
     "Les modèles déployés reçoivent rarement les vraies étiquettes à temps, si bien que leurs défaillances face à des entrées qui changent passent souvent inaperçues. Ce rapport étudie un moniteur simple, sans étiquettes, placé après un classifieur dans un pipeline en flux construit avec Apache Kafka et Docker Compose. Le moniteur compare la confiance moyenne de fenêtres de 50 prédictions à une référence mesurée sur données propres, et donne l'alerte après deux fenêtres anormales consécutives. Sur un flux contrôlé de 1 600 images dégradées par un bruit gaussien en quatre phases, le moniteur n'a produit aucune fausse alerte pendant la première phase propre sur 20 graines aléatoires, et a détecté la dégradation comme le retour à la normale après 100 événements à chaque fois. Le même code, exécuté sur un vrai broker Kafka, a reproduit exactement le résultat hors ligne. Une comparaison avec deux détecteurs séquentiels classiques, dont les seuils sont calibrés sur des flux propres séparés, montre qu'un CUSUM détecte le bruit léger environ trois fois plus vite (35 événements en médiane) pour le même niveau de zéro fausse alerte. L'étude se limite à un petit jeu de chiffres manuscrits, à un bruit synthétique et à un broker à un seul nœud, et un signal fondé sur la confiance ne peut pas repérer un modèle qui se trompe avec assurance."),
    ("label-free monitoring, distribution shift, model confidence, Apache Kafka, MLOps",
     "surveillance sans étiquettes, changement de distribution, confiance du modèle, Apache Kafka, MLOps"),
    [
        H("1. Introduction", "1. Introduction"), 1,
        P("In production, the true labels that would reveal a failing model usually arrive late, or never. A useful monitoring layer must therefore rely on signals the model produces by itself. This report asks a narrow question: can the mean confidence of a classifier, observed in a stream, reveal that its inputs are degrading, quickly and without false alarms?",
          "En production, les vraies étiquettes qui révéleraient qu'un modèle se trompe arrivent en général tard, ou jamais. Une couche de surveillance utile doit donc s'appuyer sur des signaux que le modèle produit lui-même. Ce rapport pose une question précise : la confiance moyenne d'un classifieur, observée dans un flux, peut-elle révéler que ses entrées se dégradent, rapidement et sans fausse alerte ?"),
        CONTRIB,
        L(["A streaming architecture in which a producer, a classifier and a monitor communicate only through Kafka topics, behind a small message-bus interface that also runs in memory for testing.",
           "A windowed, label-free detection rule with a two-window confirmation for both degradation and recovery.",
           "A controlled evaluation over 20 seeds, and a reproduction of the result on a real broker."],
          ["Une architecture en flux dans laquelle un producteur, un classifieur et un moniteur ne communiquent que par des topics Kafka, derrière une petite interface de bus de messages qui fonctionne aussi en mémoire pour les tests.",
           "Une règle de détection par fenêtres, sans étiquettes, avec une confirmation sur deux fenêtres pour la dégradation comme pour le retour à la normale.",
           "Une évaluation contrôlée sur 20 graines, et la reproduction du résultat sur un vrai broker."]),
        H("2. Related work", "2. Travaux connexes"),
        P("Concept drift and dataset shift are well studied, and surveys describe detectors based on the error rate, which require labels [1], as well as label-free tests on input or output distributions [2]. Maximum softmax probability is a classical baseline for detecting misclassified and out-of-distribution examples [3], although modern networks are often poorly calibrated [4]. Sequential change detection goes back to the CUSUM scheme [5]. Kafka provides the publish-subscribe log used here [6], and the engineering difficulty of keeping machine learning systems reliable in production is well documented [7]. This work does not propose a new detector: it studies how a simple confidence signal behaves end to end in a real streaming architecture.",
          "Le changement de concept et le changement de distribution sont bien étudiés, et les synthèses décrivent des détecteurs fondés sur le taux d'erreur, qui exigent des étiquettes [1], ainsi que des tests sans étiquettes sur la distribution des entrées ou des sorties [2]. La probabilité softmax maximale est une référence classique pour repérer les exemples mal classés ou hors distribution [3], même si les réseaux modernes sont souvent mal calibrés [4]. La détection séquentielle de changement remonte au schéma CUSUM [5]. Kafka fournit le journal publication-abonnement utilisé ici [6], et la difficulté de garder des systèmes d'apprentissage automatique fiables en production est bien documentée [7]. Ce travail ne propose pas de nouveau détecteur : il étudie comment un signal de confiance simple se comporte de bout en bout dans une vraie architecture en flux."),
        H("3. System and method", "3. Système et méthode"), 4, 5,
        H("3.1 Label-free detection rule", "3.1 Règle de détection sans étiquettes"), 7, 8,
        H("4. Experimental setup", "4. Protocole expérimental"),
        P("The stream contains 1,600 images replayed in four phases: clean, mild noise, strong noise, then clean again. The phase boundaries are known to the experimenter but never given to the monitor. The offline evaluation repeats the stream with 20 random seeds and records false alarms during the first clean phase, and the delays to detect the degradation and the recovery. In the original demo the monitor could also use accuracy when labels were attached to the events; rerunning all 20 seeds with the labels removed gives exactly the same alerts, so the results below are label-free.",
          "Le flux contient 1 600 images rejouées en quatre phases : propre, bruit léger, bruit fort, puis de nouveau propre. Les limites des phases sont connues de l'expérimentateur mais jamais transmises au moniteur. L'évaluation hors ligne répète le flux avec 20 graines aléatoires et relève les fausses alertes pendant la première phase propre, ainsi que les délais de détection de la dégradation et du retour à la normale. Dans la démo d'origine, le moniteur pouvait aussi utiliser la précision quand les étiquettes accompagnaient les événements ; en relançant les 20 graines sans les étiquettes, on obtient exactement les mêmes alertes, donc les résultats ci-dessous sont bien sans étiquettes."),
        H("5. Results", "5. Résultats"), 10, 11, 12,
        H("5.1 Reproduction on a real broker", "5.1 Reproduction sur un vrai broker"), 14, 15, 16,
        H("5.2 Which detection algorithm? Windows, EWMA and CUSUM", "5.2 Quel algorithme de détection ? Fenêtres, EWMA et CUSUM"),
        P("The window rule was my first idea, so I could not say whether it was a good choice. I compared it with two classic sequential detectors, all fed with the confidence only: an exponentially weighted moving average (EWMA, λ = 0.1) [8] and a one-sided CUSUM on the drop of confidence [5]. All three run in constant time per event with one to three numbers in memory. False alarms are counted on long clean streams of 10,000 events, delays on the 1,600-event stream, over 20 seeds.",
          "La règle par fenêtres était ma première idée, et je ne pouvais pas dire si c'était un bon choix. Je l'ai comparée à deux détecteurs séquentiels classiques, nourris eux aussi par la seule confiance : une moyenne mobile exponentielle (EWMA, λ = 0,1) [8] et un CUSUM unilatéral sur la baisse de confiance [5]. Les trois tournent en temps constant par événement, avec un à trois nombres en mémoire. Les fausses alertes sont comptées sur de longs flux propres de 10 000 événements, les délais sur le flux de 1 600 événements, sur 20 graines."),
        P("My first run used textbook thresholds (EWMA L = 3, CUSUM h = 8) and gave 26.7 and 8.4 false alarms per 10,000 clean events. The reason is visible in the data: the confidence is far from Gaussian, mostly close to 1 with sudden drops on hard but clean images, so thresholds designed for a roughly normal signal are too tight. I therefore calibrated each threshold on 20 separate clean streams (the most sensitive value with no false alarm) and measured everything on other seeds.",
          "Mon premier essai utilisait des seuils de manuel (EWMA L = 3, CUSUM h = 8) et a donné 26,7 et 8,4 fausses alertes pour 10 000 événements propres. La raison se voit dans les données : la confiance est loin d'une loi normale, presque toujours proche de 1 avec des chutes brutales sur des images propres mais difficiles, donc des seuils pensés pour un signal à peu près normal sont trop serrés. J'ai donc calibré chaque seuil sur 20 flux propres séparés (la valeur la plus sensible sans fausse alerte) et tout mesuré sur d'autres graines."),
        {"type": "table",
         "caption_en": "Label-free detectors with calibrated thresholds, 20 seeds. Delays in events after the start of the mild noise.",
         "caption_fr": "Détecteurs sans étiquettes avec seuils calibrés, 20 graines. Délais en événements après le début du bruit léger.",
         "headers_en": ["Detector", "False alarms / 10,000 clean events", "Detection delay, median (min–max)", "Recovery delay, median", "Memory"],
         "headers_fr": ["Détecteur", "Fausses alertes / 10 000 événements propres", "Délai de détection, médiane (min–max)", "Délai de retour, médiane", "Mémoire"],
         "rows_en": [["Fixed windows of 50 (k = 3)", "0", "100 (100–100)", "100", "3 numbers"],
                     ["EWMA (λ = 0.1, L = 6.5)", "0", "90 (15–410)", "8", "1 number"],
                     ["CUSUM (k = 0.5, h = 20)", "0", "35 (16–94)", "41", "1 number"]],
         "rows_fr": [["Fenêtres fixes de 50 (k = 3)", "0", "100 (100–100)", "100", "3 nombres"],
                     ["EWMA (λ = 0,1, L = 6,5)", "0", "90 (15–410)", "8", "1 nombre"],
                     ["CUSUM (k = 0,5, h = 20)", "0", "35 (16–94)", "41", "1 nombre"]]},
        C("At zero false alarm, CUSUM notices the mild noise about three times faster than the window rule (35 events against 100, in median), with less memory. The calibrated EWMA is much less regular (15 to 410 events) and flickers during the mild noise, but it recovers fastest.",
          "À zéro fausse alerte, CUSUM remarque le bruit léger environ trois fois plus vite que la règle par fenêtres (35 événements contre 100, en médiane), avec moins de mémoire. L'EWMA calibré est beaucoup moins régulier (de 15 à 410 événements) et hésite pendant le bruit léger, mais c'est lui qui revient le plus vite à la normale."),
        {"type": "figure", "src": "/articles/streaming-compare-timeline.webp",
         "alt_en": "Confidence over one stream with the noise phases, and below it the periods flagged as degraded by the window rule, EWMA and CUSUM.",
         "alt_fr": "Confiance sur un flux avec les phases de bruit, et en dessous les périodes signalées comme dégradées par la règle des fenêtres, l'EWMA et le CUSUM.",
         "caption_en": "The same stream seen by the three detectors. CUSUM reacts first, the windows wait for two full blocks, the EWMA hesitates during the mild noise.",
         "caption_fr": "Le même flux vu par les trois détecteurs. Le CUSUM réagit en premier, les fenêtres attendent deux blocs complets, l'EWMA hésite pendant le bruit léger."},
        {"type": "figure", "src": "/articles/streaming-compare-tradeoff.webp",
         "alt_en": "False alarms per 10,000 clean events against median detection delay, one point per threshold, for each detector.",
         "alt_fr": "Fausses alertes pour 10 000 événements propres en fonction du délai médian de détection, un point par seuil, pour chaque détecteur.",
         "caption_en": "Trade-off between false alarms and detection delay. For the same false-alarm level, CUSUM is almost always the fastest; the window rule cannot go below 100 events.",
         "caption_fr": "Compromis entre fausses alertes et délai de détection. À niveau de fausses alertes égal, le CUSUM est presque toujours le plus rapide ; la règle des fenêtres ne peut pas descendre sous 100 événements."},
        H("6. Limitations", "6. Limites"), 18,
        L(["The detector comparison uses one value of λ for the EWMA and one k for CUSUM, and a calibration of zero false alarm on 20 × 10,000 events, which shows that false alarms are rare at this scale, not that they never happen."],
          ["La comparaison des détecteurs utilise une seule valeur de λ pour l'EWMA et un seul k pour le CUSUM, et une calibration à zéro fausse alerte sur 20 × 10 000 événements, ce qui montre que les fausses alertes sont rares à cette échelle, pas qu'elles n'arrivent jamais."]),
        H("7. Conclusion and motivation", "7. Conclusion et motivation"), 20,
    ],
    ["[1] J. Gama, I. Žliobaitė, A. Bifet, M. Pechenizkiy, A. Bouchachia. A survey on concept drift adaptation. ACM Computing Surveys, 46(4), 2014.",
     "[2] S. Rabanser, S. Günnemann, Z. C. Lipton. Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift. NeurIPS, 2019.",
     "[3] D. Hendrycks, K. Gimpel. A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks. ICLR, 2017.",
     "[4] C. Guo, G. Pleiss, Y. Sun, K. Q. Weinberger. On Calibration of Modern Neural Networks. ICML, 2017.",
     "[5] E. S. Page. Continuous Inspection Schemes. Biometrika, 41(1/2), 1954.",
     "[6] J. Kreps, N. Narkhede, J. Rao. Kafka: a Distributed Messaging System for Log Processing. NetDB Workshop, 2011.",
     "[7] D. Sculley et al. Hidden Technical Debt in Machine Learning Systems. NeurIPS, 2015.",
     "[8] S. W. Roberts. Control Chart Tests Based on Geometric Moving Averages. Technometrics, 1(3), 1959."],
))

# ---------------------------------------------------------------- 2. RobustCLIP-Lite
papers.append(build(
    "robustclip-noise-robustness",
    ("Robustness of a small CLIP-style model to image corruptions: a controlled multi-seed study of noise-aware training",
     "Robustesse d'un petit modèle de type CLIP aux corruptions d'images : étude contrôlée sur plusieurs graines de l'entraînement avec bruit"),
    ("A small image-text model trained from scratch on Flickr8k, evaluated under corruptions, and what training with noise changes under a fair protocol.",
     "Un petit modèle image-texte entraîné de zéro sur Flickr8k, évalué sous corruptions, et ce que change l'entraînement avec bruit selon un protocole équitable."),
    ("Image-text retrieval models are usually evaluated on clean images, while real inputs are often noisy. This report measures how a small CLIP-style dual encoder, trained from scratch on Flickr8k, degrades under Gaussian image noise, and whether noise-aware training improves robustness. A first comparison suggested a large gain, but it was biased by checkpoint selection and by a noise level chosen after looking at test results. Under a corrected protocol, with a fixed budget of 19 epochs, hyperparameters fixed in advance and three seeds, noise-aware training raises image-to-text Recall@10 under strong noise (sigma 0.20) from 3.9 % to 8.9 %, and text-to-image Recall@10 from 6.0 % to 10.2 %, while losing about 0.3 and 1.0 point on clean images. The absolute scores remain low, and the study covers one dataset, one corruption type and three seeds.",
     "Les modèles de recherche image-texte sont en général évalués sur des images propres, alors que les entrées réelles sont souvent bruitées. Ce rapport mesure comment un petit double encodeur de type CLIP, entraîné de zéro sur Flickr8k, se dégrade sous un bruit gaussien appliqué aux images, et si l'entraînement avec bruit améliore sa robustesse. Une première comparaison suggérait un gain important, mais elle était biaisée par le choix des points de sauvegarde et par un niveau de bruit choisi après avoir vu les résultats de test. Avec un protocole corrigé, un budget fixe de 19 époques, des hyperparamètres fixés à l'avance et trois graines, l'entraînement avec bruit fait passer le Recall@10 image vers texte sous fort bruit (sigma 0,20) de 3,9 % à 8,9 %, et le Recall@10 texte vers image de 6,0 % à 10,2 %, pour une perte d'environ 0,3 et 1,0 point sur images propres. Les scores absolus restent faibles, et l'étude porte sur un seul jeu de données, un seul type de corruption et trois graines."),
    ("image-text retrieval, contrastive learning, robustness, image corruptions, data augmentation",
     "recherche image-texte, apprentissage contrastif, robustesse, corruptions d'images, augmentation de données"),
    [
        H("1. Introduction", "1. Introduction"), 1,
        CONTRIB,
        L(["A measurement of how retrieval collapses under several image corruptions for a small model trained from scratch.",
           "A correction of an initially unfair comparison, documented openly.",
           "A multi-seed evaluation of noise-aware training under a protocol fixed in advance."],
          ["Une mesure de l'effondrement de la recherche sous plusieurs corruptions d'images, pour un petit modèle entraîné de zéro.",
           "La correction, documentée ouvertement, d'une comparaison d'abord inéquitable.",
           "Une évaluation sur plusieurs graines de l'entraînement avec bruit, selon un protocole fixé à l'avance."]),
        H("2. Related work", "2. Travaux connexes"),
        P("CLIP learns a joint image-text space with a symmetric contrastive objective on large web data [1], an objective related to InfoNCE [2]. Flickr8k is a standard small benchmark for image description and retrieval [3]. The robustness of vision models to common corruptions such as noise, blur and brightness changes was formalised with ImageNet-C [4], and training with Gaussian noise has been shown to improve robustness to a range of corruptions [5]. This study reproduces these ideas at a very small scale, with a model trained from scratch, to understand them in practice rather than to compete with large models.",
          "CLIP apprend un espace commun image-texte avec un objectif contrastif symétrique sur de grandes données issues du web [1], un objectif proche d'InfoNCE [2]. Flickr8k est un petit jeu de référence pour la description et la recherche d'images [3]. La robustesse des modèles de vision aux corruptions courantes, comme le bruit, le flou ou les changements de luminosité, a été formalisée avec ImageNet-C [4], et il a été montré qu'entraîner avec du bruit gaussien améliore la robustesse à de nombreuses corruptions [5]. Cette étude reproduit ces idées à très petite échelle, avec un modèle entraîné de zéro, pour les comprendre en pratique plutôt que pour rivaliser avec de grands modèles."),
        H("3. Experimental setup", "3. Protocole expérimental"), 3,
        H("4. Results", "4. Résultats"),
        H("4.1 Sensitivity of a clean-trained model", "4.1 Sensibilité d'un modèle entraîné sur images propres"), 5, 6, 7,
        H("4.2 Noise-aware training under a fair protocol", "4.2 Entraînement avec bruit selon un protocole équitable"), 9, 10, 11, 12, 13,
        P("The gain is smaller than the first, biased comparison suggested, and the multi-seed figures are the ones to rely on.",
          "Le gain est plus petit que ne le suggérait la première comparaison, biaisée, et ce sont les chiffres sur plusieurs graines qu'il faut retenir."),
        H("5. Limitations", "5. Limites"), 16,
        H("6. Conclusion and future work", "6. Conclusion et travaux futurs"),
        P("Under a fair protocol, noise-aware training roughly doubles retrieval under strong image noise for this small model, at a small cost on clean images. The next steps are:",
          "Avec un protocole équitable, l'entraînement avec bruit double à peu près la qualité de recherche sous fort bruit pour ce petit modèle, pour un faible coût sur images propres. Les prochaines étapes sont :"),
        18,
    ],
    ["[1] A. Radford et al. Learning Transferable Visual Models From Natural Language Supervision. ICML, 2021.",
     "[2] A. van den Oord, Y. Li, O. Vinyals. Representation Learning with Contrastive Predictive Coding. arXiv:1807.03748, 2018.",
     "[3] M. Hodosh, P. Young, J. Hockenmaier. Framing Image Description as a Ranking Task: Data, Models and Evaluation Metrics. JAIR, 47, 2013.",
     "[4] D. Hendrycks, T. Dietterich. Benchmarking Neural Network Robustness to Common Corruptions and Perturbations. ICLR, 2019.",
     "[5] E. Rusak, L. Schott, R. S. Zimmermann, J. Bitterwolf, O. Bringmann, M. Bethge, W. Brendel. A Simple Way to Make Neural Networks Robust Against Diverse Image Corruptions. ECCV, 2020.",
     "[6] I. Loshchilov, F. Hutter. Decoupled Weight Decay Regularization (AdamW). ICLR, 2019."],
    disclosure=("The multi-seed script that corrected the comparison was written with the help of an AI assistant. The model, the corruptions and the first experiments are the author's own work.",
                "Le script multi-graines qui a corrigé la comparaison a été écrit avec l'aide d'un assistant IA. Le modèle, les corruptions et les premières expériences sont le travail de l'auteur."),
))

# ---------------------------------------------------------------- 3. Whisper
papers.append(build(
    "whisper-under-noise",
    ("Robustness of Whisper-small to additive Gaussian noise on French speech: a pilot study",
     "Robustesse de Whisper-small à un bruit gaussien additif sur de la parole française : étude pilote"),
    ("A small pilot on French speech: stable at light noise, then rare catastrophic decoding failures that make the mean error misleading.",
     "Un petit pilote sur de la parole française : stable sous bruit léger, puis de rares défaillances catastrophiques qui rendent l'erreur moyenne trompeuse."),
    ("Automatic speech recognition is usually evaluated on clean audio, while real recordings are noisy. This pilot study measures how the pretrained Whisper-small model behaves on five French recordings from one speaker when synthetic Gaussian noise is added at signal-to-noise ratios of 20, 10, 5 and 0 dB, with the same scaled noise across levels. Word error rate stays almost unchanged at 20 dB (0.129 to 0.139) and roughly quadruples at 10 dB (0.536). At 5 and 0 dB the mean word error rate explodes (3.34 and 10.10) while the median remains moderate (0.92 and 1.42), revealing rare catastrophic decoding failures, such as repetition, that dominate the average. With five recordings and one speaker, these results are a pilot, not a benchmark.",
     "La reconnaissance automatique de la parole est en général évaluée sur un audio propre, alors que les enregistrements réels sont bruités. Cette étude pilote mesure comment le modèle pré-entraîné Whisper-small se comporte sur cinq enregistrements français d'un seul locuteur quand on ajoute un bruit gaussien synthétique à des rapports signal sur bruit de 20, 10, 5 et 0 dB, avec le même bruit mis à l'échelle d'un niveau à l'autre. Le taux d'erreur sur les mots reste presque inchangé à 20 dB (de 0,129 à 0,139) et est environ multiplié par quatre à 10 dB (0,536). À 5 et 0 dB, le taux moyen explose (3,34 et 10,10) tandis que la médiane reste modérée (0,92 et 1,42), ce qui révèle de rares défaillances catastrophiques du décodage, comme des répétitions, qui dominent la moyenne. Avec cinq enregistrements et un seul locuteur, ces résultats sont un pilote, pas un banc d'essai."),
    ("speech recognition, Whisper, noise robustness, word error rate, French",
     "reconnaissance de la parole, Whisper, robustesse au bruit, taux d'erreur sur les mots, français"),
    [
        H("1. Introduction", "1. Introduction"), 1,
        CONTRIB,
        L(["A reproducible pipeline that adds the same noise at controlled signal-to-noise ratios.",
           "Word and character error rates reported with both mean and median.",
           "The observation that mean error alone hides rare catastrophic failures under severe noise."],
          ["Un pipeline reproductible qui ajoute le même bruit à des rapports signal sur bruit contrôlés.",
           "Des taux d'erreur sur les mots et les caractères donnés en moyenne et en médiane.",
           "Le constat que l'erreur moyenne seule masque de rares défaillances catastrophiques sous bruit sévère."]),
        H("2. Related work", "2. Travaux connexes"),
        P("Whisper is trained on large-scale weakly supervised data and is reported to be robust across conditions [1]. Noise robustness has long been a central topic in speech recognition [2]. Word error rate is the standard metric, with known limits that motivated alternative measures [3]. Recent work has documented hallucinations in Whisper transcriptions, where the model produces text that was never spoken [4], which is consistent with the failures observed here under severe noise.",
          "Whisper est entraîné sur de grandes données faiblement supervisées et présenté comme robuste à des conditions variées [1]. La robustesse au bruit est depuis longtemps un sujet central en reconnaissance de la parole [2]. Le taux d'erreur sur les mots est la mesure standard, avec des limites connues qui ont motivé d'autres mesures [3]. Des travaux récents ont documenté des hallucinations dans les transcriptions de Whisper, où le modèle produit un texte qui n'a jamais été prononcé [4], ce qui est cohérent avec les défaillances observées ici sous bruit sévère."),
        H("3. Experimental setup", "3. Protocole expérimental"), 3,
        H("4. Results", "4. Résultats"), 5, 6, 7, 8, 9,
        H("5. Limitations", "5. Limites"), 11,
        H("6. Conclusion and future work", "6. Conclusion et travaux futurs"),
        P("Under light noise Whisper-small is stable, but under severe noise its average error is driven by rare catastrophic failures, so the median and a per-recording analysis must be reported alongside the mean. The next steps are:",
          "Sous bruit léger, Whisper-small est stable, mais sous bruit sévère son erreur moyenne est dominée par de rares défaillances catastrophiques : il faut donc publier la médiane et une analyse par enregistrement en plus de la moyenne. Les prochaines étapes sont :"),
        15,
        H("7. Motivation", "7. Motivation"), 13,
    ],
    ["[1] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, I. Sutskever. Robust Speech Recognition via Large-Scale Weak Supervision. ICML, 2023.",
     "[2] J. Li, L. Deng, Y. Gong, R. Haeb-Umbach. An Overview of Noise-Robust Automatic Speech Recognition. IEEE/ACM Transactions on Audio, Speech, and Language Processing, 22(4), 2014.",
     "[3] A. C. Morris, V. Maier, P. Green. From WER and RIL to MER and WIL: Improved Evaluation Measures for Connected Speech Recognition. Interspeech, 2004.",
     "[4] A. Koenecke, A. S. G. Choi, K. X. Mei, H. Schellmann, M. Sloane. Careless Whisper: Speech-to-Text Hallucination Harms. ACM FAccT, 2024."],
))

# ---------------------------------------------------------------- 4. 3D CNN
papers.append(build(
    "action-recognition-motion",
    ("Explicit motion cues in a 3D CNN for human action recognition: an error-driven study on KTH",
     "Indices de mouvement explicites dans un CNN 3D pour la reconnaissance d'actions humaines : une étude guidée par l'analyse d'erreurs sur KTH"),
    ("A 3D CNN trained from scratch on three KTH actions, and how adding frame differences, chosen after an error analysis, improves accuracy on unseen people.",
     "Un CNN 3D entraîné de zéro sur trois actions de KTH, et comment l'ajout de différences entre images, choisi après une analyse d'erreurs, améliore la précision sur des personnes jamais vues."),
    ("Small video models trained from scratch can struggle to separate actions that differ mainly in speed. This report trains a small 3D convolutional network on three classes of the KTH dataset (walking, running, boxing), using the official subject split so that test people are never seen in training. An error analysis of the RGB baseline (70.5 % test accuracy) showed that most errors confused walking and running. Adding frame differences as three extra input channels raised test accuracy to 84.7 %, a gain of 14.2 points, while running remained the weakest class (68.8 %). The study uses a simple dataset, three classes and a single training run per model, so the gain has no error bar.",
     "Les petits modèles vidéo entraînés de zéro peuvent avoir du mal à distinguer des actions qui diffèrent surtout par leur vitesse. Ce rapport entraîne un petit réseau convolutif 3D sur trois classes du jeu KTH (marcher, courir, boxer), avec la séparation officielle par sujet, si bien que les personnes du test ne sont jamais vues à l'entraînement. Une analyse des erreurs du modèle de référence RVB (70,5 % de précision en test) a montré que la plupart des erreurs confondaient la marche et la course. Ajouter les différences entre images comme trois canaux d'entrée supplémentaires a porté la précision en test à 84,7 %, soit un gain de 14,2 points, la course restant la classe la plus faible (68,8 %). L'étude utilise un jeu de données simple, trois classes et un seul entraînement par modèle, donc le gain n'a pas de barre d'erreur."),
    ("action recognition, 3D convolutional networks, motion, error analysis, KTH",
     "reconnaissance d'actions, réseaux convolutifs 3D, mouvement, analyse d'erreurs, KTH"),
    [
        H("1. Introduction", "1. Introduction"), 1,
        CONTRIB,
        L(["An evaluation on unseen subjects, using the official KTH split and action segments cut from the sequence annotations.",
           "An error analysis of the RGB baseline that identifies the missing information.",
           "A simple fix, frame differences as extra channels, and its per-class effect."],
          ["Une évaluation sur des sujets jamais vus, avec la séparation officielle de KTH et des segments d'action découpés à partir des annotations des séquences.",
           "Une analyse des erreurs du modèle RVB de référence qui identifie l'information manquante.",
           "Une correction simple, les différences entre images en canaux supplémentaires, et son effet par classe."]),
        H("2. Related work", "2. Travaux connexes"),
        P("3D convolutional networks were introduced for human action recognition by extending convolutions to the time axis [1], and later popularised as generic spatiotemporal feature extractors [2]. Two-stream networks showed that giving the network explicit motion, through optical flow, strongly improves recognition [3]. KTH is a classical benchmark of six human actions filmed against simple backgrounds [4]. Frame differences are a much cheaper motion cue than optical flow, and this study measures what they bring to a small model trained from scratch.",
          "Les réseaux convolutifs 3D ont été introduits pour la reconnaissance d'actions humaines en étendant les convolutions à l'axe du temps [1], puis popularisés comme extracteurs génériques de caractéristiques spatio-temporelles [2]. Les réseaux à deux flux ont montré que donner au réseau un mouvement explicite, par le flot optique, améliore fortement la reconnaissance [3]. KTH est un banc d'essai classique de six actions humaines filmées sur des fonds simples [4]. Les différences entre images sont un indice de mouvement bien moins coûteux que le flot optique, et cette étude mesure ce qu'elles apportent à un petit modèle entraîné de zéro."),
        H("3. Experimental setup", "3. Protocole expérimental"), 3,
        H("4. Results", "4. Résultats"),
        H("4.1 Error analysis of the RGB baseline", "4.1 Analyse des erreurs du modèle RVB"), 5,
        H("4.2 Adding explicit motion", "4.2 Ajout d'un mouvement explicite"), 7, 8, 9, 10, 11, 12, 13,
        H("5. Limitations", "5. Limites"), 15,
        H("6. Conclusion and future work", "6. Conclusion et travaux futurs"), 17,
        P("The next steps are:", "Les prochaines étapes sont :"), 19,
    ],
    ["[1] S. Ji, W. Xu, M. Yang, K. Yu. 3D Convolutional Neural Networks for Human Action Recognition. IEEE TPAMI, 35(1), 2013.",
     "[2] D. Tran, L. Bourdev, R. Fergus, L. Torresani, M. Paluri. Learning Spatiotemporal Features with 3D Convolutional Networks. ICCV, 2015.",
     "[3] K. Simonyan, A. Zisserman. Two-Stream Convolutional Networks for Action Recognition in Videos. NeurIPS, 2014.",
     "[4] C. Schuldt, I. Laptev, B. Caputo. Recognizing Human Actions: a Local SVM Approach. ICPR, 2004."],
))

# ---------------------------------------------------------------- 5. dubbing
papers.append(build(
    "dubbing-duration-fitting",
    ("Duration fitting in automatic dubbing: five strategies compared in three pilot studies",
     "L'ajustement de durée en doublage automatique : cinq stratégies comparées dans trois études pilotes"),
    ("Three small pilots on a Japanese to French dubbing pipeline, and one result about fragile hard limits.",
     "Trois petits pilotes sur un pipeline de doublage japonais vers français, et un résultat sur la fragilité des limites strictes."),
    ("In automatic dubbing, each translated line must fit the time slot of the original line. This report studies the fitting step of a Japanese to French pipeline in three pilots. On one scene of 16 lines, 13 lines overran their slot by more than 200 ms, with a fixed offset rather than a speaking-rate problem. On 20 sentences with slots shortened to 90 %, 75 % and 60 %, rewriting the line with a small language model and then speeding it up slightly fitted 90 % to 100 % of the lines, at the cost of a text similarity of about 0.5 chrF. A hard speed-up limit proved fragile: a 10 ms difference flipped a decision. A last pilot measured transcription under noise on synthetic speech. All three studies use small, synthetic samples and no human listening test.",
     "En doublage automatique, chaque réplique traduite doit tenir dans le créneau de la réplique d'origine. Ce rapport étudie l'étape d'ajustement d'un pipeline japonais vers français dans trois pilotes. Sur une scène de 16 répliques, 13 dépassaient leur créneau de plus de 200 ms, avec un décalage fixe plutôt qu'un problème de débit. Sur 20 phrases dont les créneaux ont été raccourcis à 90 %, 75 % et 60 %, réécrire la réplique avec un petit modèle de langue puis l'accélérer légèrement a fait tenir 90 % à 100 % des répliques, au prix d'une similarité de texte d'environ 0,5 en chrF. Une limite stricte d'accélération s'est révélée fragile : une différence de 10 ms a inversé une décision. Un dernier pilote a mesuré la transcription sous bruit sur de la parole synthétique. Les trois études utilisent de petits échantillons synthétiques et aucun test d'écoute humain."),
    ("automatic dubbing, speech synthesis, isochrony, machine translation, speech recognition",
     "doublage automatique, synthèse vocale, isochronie, traduction automatique, reconnaissance de la parole"),
    [
        H("1. Introduction", "1. Introduction"), 1,
        H("2. Related work", "2. Travaux connexes"),
        P("Automatic dubbing extends speech-to-speech translation with timing constraints, so that the dubbed speech matches the original [1]. Isometric machine translation controls the length of the translation to ease this fitting [2]. chrF is a character n-gram measure of surface similarity between texts [3], and Whisper is used for the transcription step [4]. This report does not propose a new method: it measures, on small pilots, how simple fitting strategies trade timing against text fidelity.",
          "Le doublage automatique prolonge la traduction de parole à parole avec des contraintes de durée, pour que la parole doublée corresponde à l'originale [1]. La traduction automatique isométrique contrôle la longueur de la traduction pour faciliter cet ajustement [2]. chrF est une mesure de similarité de surface entre textes fondée sur les n-grammes de caractères [3], et Whisper sert à l'étape de transcription [4]. Ce rapport ne propose pas de nouvelle méthode : il mesure, sur de petits pilotes, comment des stratégies simples d'ajustement arbitrent entre la durée et la fidélité du texte."),
        H("3. Pilot 1: size of the timing problem", "3. Pilote 1 : ampleur du problème de durée"), 4, 5,
        H("4. Pilot 2: five fitting strategies", "4. Pilote 2 : cinq stratégies d'ajustement"), 7, 8, 9, 10, 11,
        H("5. Pilot 3: speech recognition under noise", "5. Pilote 3 : reconnaissance de la parole sous bruit"), 13, 14,
        H("6. Limitations", "6. Limites"), 16,
        H("7. Conclusion and future work", "7. Conclusion et travaux futurs"),
        P("Rewriting plus a small speed-up is the most effective strategy in these pilots, but it changes about half of the text, and hard thresholds make the pipeline fragile. The next steps are:",
          "Réécrire puis accélérer légèrement est la stratégie la plus efficace dans ces pilotes, mais elle change environ la moitié du texte, et les seuils stricts rendent le pipeline fragile. Les prochaines étapes sont :"),
        18,
    ],
    ["[1] M. Federico, R. Enyedi, R. Barra-Chicote, R. Giri, U. Isik, A. Krishnaswamy, H. Sawaf. From Speech-to-Speech Translation to Automatic Dubbing. IWSLT, 2020.",
     "[2] S. M. Lakew, Y. Virkar, P. Mathur, M. Federico. Isometric MT: Neural Machine Translation for Automatic Dubbing. ICASSP, 2022.",
     "[3] M. Popović. chrF: Character n-gram F-score for Automatic MT Evaluation. WMT, 2015.",
     "[4] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, I. Sutskever. Robust Speech Recognition via Large-Scale Weak Supervision. ICML, 2023."],
    disclosure=(orig["dubbing-duration-fitting"]["blocks"][2]["text_en"], orig["dubbing-duration-fitting"]["blocks"][2]["text_fr"]),
))

# sanity: every original measurement block is still present somewhere
for p in papers:
    o = orig[p["slug"]]
    kept = {json.dumps(b, sort_keys=True) for b in p["blocks"]}
    for i, b in enumerate(o["blocks"]):
        if b["type"] in ("table", "figure", "callout"):
            core = {k: v for k, v in b.items() if not k.startswith("caption")}
            assert any(all(nb.get(k) == v for k, v in core.items()) for nb in p["blocks"]), (p["slug"], i)

order = [p["slug"] for p in papers]
assert sorted(order) == sorted(orig), "slug set changed"
out = [next(p for p in papers if p["slug"] == s) for s in [a["slug"] for a in json.load(open(SRC, encoding="utf8"))]]
json.dump(out, open(DST, "w", encoding="utf8"), ensure_ascii=False, indent=2)
for p in out:
    print(p["slug"], len(p["blocks"]), "blocks,", p["reading_minutes"], "min")
