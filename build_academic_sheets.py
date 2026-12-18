import base64
from html import escape
from pathlib import Path
import re
import subprocess
import sys
import tempfile


OUT = Path(__file__).parent
ROOT = OUT.parent
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

REPORT_STYLE_FILES = {
    "fiche-hardening-linux",
    "fiche-migration-debian",
    "fiche-inventaire-serveur",
    "fiche-deploiement-postes",
    "fiche-support-reseau",
    "fiche-sauvegarde",
}

REPORT_DIAGRAMS = {
    "fiche-hardening-linux": [
        ("État initial", "Services nécessaires"),
        ("Mesures validées", "Accès et exposition"),
        ("Contrôles", "Tests ciblés"),
        ("Traçabilité", "Validation du tuteur"),
    ],
    "fiche-migration-debian": [
        ("Serveur existant", "Inventaire des services"),
        ("Protection", "Sauvegarde restaurable"),
        ("Environnement de test", "Compatibilité"),
        ("Recette", "Bascule ou retour"),
    ],
    "fiche-inventaire-serveur": [
        ("Serveur autorisé", "Périmètre limité"),
        ("Relevé en lecture seule", "Système et interfaces"),
        ("Vérification", "Informations à confirmer"),
        ("Fiche technique", "Date et révision"),
    ],
    "fiche-deploiement-postes": [
        ("Besoin utilisateur", "Profil et matériel"),
        ("Préparation", "Windows 11"),
        ("Environnement", "Domaine et logiciels"),
        ("Recette", "Remise documentée"),
    ],
    "fiche-support-reseau": [
        ("Signalement", "Symptôme et impact"),
        ("Ticket GLPI", "Éléments tracés"),
        ("Diagnostic", "Poste vers réseau"),
        ("Résolution", "Ou escalade"),
    ],
    "fiche-sauvegarde": [
        ("Données", "Périmètre validé"),
        ("Automatisation", "Tâche planifiée"),
        ("Destination", "NAS et journal"),
        ("Restauration", "Test en zone dédiée"),
    ],
}

REPORT_ARCH_TABLES = {
    "fiche-hardening-linux": [
        ("Système", "Serveur Linux de l'Académie; version et rôle précis à confirmer."),
        ("Périmètre", "Accès administratifs et services nécessaires à l'activité."),
        ("Contrainte", "Préserver la disponibilité; toute modification doit être autorisée."),
        ("Statut des preuves", "Stage déclaré réalisé; détails techniques à compléter depuis les notes."),
    ],
    "fiche-migration-debian": [
        ("Source", "Scénario Debian ancien, non présenté comme une migration réellement effectuée."),
        ("Dépendances", "Services, paquets et données à inventorier avant de choisir une cible."),
        ("Protection", "Sauvegarde et restauration de test avant toute bascule."),
        ("Décision", "Étude de cas pédagogique; version cible et résultats restent à établir."),
    ],
    "fiche-inventaire-serveur": [
        ("Périmètre", "Informations techniques utiles à l'administration, sans secret ni donnée personnelle."),
        ("Collecte", "Relevé en lecture seule sur un système autorisé."),
        ("Contrôle", "Chaque donnée est vérifiée ou indiquée comme inconnue."),
        ("Livrable", "Modèle de fiche daté et révisable; aucun inventaire réel n'est revendiqué."),
    ],
    "fiche-deploiement-postes": [
        ("Poste", "Préparation Windows 11 selon la procédure de l'organisation."),
        ("Identité", "Intégration Active Directory et profil utilisateur décrits dans le portfolio."),
        ("Logiciels", "Installation des seuls logiciels autorisés et nécessaires au rôle."),
        ("Limites", "Modèles, versions, dates et résultats réels ne sont pas fournis."),
    ],
    "fiche-support-reseau": [
        ("Périmètre", "Réseau local, commutateurs, routeur, Wi-Fi et support utilisateurs."),
        ("Traçabilité", "Ticket GLPI complété avec symptôme, impact, tests et suite donnée."),
        ("Diagnostic", "Contrôles progressifs sans changement non autorisé."),
        ("Limites", "Adresses, volumes de tickets et délais réels ne sont pas publiés."),
    ],
    "fiche-sauvegarde": [
        ("Source", "Données critiques définies avec le responsable métier."),
        ("Traitement", "Tâche PowerShell planifiée et journalisée selon le portfolio."),
        ("Destination", "NAS; chemins, rétention et droits réels restent confidentiels ou à confirmer."),
        ("Preuve attendue", "Restauration d'un échantillon et contrôle de son intégrité."),
    ],
}

REPORT_PHOTOS = {
    "fiche-hardening-linux": "Baie_informatique.jpeg",
    "fiche-migration-debian": "Stage_Maorc_1.jpeg",
    "fiche-inventaire-serveur": "Serveur.jpeg",
}

REPORT_DECISIONS = {
    "fiche-hardening-linux": [
        ("Autorisation", "Qui valide la fenêtre de changement et le périmètre du serveur ?"),
        ("État de référence", "Quels services et accès sont nécessaires avant toute réduction d'exposition ?"),
        ("Retour arrière", "Quel mécanisme permet de rétablir l'accès si un contrôle échoue ?"),
    ],
    "fiche-migration-debian": [
        ("Inventaire", "Quelles dépendances applicatives et données doivent être compatibles avec la cible ?"),
        ("Sauvegarde", "Une restauration de test est-elle possible avant de retenir la stratégie ?"),
        ("Go / no-go", "Quels tests et quelle validation autorisent la bascule ?"),
    ],
    "fiche-inventaire-serveur": [
        ("Périmètre", "Quelles informations sont réellement utiles à la maintenance ?"),
        ("Collecte", "Quel accès autorisé permet de relever les données sans modifier le système ?"),
        ("Diffusion", "Où stocker la fiche et qui est habilité à la consulter ?"),
    ],
    "fiche-deploiement-postes": [
        ("Profil", "Quelles applications et quels droits correspondent au rôle de l'utilisateur ?"),
        ("Standard", "Quelle procédure d'image, de domaine et de stratégies est approuvée ?"),
        ("Recette", "Quels tests l'utilisateur ou le support valide avant la remise ?"),
    ],
    "fiche-support-reseau": [
        ("Priorité", "Combien de personnes et quels services sont affectés ?"),
        ("Diagnostic", "Quels contrôles permettent de localiser la panne sans changement prématuré ?"),
        ("Escalade", "Quelles observations aideront l'équipe suivante à poursuivre le traitement ?"),
    ],
    "fiche-sauvegarde": [
        ("Criticité", "Quelles données, fréquence et durée de conservation sont validées par le métier ?"),
        ("Accès", "Quel compte et quels droits limités sont nécessaires sur la source et le NAS ?"),
        ("Restauration", "Quel échantillon et quel critère prouvent qu'une sauvegarde est exploitable ?"),
    ],
}

REPORT_TEST_PLANS = {
    "fiche-hardening-linux": [
        ("Accès", "Contrôler les accès autorisés selon la procédure.", "Accès prévu toujours possible; aucun accès non validé.", "Checklist expurgée."),
        ("Services", "Comparer les services actifs à la liste validée.", "Les services nécessaires restent disponibles.", "Relevé sans données sensibles."),
        ("Configuration", "Vérifier la syntaxe et les paramètres modifiés.", "Pas d'erreur de configuration.", "Compte rendu de contrôle."),
        ("Continuité", "Faire valider les fonctions attendues par le responsable.", "Service attendu opérationnel.", "Validation du tuteur."),
    ],
    "fiche-migration-debian": [
        ("Inventaire", "Comparer services, paquets et dépendances au périmètre.", "Aucun élément critique non documenté.", "Matrice de compatibilité."),
        ("Restauration", "Restaurer une sauvegarde dans un environnement isolé.", "Données attendues récupérables.", "Procès-verbal de test."),
        ("Services", "Exécuter les tests fonctionnels convenus sur la cible.", "Critères d'acceptation atteints.", "Plan et résultats de tests."),
        ("Bascule", "Vérifier les conditions go/no-go et le retour arrière.", "Décision documentée avant production.", "Checklist signée."),
    ],
    "fiche-inventaire-serveur": [
        ("Complétude", "Comparer les champs utiles au modèle convenu.", "Aucun champ requis manquant sans justification.", "Fiche d'inventaire."),
        ("Exactitude", "Vérifier les éléments auprès d'une source autorisée.", "Donnée confirmée ou marquée à confirmer.", "Référence de vérification."),
        ("Confidentialité", "Relire la fiche avant partage.", "Aucun secret ni donnée personnelle.", "Version expurgée."),
        ("Mise à jour", "Vérifier date et responsable de révision.", "Fiche maintenable et datée.", "Historique de version."),
    ],
    "fiche-deploiement-postes": [
        ("Système", "Contrôler version et état général de Windows.", "Configuration conforme au standard validé.", "Checklist de préparation."),
        ("Domaine", "Vérifier l'appartenance au domaine et les stratégies attendues.", "Poste reconnu et règles appliquées.", "Capture expurgée."),
        ("Applications", "Tester l'ouverture des logiciels autorisés.", "Applications nécessaires disponibles.", "Fiche de recette."),
        ("Utilisateur", "Valider profil, périphériques et accès utiles.", "Poste utilisable sans privilège excessif.", "Validation de remise."),
    ],
    "fiche-support-reseau": [
        ("Impact", "Comparer le symptôme entre postes et services touchés.", "Périmètre et priorité qualifiés.", "Ticket GLPI anonymisé."),
        ("Connectivité", "Tester par étapes selon les consignes internes.", "Résultat de chaque contrôle consigné.", "Arbre de diagnostic."),
        ("Résolution", "Tester le service concerné avec l'utilisateur.", "Retour au service confirmé ou escalade créée.", "Mise à jour du ticket."),
        ("Clôture", "Relire la solution, l'impact et les suites.", "Ticket complet, sans secret ni donnée inutile.", "Exemple expurgé."),
    ],
    "fiche-sauvegarde": [
        ("Exécution", "Consulter l'état de la tâche et le code de sortie.", "Résultat interprété; échec signalé.", "Journal expurgé."),
        ("Présence", "Contrôler un fichier attendu sur la destination.", "Copie présente à la date prévue.", "Relevé de contrôle."),
        ("Intégrité", "Comparer un échantillon selon la procédure retenue.", "Contenu restauré cohérent.", "Compte rendu de test."),
        ("Restauration", "Restaurer en zone de test, jamais par écrasement direct.", "Fichier exploitable et procédure documentée.", "Preuve de restauration."),
    ],
}

REPORT_BTS_SKILLS = {
    "fiche-hardening-linux": [
        ("Gérer le patrimoine informatique", "Recenser les services et maîtriser l'évolution d'un système."),
        ("Mettre en place et vérifier les habilitations", "Contrôler les accès dans le périmètre autorisé."),
        ("Vérifier la continuité d'un service", "Tester la disponibilité des fonctions attendues."),
    ],
    "fiche-migration-debian": [
        ("Travailler en mode projet", "Planifier inventaire, tests, décision et retour arrière."),
        ("Gérer des sauvegardes", "Prévoir une restauration vérifiée avant migration."),
        ("Déployer un service", "Préparer une bascule et ses critères d'acceptation dans l'étude de cas."),
    ],
    "fiche-inventaire-serveur": [
        ("Recenser les ressources numériques", "Documenter un équipement et ses éléments utiles."),
        ("Exploiter des référentiels", "Structurer une fiche selon des champs cohérents."),
        ("Organiser son développement professionnel", "Produire une documentation vérifiable et révisable."),
    ],
    "fiche-deploiement-postes": [
        ("Mettre à disposition un service informatique", "Préparer un poste et accompagner sa remise."),
        ("Gérer le patrimoine informatique", "Suivre l'équipement et sa configuration standard."),
        ("Gérer les habilitations", "Associer les droits au profil utilisateur attendu."),
    ],
    "fiche-support-reseau": [
        ("Répondre aux incidents et demandes", "Qualifier, suivre et traiter une sollicitation."),
        ("Traiter les demandes réseau et système", "Appliquer un diagnostic par étapes et escalader si nécessaire."),
        ("Travailler en mode projet", "Conserver une trace exploitable et rendre compte."),
    ],
    "fiche-sauvegarde": [
        ("Gérer des sauvegardes", "Automatiser, contrôler et documenter une copie."),
        ("Vérifier la continuité d'un service", "Démontrer une restauration dans un environnement de test."),
        ("Travailler en mode projet", "Définir un périmètre, des critères et un suivi."),
    ],
}

REPORT_ISSUES = {
    "fiche-hardening-linux": [
        ("Accès interrompu après changement", "Ne pas multiplier les modifications; utiliser la procédure de retour arrière validée."),
        ("Service requis indisponible", "Comparer l'état observé aux services nécessaires et faire valider la correction."),
        ("Écart inattendu", "Suspendre l'action et prévenir le responsable; aucun incident précis n'est revendiqué."),
    ],
    "fiche-migration-debian": [
        ("Paquet ou service incompatible", "Rechercher la dépendance, reproduire en test et adapter le plan avant bascule."),
        ("Sauvegarde inutilisable", "Bloquer la migration jusqu'à une restauration de test concluante."),
        ("Critère de recette non atteint", "Reporter la bascule ou appliquer le retour arrière préparé."),
    ],
    "fiche-inventaire-serveur": [
        ("Information non vérifiable", "La marquer « à confirmer » plutôt que la déduire."),
        ("Donnée sensible repérée", "Ne pas l'inclure dans la version publique; appliquer les règles internes."),
        ("Fiche périmée", "Indiquer la date du relevé et le responsable de la prochaine révision."),
    ],
    "fiche-deploiement-postes": [
        ("Poste non intégré au domaine", "Vérifier la connectivité et le compte autorisé avant de recommencer."),
        ("Stratégie ou logiciel absent", "Contrôler l'affectation prévue et remonter l'écart au support compétent."),
        ("Droits trop élevés", "Revenir au profil autorisé et faire valider les accès avant remise."),
    ],
    "fiche-support-reseau": [
        ("Un seul poste est touché", "Comparer sa configuration à un poste fonctionnel, sans modifier à l'aveugle."),
        ("Plusieurs utilisateurs sont touchés", "Élargir le périmètre du ticket et transmettre les observations au niveau compétent."),
        ("Service non rétabli", "Conserver les tests réalisés, informer l'utilisateur et escalader le ticket."),
    ],
    "fiche-sauvegarde": [
        ("Tâche en échec", "Lire le code de sortie et le journal; ne pas annoncer une sauvegarde réussie."),
        ("Copie présente mais restauration invalide", "Suspendre la validation et revoir le processus de restauration."),
        ("Accès NAS refusé", "Vérifier les droits du compte de service sans inscrire de secret dans le script."),
    ],
}

missions = [
    {
        "file": "fiche-hardening-linux",
        "status": "MISSION DÉCLARÉE RÉALISÉE",
        "structure": "Académie · Maroc",
        "context": "Stage d'un mois effectué en 2025 à l'Académie au Maroc. La mission confirmée par l'étudiante porte sur le durcissement d'un serveur.",
        "title": "Durcissement d'un serveur Linux",
        "problem": "Comment réduire les risques liés à un serveur utilisé dans un environnement institutionnel, sans interrompre les services nécessaires ni appliquer de changements non maîtrisés ?",
        "objective": "Réduire la surface d'exposition et renforcer les accès au serveur, tout en préservant la disponibilité des services autorisés.",
        "scope": "Démarche centrée sur l'observation, la configuration système, l'administration des accès et la vérification. Les paramètres précis réellement modifiés restent à compléter selon les notes de stage.",
        "steps": [
            ("Cadrer", "Identifier le rôle du serveur, les services indispensables, les responsables et la fenêtre d'intervention."),
            ("Observer", "Relever l'état initial et les services actifs. Distinguer les éléments nécessaires de ceux qui doivent être étudiés avant toute action."),
            ("Réduire l'exposition", "Appliquer uniquement les mesures autorisées : limitation des accès administratifs, désactivation contrôlée des composants inutiles et filtrage conforme au besoin."),
            ("Vérifier", "Contrôler la configuration et tester les services attendus avec le responsable; conserver une trace des changements et du retour arrière."),
        ],
        "flow": ["Cadrage du besoin", "État initial", "Durcissement contrôlé", "Contrôles et traçabilité"],
        "code": """# Exemples de contrôles Linux en lecture / validation
systemctl --type=service --state=running
sudo ss -tulpn
sudo sshd -t
# Exemples illustratifs : ne prouvent pas qu'ils ont été exécutés.""",
        "solution": "La réponse technique consiste à renforcer le serveur par étapes, à partir d'un état initial documenté et d'une liste de services attendus. Toute modification d'accès ou de filtrage doit être validée par le responsable et accompagnée d'un moyen de retour arrière.",
        "checks": [
            ("Accès", "La configuration SSH est syntaxiquement valide; les accès autorisés restent fonctionnels."),
            ("Services", "Les services nécessaires répondent après intervention; aucun service métier requis n'est arrêté."),
            ("Traçabilité", "Les changements et vérifications sont consignés dans une fiche d'intervention."),
        ],
        "evidence": "À joindre si disponibles : notes de stage, configuration expurgée, liste des vérifications et validation du tuteur. Ne pas publier d'adresse IP, de compte, de clé ni de donnée interne.",
        "limits": "Les commandes présentées sont des exemples pédagogiques de vérification. Elles ne constituent pas une preuve d'exécution ni la liste des opérations réellement réalisées.",
        "references": "Documentation Debian; pages de manuel OpenSSH (sshd_config(5)); procédure d'administration et charte informatique de l'établissement.",
    },
    {
        "file": "fiche-migration-debian",
        "status": "ÉTUDE DE CAS PÉDAGOGIQUE — NON RÉALISÉE EN STAGE",
        "structure": "Étude de cas · contexte Académie, Maroc",
        "context": "Scénario complémentaire proposé pour expliquer une migration. Cette étude de cas n'est pas présentée comme une intervention effectuée à l'Académie.",
        "title": "Préparer une migration Debian",
        "problem": "Comment faire évoluer un serveur Debian Squeeze ancien vers un système maintenu, en protégeant les données et en maîtrisant les risques de compatibilité et d'interruption ?",
        "objective": "Élaborer un plan de migration vérifiable, avec inventaire, sauvegarde, environnement de test, critères d'acceptation et stratégie de retour arrière.",
        "scope": "Le scénario prend Debian 13 Trixie comme cible d'étude. Le choix réel de version et le parcours de migration doivent être confirmés selon le matériel, les applications et les notes de version officielles.",
        "steps": [
            ("Inventorier", "Documenter le matériel, les paquets, les services, les dépendances, les données et les responsables applicatifs."),
            ("Choisir la stratégie", "Comparer une migration progressive documentée à une réinstallation contrôlée sur une version supportée; ne pas supposer qu'un saut direct est sûr."),
            ("Protéger et tester", "Établir une sauvegarde restaurable, préparer une plateforme de test et vérifier les applications et formats de données."),
            ("Basculer et valider", "Planifier la fenêtre, exécuter le plan validé, contrôler les services et conserver une procédure de retour arrière."),
        ],
        "flow": ["Inventaire", "Sauvegarde restaurable", "Test et compatibilité", "Bascule contrôlée"],
        "code": """# Exemples de relevés préalables en lecture seule
cat /etc/debian_version
df -h
dpkg --get-selections > paquets-installes.txt
# Ne pas lancer une mise à niveau en production sans plan validé.""",
        "solution": "La solution retenue dans l'étude est une migration planifiée et testée, plutôt qu'une mise à niveau improvisée. Le choix entre mises à niveau successives documentées et installation neuve dépend des contraintes applicatives et doit être validé avant la production.",
        "checks": [
            ("Sauvegarde", "Une restauration de test est démontrée avant la fenêtre de migration."),
            ("Compatibilité", "Les services, dépendances et données sont testés dans un environnement de validation."),
            ("Acceptation", "Le responsable métier valide les fonctions prioritaires après la bascule."),
        ],
        "evidence": "Livrables attendus pour ce cas d'étude : inventaire, plan de migration, plan de tests, procédure de retour arrière. Aucun de ces éléments n'est revendiqué comme réalisé en stage.",
        "limits": "Debian Squeeze est très ancien. Une migration directe vers une version récente ne doit pas être présumée supportée; consulter les notes de version et tester chaque chemin retenu.",
        "references": "Notes de version officielles Debian, notamment celles de Bookworm; documentation Debian sur les mises à niveau; procédure de sauvegarde de l'organisation.",
    },
    {
        "file": "fiche-inventaire-serveur",
        "status": "ÉTUDE DE CAS PÉDAGOGIQUE — NON RÉALISÉE EN STAGE",
        "structure": "Étude de cas · contexte Académie, Maroc",
        "context": "Scénario complémentaire simple, proposé comme étude de cas. Il s'agit d'une démarche de documentation, sans changement de configuration.",
        "title": "Inventaire et documentation d'un serveur",
        "problem": "Comment faciliter le suivi d'un serveur lorsque les informations utiles aux interventions (système, interfaces et services) ne sont pas regroupées dans une fiche claire ?",
        "objective": "Créer une fiche d'inventaire concise, datée et maintenable, en ne collectant que les informations nécessaires à l'administration.",
        "scope": "Relevé documentaire en lecture seule : identité technique, système, interfaces et services pertinents. Les secrets, données personnelles et configurations sensibles sont exclus de la fiche publique.",
        "steps": [
            ("Définir les champs", "Choisir les informations utiles avec le responsable : identifiant interne, rôle, système, date de relevé et propriétaire fonctionnel."),
            ("Collecter avec autorisation", "Consulter la console ou des commandes en lecture seule; éviter les changements pendant l'inventaire."),
            ("Vérifier", "Comparer les informations avec le responsable et signaler les éléments inconnus au lieu de les deviner."),
            ("Documenter", "Ranger la fiche dans l'espace autorisé, limiter les accès et prévoir une date de révision."),
        ],
        "flow": ["Périmètre autorisé", "Relevé en lecture seule", "Vérification", "Fiche datée et protégée"],
        "code": """# Exemples Linux en lecture seule (à adapter)
hostnamectl
ip -br addr
systemctl --type=service --state=running --no-pager
# Masquer les informations sensibles avant tout partage.""",
        "solution": "Une fiche structurée indique l'identifiant de l'équipement, son rôle, le système, la date de vérification et les services importants. Les informations sont confirmées, classées et mises à jour selon une responsabilité définie.",
        "checks": [
            ("Exactitude", "Chaque champ est vérifié ou marqué « à confirmer »; aucune donnée n'est inventée."),
            ("Confidentialité", "Les identifiants, secrets, adresses sensibles et données personnelles ne sont pas diffusés."),
            ("Maintenabilité", "La fiche indique une date et un responsable de mise à jour."),
        ],
        "evidence": "Exemple de structure : Identifiant interne | Rôle | Système | Date de vérification | Référent. Dans cette étude de cas, il s'agit d'un modèle de livrable, pas d'un inventaire réalisé au Maroc.",
        "limits": "Les commandes sont illustratives et ne doivent être utilisées que sur un système autorisé. Une adresse réseau ou une liste de services peut être une information interne.",
        "references": "Procédure d'inventaire et de gestion de configuration de l'organisation; règles internes de classification et de partage des informations.",
    },
    {
        "file": "fiche-civique-inventaire",
        "status": "ACTION DE SERVICE CIVIQUE DÉCLARÉE RÉALISÉE",
        "structure": "Établissement scolaire · service civique",
        "context": "Établissement scolaire · recensement des ordinateurs mis à disposition. Cette fiche décrit l'inventaire du parc disponible pour les usages de l'établissement.",
        "title": "Inventaire des ordinateurs disponibles",
        "problem": "Comment connaître les ordinateurs disponibles et leur état afin d'orienter leur utilisation et de faciliter leur suivi, sans mélanger inventaire matériel et données nominatives des élèves ?",
        "objective": "Recenser les équipements dans un tableau cohérent, identifier leur état de disponibilité et permettre aux personnes autorisées de mettre le relevé à jour.",
        "scope": "Inventaire matériel des PC mis à disposition. Les numéros de série ou identifiants sont à conserver dans l'outil interne autorisé, pas dans une publication publique.",
        "steps": [
            ("Définir le périmètre", "Avec le référent, préciser les salles et équipements concernés ainsi que les champs autorisés."),
            ("Repérer chaque poste", "Attribuer ou relever un identifiant interne; relever modèle et emplacement selon la procédure."),
            ("Constater l'état", "Noter disponible, en service ou à vérifier, sans attribuer de cause non diagnostiquée."),
            ("Consolider", "Éliminer les doublons, faire valider le relevé et indiquer la date et la personne chargée des mises à jour."),
        ],
        "flow": ["Périmètre validé", "Repérage des PC", "État constaté", "Tableau contrôlé"],
        "code": """Exemple de colonnes (sans noms d'élèves) :
reference_interne | modele | salle | etat | date_verification
PC-001            | ...    | ...   | ...  | AAAA-MM-JJ""",
        "solution": "L'inventaire est organisé autour d'une référence d'équipement stable et de champs factuels. Les postes à vérifier sont distingués des postes déclarés disponibles afin d'éviter une disponibilité supposée.",
        "checks": [
            ("Couverture", "Chaque poste du périmètre est soit recensé, soit signalé comme non vérifié."),
            ("Qualité", "Les doublons et champs vides sont examinés avec le référent."),
            ("Protection", "Le tableau est stocké et partagé uniquement selon les règles de l'établissement."),
        ],
        "evidence": "Éléments à joindre si disponibles : modèle vierge d'inventaire, date de relevé, validation du référent. Ne pas joindre de numéros de série ou d'informations internes à un portfolio public.",
        "limits": "L'inventaire matériel ne remplace ni le diagnostic technique ni un outil de gestion de parc. Un statut doit refléter une observation ou une confirmation, pas une supposition.",
        "references": "Procédure de gestion du parc de l'établissement; charte informatique; principes de minimisation et de protection des données de la CNIL.",
    },
    {
        "file": "fiche-civique-supervision",
        "status": "ACTION DE SERVICE CIVIQUE DÉCLARÉE RÉALISÉE",
        "structure": "Établissement scolaire · service civique",
        "context": "Établissement scolaire · installation d'un logiciel permettant au personnel autorisé de visualiser l'utilisation des ordinateurs mis à disposition.",
        "title": "Installation d'un outil de supervision des PC",
        "problem": "Comment aider l'encadrement à repérer un usage d'un poste sans lien avec le travail demandé (par exemple, un élève qui joue), tout en respectant les règles de l'établissement et la vie privée ?",
        "objective": "Installer l'outil demandé et présenter son usage dans un cadre défini, proportionné, transparent et limité aux personnes autorisées.",
        "scope": "L'étudiante indique avoir installé un logiciel de supervision. Le nom du logiciel, les réglages exacts et les modalités d'information ne sont pas précisés et ne sont donc pas inventés dans cette fiche.",
        "steps": [
            ("Valider le cadre", "Confirmer l'autorisation, le responsable, les postes concernés, la finalité pédagogique et les règles locales avant l'installation."),
            ("Installer", "Utiliser le paquet et la procédure approuvés; vérifier la compatibilité et les droits nécessaires."),
            ("Tester de façon encadrée", "Vérifier le fonctionnement sur un poste de test ou selon la consigne du référent, sans consulter de contenu privé inutile."),
            ("Transmettre les consignes", "Expliquer qui peut utiliser l'outil, pour quelle finalité et comment demander de l'aide; signaler tout accès anormal."),
        ],
        "flow": ["Autorisation et finalité", "Installation validée", "Test limité", "Usage encadré et transparent"],
        "code": "",
        "solution": "La solution comprend l'installation technique et un cadre d'usage. La supervision doit rester proportionnée à l'objectif éducatif, limitée dans le temps et l'accès, et conforme à la charte ainsi qu'aux consignes de l'établissement.",
        "checks": [
            ("Fonctionnement", "Le logiciel est installé sur les postes prévus et le référent confirme le fonctionnement attendu."),
            ("Accès", "Seules les personnes autorisées disposent des droits nécessaires."),
            ("Proportionnalité", "Les postes, périodes et informations consultés correspondent à la finalité communiquée."),
        ],
        "evidence": "Traces possibles : consigne d'installation, validation du référent, procédure d'utilisation. Ne pas publier de captures d'écran d'élèves, de noms, de messages ou d'historique de navigation.",
        "limits": "La présente fiche ne nomme pas le logiciel et ne suppose pas de collecte cachée. Toute surveillance doit respecter le droit applicable, la charte informatique et les règles de protection des données.",
        "references": "Charte informatique et règles de l'établissement; recommandations de la CNIL sur la proportionnalité, l'information des personnes et la protection des données.",
    },
    {
        "file": "fiche-civique-phishing",
        "status": "ACTION DE SENSIBILISATION DÉCLARÉE RÉALISÉE",
        "structure": "Établissement scolaire · service civique",
        "context": "Service civique en établissement scolaire · sensibilisation après réception par un CPE d'un courriel se faisant passer pour une enseignante et demandant de l'argent pour des soins.",
        "title": "Sensibilisation au hameçonnage",
        "problem": "Comment aider le personnel à reconnaître une demande inhabituelle qui joue sur l'urgence et l'émotion, puis à la vérifier sans exposer l'établissement à un paiement frauduleux ou à un lien malveillant ?",
        "objective": "Transmettre des réflexes simples de vérification, de non-interaction avec le message suspect et de signalement selon la procédure interne.",
        "scope": "Le courriel décrit est traité comme une tentative de phishing présumée. Aucun clic, paiement, infection ou rançongiciel n'est affirmé faute d'information confirmée.",
        "steps": [
            ("Prendre du recul", "Repérer une demande inhabituelle, urgente ou émotionnelle et éviter de répondre dans la précipitation."),
            ("Vérifier séparément", "Contacter la personne supposée par un canal connu et indépendant; ne pas utiliser les coordonnées du message suspect."),
            ("Signaler", "Transmettre le courriel au référent ou selon la procédure de l'établissement; éviter de le transférer à d'autres personnes."),
            ("Sensibiliser", "Rappeler les bons réflexes et préciser quoi faire en cas de clic, de pièce jointe ouverte ou de paiement."),
        ],
        "flow": ["Message inattendu", "Pause et vérification indépendante", "Signalement interne", "Sensibilisation et suivi"],
        "code": "",
        "solution": "La réponse combine vérification hors bande, signalement interne et sensibilisation. Une demande d'argent ne doit pas être exécutée sur la seule base du courriel; l'identité de l'expéditeur doit être confirmée auprès d'une source fiable.",
        "checks": [
            ("Réflexes", "Le personnel sait ne pas cliquer, répondre ni payer avant vérification."),
            ("Signalement", "Le canal interne de transmission du courriel suspect est connu."),
            ("Incident", "En cas d'interaction avec le message, le référent informatique est prévenu rapidement."),
        ],
        "evidence": "Traces possibles : support de sensibilisation anonymisé, date de l'action et consignes diffusées. Ne pas joindre le message d'origine, son adresse, le nom de la personne ni des données médicales.",
        "limits": "Le scénario ne permet pas de conclure à une infection par rançongiciel. Le diagnostic d'incident appartient au référent compétent; cette fiche décrit les réflexes de prévention.",
        "references": "Cybermalveillance.gouv.fr, conseils de prévention contre le hameçonnage; procédure de signalement et de réponse aux incidents de l'établissement.",
    },
    {
        "file": "fiche-deploiement-postes",
        "status": "MISSION D'ALTERNANCE — DESCRIPTION DU PORTFOLIO",
        "structure": "I&B Paris · alternance",
        "context": "Le portfolio présente une activité de préparation de postes Windows 11, leur intégration à Active Directory, l'installation des logiciels métier et le paramétrage des profils.",
        "title": "Préparation et déploiement d'un poste Windows",
        "problem": "Comment remettre à un utilisateur un poste cohérent, sécurisé et adapté à son rôle, tout en limitant les oublis de configuration et les demandes de support après livraison ?",
        "objective": "Structurer la préparation du poste, l'intégration au domaine, l'installation des logiciels autorisés, l'application des règles et la vérification avec l'utilisateur.",
        "scope": "Le périmètre reprend la description figurant dans le portfolio. Les modèles matériels, versions d'images, GPO et logiciels exacts doivent être renseignés uniquement s'ils ont été utilisés.",
        "steps": [
            ("Recueillir le besoin", "Identifier le profil utilisateur, les applications requises, les droits nécessaires et les contraintes de sécurité."),
            ("Préparer le poste", "Contrôler le matériel, installer ou réinitialiser Windows 11 selon la procédure autorisée et appliquer les mises à jour prévues."),
            ("Intégrer l'environnement", "Rattacher le poste au domaine Active Directory, appliquer les stratégies de groupe et installer les applications validées."),
            ("Recetter et remettre", "Tester la connexion, les applications, les périphériques et les droits; remettre le poste et documenter les écarts."),
        ],
        "flow": ["Besoin utilisateur", "Préparation Windows 11", "Domaine et logiciels", "Tests et remise"],
        "code": """# Exemples PowerShell de vérification (lecture seule)
Get-ComputerInfo | Select-Object WindowsProductName, OsVersion
Get-CimInstance Win32_ComputerSystem |
  Select-Object Name, PartOfDomain, Domain
gpresult /r
# Exemples illustratifs, à exécuter selon les consignes IT.""",
        "solution": "Une procédure de déploiement reproductible vérifie chaque étape avant remise : configuration système, domaine, logiciels, politiques appliquées, profil et droits. Les droits doivent suivre le moindre privilège et le profil réellement nécessaire.",
        "checks": [
            ("Domaine", "Le poste est membre du domaine attendu et reçoit les stratégies prévues."),
            ("Applications", "Les logiciels autorisés se lancent avec le profil de test prévu."),
            ("Accès", "L'utilisateur dispose des droits utiles sans privilèges supplémentaires."),
            ("Remise", "Le numéro d'inventaire et les éventuelles réserves sont consignés selon la procédure."),
        ],
        "evidence": "Preuves possibles : checklist vierge, capture expurgée de l'état du domaine, fiche de recette et retour utilisateur. Aucun identifiant, nom d'utilisateur ou nom de domaine interne ne doit apparaître dans le portfolio public.",
        "limits": "Le dossier reprend les activités indiquées dans le portfolio; les résultats mesurés et la liste précise des configurations restent à compléter avec les preuves disponibles et le tuteur.",
        "references": "Documentation Microsoft Windows 11 et Active Directory; procédure de déploiement et politique de gestion des comptes de l'organisation.",
    },
    {
        "file": "fiche-support-reseau",
        "status": "MISSION D'ALTERNANCE — DESCRIPTION DU PORTFOLIO",
        "structure": "I&B Paris · alternance",
        "context": "Le portfolio décrit le suivi du réseau local (commutateurs, routeur, points d'accès Wi-Fi) et le support utilisateurs avec suivi des tickets GLPI.",
        "title": "Diagnostic réseau et support utilisateurs",
        "problem": "Comment qualifier et résoudre une interruption de service réseau sans multiplier les changements non maîtrisés, tout en informant l'utilisateur et en conservant une trace exploitable ?",
        "objective": "Suivre une démarche de diagnostic structurée, traiter les incidents de premier niveau, escalader au bon interlocuteur et clôturer le ticket après validation.",
        "scope": "Le périmètre reprend la description du portfolio : réseau local, Wi-Fi et support N1/N2. Les topologies, adresses et configurations propres à l'entreprise ne sont pas reproduites.",
        "steps": [
            ("Qualifier", "Recueillir le symptôme, l'heure, le poste concerné, les services touchés et le nombre d'utilisateurs affectés."),
            ("Tracer", "Créer ou compléter le ticket GLPI avec une description factuelle, la priorité définie par la procédure et les tests déjà effectués."),
            ("Diagnostiquer", "Procéder du poste vers le réseau : lien, configuration IP, passerelle, DNS, puis équipement ou service; ne pas modifier la configuration sans autorisation."),
            ("Résoudre ou escalader", "Appliquer une correction autorisée ou transmettre le ticket avec les observations, puis confirmer le rétablissement avec l'utilisateur."),
        ],
        "flow": ["Signalement", "Ticket GLPI", "Diagnostic par couches", "Résolution / escalade"],
        "code": """# Exemples Windows de diagnostic (lecture seule)
ipconfig /all
ping <passerelle_autorisee>
nslookup <nom_de_service>
Test-NetConnection <hote_autorise> -Port <port>
# Remplacer les paramètres par ceux autorisés par l'entreprise.""",
        "solution": "Le traitement associe le support technique à la traçabilité : observations datées, tests non intrusifs, hypothèse vérifiée, action autorisée et confirmation de retour au service. Les problèmes dépassant le périmètre N1/N2 sont escaladés.",
        "checks": [
            ("Qualification", "Le ticket identifie le symptôme et le périmètre sans inclure de secret."),
            ("Diagnostic", "Les tests sont ordonnés et leurs résultats sont consignés."),
            ("Rétablissement", "Le service attendu est validé avec l'utilisateur ou le responsable."),
            ("Clôture", "Le ticket indique la résolution ou le motif d'escalade et les suites à donner."),
        ],
        "evidence": "Preuves possibles : exemple de ticket anonymisé, arbre de diagnostic générique et procédure de support. Ne pas publier d'adresse IP, de nom d'hôte ni de ticket réel contenant des données personnelles.",
        "limits": "Aucun temps de résolution ni taux de disponibilité n'est inventé. Les mesures et niveaux de service sont à renseigner à partir des données autorisées de l'organisation.",
        "references": "Procédure de gestion des incidents de l'organisation; documentation GLPI; documentation Microsoft des commandes réseau utilisées.",
    },
    {
        "file": "fiche-sauvegarde",
        "status": "MISSION D'ALTERNANCE — DESCRIPTION DU PORTFOLIO",
        "structure": "I&B Paris · alternance",
        "context": "Le portfolio décrit la conception d'une sauvegarde automatisée : identification des données critiques, tâches PowerShell planifiées, copie incrémentielle sur NAS et procédure de restauration.",
        "title": "Automatisation et contrôle des sauvegardes",
        "problem": "Comment protéger les données importantes contre une suppression ou une panne et vérifier qu'une sauvegarde est réellement restaurable, sans exposer le NAS ni confondre copie et sauvegarde exploitable ?",
        "objective": "Définir un périmètre et une fréquence avec le responsable, automatiser une copie contrôlée, tracer les exécutions et décrire un test de restauration.",
        "scope": "Le périmètre reprend les éléments du portfolio (PowerShell, planificateur Windows, NAS). Les chemins réels, la rétention, les horaires et les données de l'entreprise ne sont pas publiés.",
        "steps": [
            ("Définir le besoin", "Identifier les données, propriétaires, priorité, fréquence et délai de reprise attendus."),
            ("Concevoir", "Choisir la destination NAS, les droits de service, la rétention, le chiffrement si requis et la stratégie contre l'effacement accidentel."),
            ("Automatiser et journaliser", "Planifier la tâche, contrôler le code de sortie, enregistrer les journaux et faire remonter les échecs."),
            ("Tester la restauration", "Restaurer un échantillon dans un emplacement de test, vérifier son intégrité et documenter la procédure."),
        ],
        "flow": ["Données et objectifs", "Planification PowerShell", "Copie NAS et journal", "Test de restauration"],
        "code": """# Exemple illustratif : copie sans miroir destructif
$source = "<dossier_source_autorise>"
$destination = "<partage_NAS_autorise>"
robocopy $source $destination /E /Z /R:2 /W:5 `
  /LOG:"<chemin_journal>"
if ($LASTEXITCODE -ge 8) { throw "Échec de copie à analyser" }
# À adapter, tester et valider avant tout usage réel.""",
        "solution": "La solution ne se limite pas à lancer une tâche planifiée. Elle associe inventaire des données, droits minimaux, destination adaptée, journal exploitable, contrôle des échecs et exercice de restauration documenté.",
        "checks": [
            ("Exécution", "La tâche s'exécute sous un compte dédié et son résultat est journalisé."),
            ("Données", "Un échantillon attendu existe dans la destination avec une date cohérente."),
            ("Restauration", "Un fichier est restauré en zone de test et comparé à la source."),
            ("Sécurité", "Les identifiants ne sont pas stockés en clair et l'accès au NAS est limité."),
        ],
        "evidence": "Preuves possibles : script expurgé, configuration anonymisée de la tâche, extrait de journal sans chemin interne et compte rendu d'un test de restauration autorisé.",
        "limits": "La commande est un exemple pédagogique, pas le script réellement utilisé. Elle ne définit ni la rétention ni la protection contre un rançongiciel; ces paramètres doivent être convenus avec l'organisation.",
        "references": "Procédure de sauvegarde et de restauration de l'organisation; documentation Microsoft PowerShell et Robocopy; recommandations de l'ANSSI sur les sauvegardes.",
    },
    {
        "file": "fiche-stage-java-cyber",
        "status": "STAGE D'UN MOIS — EXPÉRIENCE DÉCLARÉE",
        "structure": "Organisme d'accueil à préciser · stage d'un mois",
        "context": "Stage d'un mois consacré à Java dans un contexte orienté cybersécurité. L'organisme d'accueil, le sujet de projet et les livrables précis ne sont pas indiqués dans le portfolio.",
        "title": "Découverte de Java dans un contexte cybersécurité",
        "problem": "Comment mobiliser les bases de Java pour comprendre le traitement des entrées, la validation des données et les risques de sécurité associés à un programme ?",
        "objective": "Présenter une démarche d'apprentissage et d'analyse sécurisée en Java, sans attribuer au stage une application ou une fonctionnalité qui n'a pas été confirmée.",
        "scope": "Le dossier décrit le thème du stage (Java et cybersécurité). Les exemples de code sont pédagogiques; ils ne sont pas présentés comme un livrable réalisé pendant le stage.",
        "steps": [
            ("Comprendre le besoin", "Identifier le sujet, les entrées, les sorties et les contraintes communiquées par l'encadrant."),
            ("Modéliser", "Décomposer le traitement en étapes simples et repérer les données qui doivent être validées."),
            ("Implémenter en Java", "Écrire une solution lisible, séparer les responsabilités et traiter les erreurs sans divulguer d'informations sensibles."),
            ("Tester et expliquer", "Tester les cas normaux et limites, corriger les défauts observés et documenter les choix."),
        ],
        "flow": ["Besoin et données", "Modèle du traitement", "Code Java contrôlé", "Tests et explication"],
        "code": """// Exemple pédagogique de validation d'une entrée
String identifiant = scanner.nextLine();
boolean valide = identifiant.matches("[A-Za-z0-9_-]{1,20}");
if (!valide) {
    System.out.println("Format invalide");
}
// Exemple illustratif, pas un livrable de stage confirmé.""",
        "solution": "L'approche consiste à intégrer la validation au plus près de l'entrée, définir des cas de test et éviter de faire confiance à une donnée utilisateur. Le code doit rester compréhensible et être adapté au sujet réellement donné par l'encadrant.",
        "checks": [
            ("Cas nominal", "Une entrée conforme suit le chemin prévu."),
            ("Cas limites", "Entrée vide, longueur excessive et caractères inattendus sont testés."),
            ("Erreurs", "Un refus est contrôlé et ne révèle ni chemin interne ni secret."),
            ("Lisibilité", "Les règles de validation et les limites sont documentées."),
        ],
        "evidence": "Pour compléter avec des éléments réels : sujet ou consigne de stage, notions Java étudiées, exercices effectivement réalisés et retour de l'encadrant. Ne pas ajouter de projet supposé.",
        "limits": "Le portfolio ne précise ni organisme d'accueil, ni dépôt de code, ni projet livré. Ces informations restent à compléter avant toute présentation comme réalisation personnelle.",
        "references": "Documentation officielle Java (Oracle/OpenJDK); principes OWASP de validation des entrées, à adapter au sujet et au niveau du stage.",
    },
    {
        "file": "fiche-pare-feu-vpn",
        "status": "ÉTUDE DE CAS PÉDAGOGIQUE — NON CONFIRMÉE",
        "structure": "Étude de cas réseau · aucune réalisation confirmée",
        "context": "Ancienne fiche de pare-feu et VPN conservée dans le dossier. Aucune réalisation de cette mission n'a été confirmée; cette version la traite comme scénario pédagogique non exécuté.",
        "title": "Étude de cas — filtrage réseau et VPN",
        "problem": "Comment limiter les flux réseau aux besoins autorisés et proposer un accès distant contrôlé, sans ouvrir de ports ou de comptes au-delà du nécessaire ?",
        "objective": "Construire un schéma logique de filtrage et définir les contrôles de validation avant toute mise en œuvre dans un environnement autorisé.",
        "scope": "Étude conceptuelle uniquement. Aucune règle réelle, adresse, clé VPN ou configuration de l'Académie n'est fournie ni revendiquée.",
        "steps": [
            ("Recueillir les flux", "Lister les sources, destinations, protocoles et besoins métier à faire valider par le responsable."),
            ("Définir le moindre privilège", "Prévoir une politique de refus par défaut et n'autoriser que les flux nécessaires et documentés."),
            ("Concevoir l'accès distant", "Définir l'identité, l'authentification, les profils d'accès et le périmètre du tunnel VPN."),
            ("Tester et surveiller", "Préparer des tests positifs et négatifs, une journalisation utile et un plan de retour arrière."),
        ],
        "flow": ["Besoin métier", "Matrice de flux", "Règles et accès VPN", "Tests et revue"],
        "code": """Exemple de matrice (à valider, aucun flux réel) :
source | destination | service | décision | justification
poste  | service      | HTTPS   | autoriser| besoin validé
autre  | autre        | tous    | refuser  | aucun besoin établi""",
        "solution": "La réponse est d'abord documentaire : établir une matrice de flux validée, concevoir des règles minimales, définir les identités VPN et tester les refus comme les autorisations dans un environnement de laboratoire.",
        "checks": [
            ("Justification", "Chaque flux autorisé est associé à un besoin et à un responsable."),
            ("Accès distant", "Les identités et profils sont individuels et révocables."),
            ("Tests", "Les flux attendus fonctionnent et les flux non autorisés restent bloqués."),
            ("Retour arrière", "La procédure de restauration de la configuration est définie avant l'essai."),
        ],
        "evidence": "Livrables pédagogiques : schéma logique anonymisé, matrice de flux et plan de tests. Ne pas publier de configuration, d'adresse ou de secret.",
        "limits": "Scénario non confirmé et non exécuté. Une règle de pare-feu ou une configuration VPN ne doit pas être appliquée à un réseau réel sans mandat, revue et plan de retour arrière.",
        "references": "Documentation officielle du pare-feu et du VPN retenus dans un éventuel laboratoire; politique de sécurité et procédure de changement de l'organisation.",
    },
]


def items(values):
    return "".join(f"<li>{escape(value)}</li>" for value in values)


def steps(values):
    return "".join(
        f'<li><strong>{escape(title)}</strong><span>{escape(detail)}</span></li>'
        for title, detail in values
    )


def flow(values):
    blocks = []
    for index, value in enumerate(values, 1):
        blocks.append(
            f'<div class="flow-step"><span>Étape {index:02d}</span><strong>{escape(value)}</strong></div>'
        )
    return '<div class="flow">' + '<b class="arrow">→</b>'.join(blocks) + "</div>"


def code_block(source):
    if not source:
        return (
            '<div class="note"><strong>Schéma de processus retenu :</strong> '
            "cette mission repose sur une démarche et des validations; aucune ligne de commande n'est nécessaire "
            "ou attribuée à l'étudiante.</div>"
        )
    return (
        '<div class="code-heading">Exemple pédagogique — à adapter et non présenté comme une trace d’exécution</div>'
        f'<pre>{escape(source)}</pre>'
    )


def page_footer(number, doc):
    return (
        f'<footer><span>Portfolio BTS SIO SISR · INSTA CFA de Paris</span>'
        f'<span>{escape(doc["title"])} · Page {number}/4</span></footer>'
    )


MISSION_DETAILS = {
    "fiche-hardening-linux": {
        "bilan": "Mission déclarée réalisée au cours du stage. Les mesures précises et les résultats chiffrés ne sont pas fournis; ils doivent être complétés à partir des notes ou de la validation du tuteur.",
        "skills": "Administration Linux · réduction de la surface d'exposition · gestion des accès · validation · traçabilité.",
        "questions": ["Quel était le rôle du serveur et quels services devaient rester disponibles ?", "Quelles mesures ont réellement été appliquées et comment leur validation a-t-elle été tracée ?", "Quel retour arrière était prévu en cas d'incident ?"],
    },
    "fiche-migration-debian": {
        "bilan": "Étude de cas pédagogique non réalisée en stage. Le résultat est un plan argumenté et testable, pas une migration effectuée sur un serveur de l'Académie.",
        "skills": "Inventaire · gestion des dépendances · sauvegarde/restauration · tests · gestion de changement.",
        "questions": ["Pourquoi un saut direct de version doit-il être vérifié ?", "Comment prouver qu'une sauvegarde est restaurable ?", "Quels critères autorisent ou bloquent la bascule ?"],
    },
    "fiche-inventaire-serveur": {
        "bilan": "Étude de cas pédagogique non réalisée en stage. Le livrable proposé est un modèle d'inventaire expurgé et révisable, sans collecte réelle revendiquée.",
        "skills": "Collecte d'informations techniques · documentation · gestion de configuration · confidentialité.",
        "questions": ["Quels champs sont réellement nécessaires à la maintenance ?", "Comment signaler une information non vérifiée ?", "Pourquoi un inventaire technique doit-il être protégé ?"],
    },
    "fiche-civique-inventaire": {
        "bilan": "Action déclarée réalisée. Le nombre de postes, leur état détaillé et les gains de temps ne sont pas connus et ne sont pas inventés; les preuves doivent rester anonymisées.",
        "skills": "Gestion de parc · inventaire matériel · contrôle de cohérence · organisation · protection des données.",
        "questions": ["Comment les postes ont-ils été identifiés ?", "Comment les doublons ou les postes indisponibles ont-ils été traités ?", "Où le relevé peut-il être stocké et consulté ?"],
    },
    "fiche-civique-supervision": {
        "bilan": "Installation d'un outil déclarée réalisée. Le nom du logiciel, son périmètre et les réglages réellement mis en place ne sont pas indiqués; ils ne sont pas supposés dans ce dossier.",
        "skills": "Installation logicielle · assistance numérique · contrôle d'accès · proportionnalité · sensibilisation.",
        "questions": ["Qui autorise l'utilisation de l'outil et dans quel but ?", "Comment éviter une surveillance excessive ?", "Quelles consignes sont données aux utilisateurs et au personnel ?"],
    },
    "fiche-civique-phishing": {
        "bilan": "Action de sensibilisation déclarée réalisée à partir d'un message frauduleux reçu par un CPE. Aucune infection par rançongiciel ni interaction avec le message n'est affirmée.",
        "skills": "Prévention du phishing · communication · vérification d'identité · signalement · confidentialité.",
        "questions": ["Quels indices rendaient la demande inhabituelle ?", "Pourquoi vérifier par un canal indépendant ?", "Quelle conduite tenir si une personne a cliqué ou transmis des données ?"],
    },
    "fiche-deploiement-postes": {
        "bilan": "Mission décrite dans la rubrique Alternance du portfolio. Les modèles, dates et volumes ne sont pas indiqués; les critères de recette ci-dessus sont à confronter à la procédure et aux traces réelles.",
        "skills": "Windows 11 · Active Directory · stratégie de groupe · profils utilisateurs · support et recette.",
        "questions": ["Comment le profil et les droits sont-ils définis ?", "Quels contrôles confirment l'intégration au domaine ?", "Comment distinguer une configuration standard d'une demande particulière ?"],
    },
    "fiche-support-reseau": {
        "bilan": "Mission décrite dans la rubrique Alternance du portfolio. Aucun volume de tickets ni délai de résolution n'est avancé sans données vérifiables.",
        "skills": "Diagnostic réseau · support N1/N2 · GLPI · communication utilisateur · escalade.",
        "questions": ["Comment qualifier l'impact d'un incident ?", "Pourquoi tester du poste vers le réseau par étapes ?", "Quelles informations rendent une escalade utile ?"],
    },
    "fiche-sauvegarde": {
        "bilan": "Mission décrite dans la rubrique Alternance du portfolio. Les chemins, fréquences et durées de rétention réels doivent être validés avec l'entreprise; le code ci-dessus est uniquement illustratif.",
        "skills": "PowerShell · planification · NAS · journalisation · stratégie de restauration et continuité.",
        "questions": ["Quelle différence entre une copie et une sauvegarde testée ?", "Comment détecter un échec de tâche ?", "Quel test prouve qu'une restauration est exploitable ?"],
    },
    "fiche-stage-java-cyber": {
        "bilan": "Stage d'un mois déclaré. Le sujet précis, l'organisme et les livrables ne sont pas fournis; le code Java de cette fiche illustre un principe et n'est pas attribué au stage.",
        "skills": "Java · algorithmique · validation des entrées · tests · documentation · sensibilisation à la sécurité.",
        "questions": ["Quelles notions Java ont été étudiées pendant le stage ?", "Quels cas limites faut-il tester pour une entrée ?", "Comment séparer un exemple pédagogique d'un livrable réel ?"],
    },
    "fiche-pare-feu-vpn": {
        "bilan": "Étude de cas non confirmée et non exécutée. Elle est conservée comme scénario pédagogique; aucune configuration réelle n'est attribuée à l'Académie.",
        "skills": "Réseau · matrice de flux · contrôle d'accès · tests positifs et négatifs · gestion de changement.",
        "questions": ["Comment justifier chaque flux autorisé ?", "Comment tester le refus de flux interdits ?", "Pourquoi prévoir un retour arrière avant un changement réseau ?"],
    },
}


def report_header(doc, page_number):
    return (
        '<header class="report-header">'
        '<div class="brand">INSTA CFA DE PARIS · BTS SIO SISR'
        '<small>Rita Rabia · Dossier de mission</small></div>'
        f'<div class="header-right">{escape(doc["status"])}'
        f'<small>Page {page_number}/4</small></div>'
        '</header>'
    )


def report_diagram(doc):
    labels = REPORT_DIAGRAMS[doc["file"]]
    parts = [
        '<svg class="schema" viewBox="0 0 1000 190" role="img" '
        f'aria-label="Schéma de principe : {escape(doc["title"])}" '
        'xmlns="http://www.w3.org/2000/svg">'
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" refY="3" '
        'orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="#4472C4"/></marker></defs>'
    ]
    for index, (heading, detail) in enumerate(labels):
        x = 8 + index * 248
        parts.append(
            f'<rect x="{x}" y="24" width="214" height="132" rx="5" '
            'fill="#EAF2F8" stroke="#1F4E79" stroke-width="3"/>'
        )
        parts.append(
            f'<text x="{x + 107}" y="62" text-anchor="middle" '
            'font-family="Arial" font-size="21" font-weight="700" fill="#17365D">'
            f'{escape(heading)}</text>'
        )
        parts.append(
            f'<text x="{x + 107}" y="101" text-anchor="middle" '
            'font-family="Arial" font-size="16" fill="#334155">'
            f'{escape(detail)}</text>'
        )
        if index < len(labels) - 1:
            parts.append(
                f'<line x1="{x + 216}" y1="90" x2="{x + 242}" y2="90" '
                'stroke="#4472C4" stroke-width="4" marker-end="url(#arrow)"/>'
            )
    parts.append('</svg>')
    return ''.join(parts)


def report_table(rows, headers=("Élément", "Analyse / contrôle"), compact=False):
    header = ''.join(f'<th>{escape(value)}</th>' for value in headers)
    body = ''.join(
        '<tr>' + ''.join(
            f'<td>{"<strong>" + escape(value) + "</strong>" if index == 0 else escape(value)}</td>'
            for index, value in enumerate(row)
        ) + '</tr>'
        for row in rows
    )
    table_class = "report-table compact" if compact else "report-table"
    return f'<table class="{table_class}"><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table>'


def report_steps(values):
    return ''.join(
        f'<li><span class="step-number">{index:02d}</span><div>'
        f'<strong>{escape(title)}</strong><p>{escape(detail)}</p></div></li>'
        for index, (title, detail) in enumerate(values, 1)
    )


def render_report_style_mission(doc):
    details = MISSION_DETAILS[doc["file"]]
    diagram = report_diagram(doc)
    architecture = report_table(REPORT_ARCH_TABLES[doc["file"]])
    decisions = report_table(
        REPORT_DECISIONS[doc["file"]],
        ("Décision à prendre", "Question à documenter avec le responsable"),
    )
    steps_html = report_steps(doc["steps"])
    test_plan = report_table(
        REPORT_TEST_PLANS[doc["file"]],
        ("Contrôle", "Méthode", "Résultat attendu", "Trace possible"),
        compact=True,
    )
    issues = report_table(REPORT_ISSUES[doc["file"]], ("Difficulté possible", "Réponse méthodique"))
    skills = report_table(
        REPORT_BTS_SKILLS[doc["file"]],
        ("Compétence BTS SIO SISR", "Lien avec la mission"),
    )

    image_html = ""
    photo_name = REPORT_PHOTOS.get(doc["file"])
    if photo_name:
        image_path = ROOT / "images" / photo_name
        if not image_path.is_file():
            raise FileNotFoundError(f"Image de contexte introuvable : {image_path}")
        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        image_caption = (
            "Image de contexte du stage; elle ne constitue pas une preuve de l’étude de cas."
            if "NON RÉALISÉE" in doc["status"]
            else "Image de contexte du stage; elle ne prouve pas une modification de configuration."
        )
        image_html = (
            '<figure class="context-photo">'
            f'<img src="data:image/jpeg;base64,{encoded}" alt="Photographie de contexte du stage">'
            f'<figcaption>Figure 2 — {image_caption}</figcaption>'
            '</figure>'
        )
    figure_layout = 'style="grid-template-columns:1fr 40mm"' if image_html else 'style="grid-template-columns:1fr"'
    diagram_caption = (
        "Schéma de principe de la démarche; ce dessin n'est pas une capture de la configuration de la structure."
    )
    code = (
        f'<div class="code-label">Exemple pédagogique — non présenté comme une trace d’exécution</div>'
        f'<pre>{escape(doc["code"])}</pre>'
        if doc["code"]
        else '<div class="note">Aucune commande n’est nécessaire pour illustrer cette mission. '
        'La démarche et ses contrôles sont présentés sous forme de schéma et de critères de validation.</div>'
    )
    status_note = (
        "Cette fiche distingue les éléments déclarés, les propositions pédagogiques et les informations à confirmer. "
        "Aucun résultat chiffré ni incident non documenté n’est ajouté."
    )
    questions = items(details["questions"])

    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>{escape(doc["title"])} · Compte rendu de mission</title>
<style>
@page {{ size:A4; margin:0; }}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; padding:0; color:#252525; font:9.4pt/1.38 Arial,Helvetica,sans-serif; }}
.page {{ position:relative; width:210mm; height:297mm; padding:14mm 16mm 17mm; page-break-after:always; break-after:page; overflow:hidden; background:#fff; }}
.page:last-child {{ page-break-after:auto; break-after:auto; }}
.report-header {{ display:flex; justify-content:space-between; align-items:flex-start; border-bottom:2px solid #1F4E79; padding-bottom:3mm; color:#17365D; font-size:9pt; font-weight:700; }}
.report-header small {{ display:block; margin-top:1mm; color:#6B7280; font-size:7.5pt; font-weight:400; }}
.header-right {{ max-width:76mm; text-align:right; font-size:7.5pt; }}
.eyebrow {{ margin-top:4mm; color:#4472C4; font-weight:700; font-size:8pt; letter-spacing:.08em; text-transform:uppercase; }}
h1 {{ margin:2mm 0 2mm; color:#17365D; font-size:21pt; line-height:1.15; }}
h2 {{ margin:3mm 0 2mm; color:#1F4E79; font-size:11pt; }}
h3 {{ margin:0 0 1.5mm; color:#17365D; font-size:9.5pt; }}
p {{ margin:0 0 2mm; }}
.lead {{ color:#4B5563; font-size:10pt; margin-bottom:3mm; }}
.columns {{ display:grid; grid-template-columns:1fr 1fr; gap:3mm; margin:3mm 0; }}
.panel {{ padding:3mm; border:1px solid #C7D6E5; background:#F7FAFC; }}
.panel h2 {{ margin-top:0; }}
.problem {{ border-left:3px solid #1F4E79; }}
.facts {{ background:#EAF2F8; padding:3mm; border-left:3px solid #4472C4; margin:3mm 0; }}
.figure-row {{ display:grid; grid-template-columns:1fr {('40mm' if image_html else '1fr')}; gap:4mm; align-items:center; margin-top:3mm; }}
.diagram-figure,.context-photo {{ margin:0; }}
.schema {{ width:100%; height:auto; display:block; max-height:58mm; }}
.context-photo img {{ width:100%; height:45mm; object-fit:cover; border:1px solid #C7D6E5; }}
figcaption {{ margin-top:1mm; color:#737373; font-size:7.3pt; font-style:italic; }}
.report-table {{ width:100%; border-collapse:collapse; margin:2mm 0 3mm; font-size:8.1pt; }}
.report-table.compact {{ font-size:7.3pt; }}
.report-table th {{ background:#1F4E79; color:white; text-align:left; font-weight:700; }}
.report-table th,.report-table td {{ border:1px solid #B8C9D9; padding:2mm; vertical-align:top; }}
.report-table tbody tr:nth-child(even) {{ background:#F3F6F9; }}
.steps {{ list-style:none; margin:2mm 0 0; padding:0; }}
.steps li {{ display:flex; gap:3mm; margin:0 0 3mm; padding:2mm; border-bottom:1px solid #D6E0E9; break-inside:avoid; }}
.step-number {{ display:flex; flex:0 0 8mm; height:8mm; align-items:center; justify-content:center; background:#1F4E79; color:white; font-weight:700; }}
.steps strong {{ color:#17365D; }}
.steps p {{ margin:1mm 0 0; }}
.code-label {{ margin:3mm 0 1mm; color:#555; font-size:7.5pt; font-style:italic; }}
pre {{ margin:0 0 3mm; padding:3mm; border-left:3px solid #4472C4; background:#F1F4F7; color:#202A35; font:7.6pt/1.35 Consolas,monospace; white-space:pre-wrap; }}
.small-note {{ color:#5F6368; font-size:7.8pt; font-style:italic; }}
.closing {{ padding:3mm; background:#EAF2F8; border-left:3px solid #1F4E79; }}
.questions {{ margin:1mm 0 2mm 5mm; padding:0; }}
.questions li {{ margin-bottom:1mm; }}
.refs {{ margin-top:2mm; color:#555; font-size:7.5pt; }}
footer {{ position:absolute; bottom:7mm; left:16mm; right:16mm; display:flex; justify-content:space-between; border-top:1px solid #B8C9D9; padding-top:1.5mm; color:#737373; font-size:7pt; }}
</style></head><body>
<section class="page">
{report_header(doc, 1)}
<div class="eyebrow">Compte rendu de mission · Présentation</div>
<h1>{escape(doc["title"])}</h1>
<p class="lead">{escape(doc["objective"])}</p>
<div class="columns">
 <div class="panel"><h2>1. Contexte</h2><p>{escape(doc["context"])}</p></div>
 <div class="panel problem"><h2>2. Problématique</h2><p>{escape(doc["problem"])}</p></div>
</div>
<div class="columns">
 <div class="panel"><h2>Objectif opérationnel</h2><p>{escape(doc["objective"])}</p></div>
 <div class="panel"><h2>Périmètre et précautions</h2><p>{escape(doc["scope"])}</p></div>
</div>
<div class="facts"><strong>Statut et méthode :</strong> {escape(doc["status"])}. {status_note}</div>
<div class="figure-row" {figure_layout}>
 <figure class="diagram-figure">{diagram}<figcaption>Figure 1 — {diagram_caption}</figcaption></figure>
 {image_html}
</div>
<footer><span>BTS SIO SISR · INSTA CFA de Paris</span><span>{escape(doc["title"])} · 1/4</span></footer>
</section>
<section class="page">
{report_header(doc, 2)}
<div class="eyebrow">1 · Analyse et conception</div>
<h1>Éléments techniques et démarche</h1>
<p class="lead">Les paramètres propres à l’organisation ne sont repris que s’ils sont connus et autorisés.</p>
<h2>1.1 Tableau de cadrage</h2>
{architecture}
<h2>1.2 Décisions et informations à confirmer</h2>
{decisions}
<h2>1.3 Étapes de résolution</h2>
<ol class="steps">{steps_html}</ol>
<div class="closing"><strong>Résultat attendu :</strong> une intervention maîtrisée, documentée et validée selon le périmètre défini. Les éléments manquants doivent être confirmés auprès du tuteur.</div>
<footer><span>Compte rendu structuré · démarche et périmètre</span><span>{escape(doc["title"])} · 2/4</span></footer>
</section>
<section class="page">
{report_header(doc, 3)}
<div class="eyebrow">2 · Réalisation et vérification</div>
<h1>Solution technique et contrôles</h1>
<div class="panel"><h2>Solution / approche retenue</h2><p>{escape(doc["solution"])}</p></div>
<h2>2.1 Exemple technique ou livrable</h2>
{code}
<h2>2.2 Plan de tests et critères d’acceptation</h2>
{test_plan}
<p class="small-note">Plan proposé : les résultats doivent être observés et consignés dans un environnement autorisé; aucune exécution n’est affirmée ici.</p>
<footer><span>Exemples et critères · validation avant conclusion</span><span>{escape(doc["title"])} · 3/4</span></footer>
</section>
<section class="page">
{report_header(doc, 4)}
<div class="eyebrow">3 · Résolution, bilan et recul</div>
<h1>Difficultés, bilan et compétences</h1>
<h2>3.1 Difficultés possibles et réponses</h2>
{issues}
<p class="small-note">Cas de figure proposés pour expliquer la méthode; ils ne sont pas rapportés comme incidents réellement rencontrés.</p>
<div class="closing"><h2>Conclusion</h2><p>{escape(details["bilan"])}</p></div>
<div class="columns">
 <div class="panel"><h2>Preuves à joindre</h2><p>{escape(doc["evidence"])}</p></div>
 <div class="panel"><h2>Limites</h2><p>{escape(doc["limits"])}</p></div>
</div>
<h2>3.2 Compétences du référentiel BTS SIO SISR</h2>
{skills}
<p class="small-note">{escape(details["skills"])}</p>
<h2>Questions de préparation à l’oral</h2><ul class="questions">{questions}</ul>
<p class="refs"><strong>Références :</strong> {escape(doc["references"])}</p>
<footer><span>Portfolio Rita Rabia · BTS SIO SISR</span><span>{escape(doc["title"])} · 4/4</span></footer>
</section>
</body></html>"""


def render_mission(doc):
    if doc["file"] in REPORT_STYLE_FILES:
        return render_report_style_mission(doc)
    context = escape(doc["context"])
    status_class = "case" if "NON RÉALISÉE" in doc["status"] else "done"
    details = MISSION_DETAILS[doc["file"]]
    structure = doc.get("structure", {
        "fiche-hardening-linux": "Académie · Maroc",
        "fiche-migration-debian": "Étude de cas · contexte Académie, Maroc",
        "fiche-inventaire-serveur": "Étude de cas · contexte Académie, Maroc",
        "fiche-civique-inventaire": "Établissement scolaire · service civique",
        "fiche-civique-supervision": "Établissement scolaire · service civique",
        "fiche-civique-phishing": "Établissement scolaire · service civique",
    }.get(doc["file"], "Contexte indiqué dans le portfolio"))
    checks = "".join(
        f"<tr><th>{escape(title)}</th><td>{escape(description)}</td></tr>"
        for title, description in doc["checks"]
    )
    command = code_block(doc["code"])
    step_list = steps(doc["steps"])
    diagram = flow(doc["flow"])
    questions = items(details["questions"])
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><title>{escape(doc["title"])} · Dossier de mission</title>
<style>
@page {{ size:A4; margin:0; }}
* {{ box-sizing:border-box; }}
html,body {{ margin:0; padding:0; color:#302731; font:10pt/1.42 Arial,Helvetica,sans-serif; }}
.page {{ position:relative; width:210mm; height:297mm; padding:15mm 17mm 17mm; page-break-after:always; break-after:page; overflow:hidden; background:#fff; }}
.page:last-child {{ page-break-after:auto; break-after:auto; }}
.header {{ display:flex; justify-content:space-between; align-items:flex-start; border-bottom:2px solid #9b2d5e; padding-bottom:4mm; }}
.school {{ color:#63213f; font-size:10pt; font-weight:700; letter-spacing:.03em; }}
.school small {{ display:block; margin-top:1mm; color:#756574; font-weight:400; font-size:8pt; letter-spacing:0; }}
.badge {{ max-width:76mm; text-align:right; color:{'#a64b00' if status_class == 'case' else '#6f2449'}; font-size:8pt; font-weight:700; }}
.page-tag {{ margin-top:5mm; color:#7c3aed; font-weight:700; font-size:8pt; letter-spacing:.1em; text-transform:uppercase; }}
h1 {{ color:#63213f; margin:3mm 0 2mm; font-size:24pt; line-height:1.13; }}
h2 {{ color:#7c3aed; margin:0 0 2mm; font-size:10.5pt; letter-spacing:.07em; text-transform:uppercase; }}
h3 {{ color:#63213f; margin:0 0 1.5mm; font-size:10pt; }}
p {{ margin:0; }}
.lead {{ color:#6f5f6e; font-size:11pt; margin:0 0 5mm; }}
.panel {{ padding:4mm; background:#fbf8fb; border:1px solid #eadfe9; border-radius:3mm; }}
.problem {{ border-left:3px solid #9b2d5e; margin:3mm 0; }}
.grid2 {{ display:grid; grid-template-columns:1fr 1fr; gap:3mm; margin-top:3mm; }}
.meta {{ display:grid; grid-template-columns:1fr 1fr; gap:2mm 4mm; margin-top:4mm; padding:3mm 4mm; background:#f3edfb; border-radius:3mm; font-size:8.5pt; }}
.meta strong {{ color:#63213f; }}
ul {{ margin:1.5mm 0 0 5mm; padding:0; }}
li {{ margin:0 0 1.2mm; }}
.small {{ color:#6f5f6e; font-size:8.5pt; }}
.flow {{ display:flex; align-items:stretch; gap:1.5mm; margin:3mm 0 4mm; }}
.flow-step {{ flex:1; min-height:20mm; padding:2.5mm; border:1px solid #e8d5e5; border-radius:2.5mm; background:#f8f0f7; }}
.flow-step span {{ display:block; margin-bottom:1mm; color:#9b2d5e; font-size:7.5pt; font-weight:700; }}
.flow-step strong {{ display:block; font-size:8.5pt; line-height:1.25; }}
.arrow {{ align-self:center; color:#9b2d5e; font-size:11pt; }}
.method li {{ margin-bottom:2.2mm; }}
.method li strong {{ display:block; color:#63213f; }}
.method li span {{ display:block; margin-top:.5mm; color:#4f4550; }}
.code-heading {{ margin-top:3mm; color:#6f2449; font-size:8pt; font-weight:700; }}
pre {{ margin:1.5mm 0 0; padding:3mm; border-radius:2mm; color:#fce4ec; background:#241327; font:8pt/1.45 Consolas,monospace; white-space:pre-wrap; }}
.note {{ margin-top:3mm; padding:3mm; border-left:3px solid #7c3aed; background:#f3edfb; font-size:8.5pt; }}
table {{ width:100%; border-collapse:collapse; margin:2mm 0 3mm; font-size:8.5pt; }}
th,td {{ text-align:left; vertical-align:top; border-bottom:1px solid #e8dfe8; padding:2.3mm; }}
th {{ width:29%; color:#63213f; background:#fbf8fb; }}
.ref {{ margin-top:3mm; color:#6f5f6e; font-size:8pt; }}
.refs {{ margin-top:1mm; color:#6f5f6e; font-size:8pt; }}
footer {{ position:absolute; bottom:8mm; left:17mm; right:17mm; display:flex; justify-content:space-between; padding-top:2mm; border-top:1px solid #eadfe9; color:#796b78; font-size:7.5pt; }}
</style></head><body>
<section class="page">
<div class="header"><div class="school">INSTA CFA DE PARIS · BTS SIO SISR<small>Parcours : première année au CNED · formation actuelle à INSTA CFA de Paris</small></div><div class="badge">{escape(doc["status"])}</div></div>
<div class="page-tag">Dossier de mission · Présentation et analyse</div>
<h1>{escape(doc["title"])}</h1>
<p class="lead">{escape(doc["objective"])}</p>
<div class="panel"><h2>Contexte</h2><p>{context}</p></div>
<div class="panel problem"><h2>Problématique au sein de la structure</h2><p>{escape(doc["problem"])}</p></div>
<div class="grid2">
 <div class="panel"><h2>Objectif opérationnel</h2><p>{escape(doc["objective"])}</p></div>
 <div class="panel"><h2>Périmètre et précautions</h2><p>{escape(doc["scope"])}</p></div>
</div>
<div class="meta">
 <div><strong>Structure :</strong> {escape(structure)}</div>
 <div><strong>Formation :</strong> BTS SIO · option SISR</div>
 <div><strong>Nature :</strong> {escape(doc["status"])}</div>
 <div><strong>Livrable visé :</strong> procédure et éléments de vérification</div>
</div>
{page_footer(1, doc)}
</section>
<section class="page">
<div class="header"><div class="school">INSTA CFA DE PARIS · BTS SIO SISR<small>Parcours : première année au CNED · formation actuelle à INSTA CFA de Paris</small></div><div class="badge">{escape(doc["status"])}</div></div>
<div class="page-tag">Démarche méthodologique</div>
<h1>Étapes de résolution</h1>
<p class="lead">La progression ci-dessous sépare le cadrage, l'action, les contrôles et la traçabilité.</p>
<h2>Schéma de traitement</h2>{diagram}
<div class="panel"><h2>Étapes détaillées</h2><ol class="method">{step_list}</ol></div>
{command}
{page_footer(2, doc)}
</section>
<section class="page">
<div class="header"><div class="school">INSTA CFA DE PARIS · BTS SIO SISR<small>Parcours : première année au CNED · formation actuelle à INSTA CFA de Paris</small></div><div class="badge">{escape(doc["status"])}</div></div>
<div class="page-tag">Solution, contrôle et recul professionnel</div>
<h1>Solution et validation</h1>
<div class="panel problem"><h2>Solution retenue / démarche proposée</h2><p>{escape(doc["solution"])}</p></div>
<h2 style="margin-top:4mm">Critères de vérification</h2>
<table><tbody>{checks}</tbody></table>
<div class="panel"><h2>Décision de validation</h2><p>La mission ne peut être considérée comme conforme qu'après contrôle des critères ci-dessus, correction des écarts et validation par le responsable concerné. Les preuves doivent être datées, pertinentes et expurgées des informations confidentielles.</p></div>
{page_footer(3, doc)}
</section>
<section class="page">
<div class="header"><div class="school">INSTA CFA DE PARIS · BTS SIO SISR<small>Parcours : première année au CNED · formation actuelle à INSTA CFA de Paris</small></div><div class="badge">{escape(doc["status"])}</div></div>
<div class="page-tag">Bilan, preuves et compétences</div>
<h1>Synthèse professionnelle</h1>
<div class="panel problem"><h2>Bilan et statut de la mission</h2><p>{escape(details["bilan"])}</p></div>
<div class="grid2">
 <div class="panel"><h2>Éléments de preuve à mobiliser</h2><p>{escape(doc["evidence"])}</p></div>
 <div class="panel"><h2>Limites et points de vigilance</h2><p>{escape(doc["limits"])}</p></div>
</div>
<div class="panel" style="margin-top:3mm"><h2>Compétences associées</h2><p>{escape(details["skills"])}</p></div>
<div class="panel" style="margin-top:3mm"><h2>Questions de préparation à l'oral</h2><ul>{questions}</ul></div>
<p class="ref"><strong>Références à consulter :</strong> {escape(doc["references"])}</p>
<p class="refs">Les informations confidentielles (identifiants, adresses, données d'élèves, noms de clients et tickets internes) doivent être anonymisées avant toute diffusion.</p>
{page_footer(4, doc)}
</section>
</body></html>"""


def render_grid():
    rows = [
        (
            mission["title"],
            mission["status"],
            mission.get("structure", "Contexte indiqué dans le portfolio"),
        )
        for mission in missions
        if mission["file"] != "fiche-pare-feu-vpn"
    ]
    body = "".join(
        f"<tr><td>{escape(mission)}</td><td>{escape(status)}</td><td>{escape(context)}</td></tr>"
        for mission, status, context in rows
    )
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><title>Grille de synthèse · Rita Rabia</title>
<style>
@page {{size:A4;margin:0}} * {{box-sizing:border-box}} body {{margin:0;color:#302731;font:10pt/1.4 Arial,sans-serif}}
.page {{width:210mm;height:297mm;padding:18mm;position:relative}}
.head {{display:flex;justify-content:space-between;border-bottom:2px solid #9b2d5e;padding-bottom:4mm;color:#63213f;font-weight:700}}
.head small {{display:block;color:#756574;font-weight:400;margin-top:1mm}}
h1 {{margin:10mm 0 2mm;color:#63213f;font-size:25pt}} .intro {{color:#6f5f6e;margin-bottom:8mm}}
h2 {{margin:7mm 0 3mm;color:#7c3aed;font-size:11pt;text-transform:uppercase}}
table {{width:100%;border-collapse:collapse;font-size:9pt}} th {{background:#63213f;color:white;text-align:left;padding:3mm}}
td {{padding:3mm;border-bottom:1px solid #eadfe9;vertical-align:top}} tr:nth-child(even) td {{background:#fbf8fb}}
.note {{margin-top:6mm;padding:4mm;background:#f3edfb;border-left:3px solid #7c3aed}}
.foot {{position:absolute;bottom:10mm;left:18mm;right:18mm;border-top:1px solid #eadfe9;padding-top:2mm;color:#796b78;font-size:8pt}}
</style></head><body><main class="page">
<div class="head"><div>INSTA CFA DE PARIS · BTS SIO SISR<small>Première année au CNED · formation actuelle à INSTA CFA de Paris</small></div><div>GRILLE DE SYNTHÈSE</div></div>
<h1>Grille de synthèse</h1>
<p class="intro">Dix dossiers reliés depuis le portfolio : stage Java, trois fiches de stage au Maroc, trois actions de service civique et trois missions d'alternance. Les études de cas non réalisées sont identifiées explicitement.</p>
<h2>Missions et statut</h2><table><thead><tr><th>Mission</th><th>Statut</th><th>Contexte</th></tr></thead><tbody>{body}</tbody></table>
<h2>Compétences transversales</h2><p>Analyser une problématique · définir un périmètre · suivre une démarche structurée · vérifier les résultats · respecter la confidentialité · rendre compte.</p>
<div class="note"><strong>Lecture du dossier :</strong> les études de cas sont explicitement distinguées des activités réalisées en stage. Les commandes des fiches sont des exemples pédagogiques lorsqu'elles ne sont pas accompagnées d'une trace réelle.</div>
<div class="foot">Portfolio de Rita Rabia · Grille de synthèse BTS SIO SISR</div>
</main></body></html>"""


def main():
    if not EDGE.is_file():
        raise FileNotFoundError(f"Microsoft Edge introuvable : {EDGE}")
    selected = set(sys.argv[1:])
    known_files = {mission["file"] for mission in missions}
    unknown = selected - known_files
    if unknown:
        raise ValueError(f"Fiches inconnues : {', '.join(sorted(unknown))}")
    selected_missions = [
        mission for mission in missions if not selected or mission["file"] in selected
    ]
    with tempfile.TemporaryDirectory(prefix="rita-fiches-") as temp:
        temp_dir = Path(temp)
        profile = temp_dir / "edge-profile"
        for index, mission in enumerate(selected_missions, 1):
            source = temp_dir / f"mission-{index}.html"
            target = OUT / f'{mission["file"]}.pdf'
            source.write_text(render_mission(mission), encoding="utf-8")
            subprocess.run(
                [
                    str(EDGE),
                    "--headless",
                    "--disable-gpu",
                    "--no-pdf-header-footer",
                    f"--user-data-dir={profile}",
                    f"--print-to-pdf={target}",
                    source.resolve().as_uri(),
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
            data = target.read_bytes()
            page_count = len(re.findall(rb"/Type\s*/Page(?!s)\b", data))
            if not data.startswith(b"%PDF-") or page_count < 4:
                raise RuntimeError(f"{target.name}: PDF invalide ou {page_count} pages (4 minimum attendues)")
            print(f"{target.name}: {page_count} pages")
        if selected:
            return
        grid_source = temp_dir / "synthese.html"
        grid_target = OUT / "grille_synthese.pdf"
        grid_source.write_text(render_grid(), encoding="utf-8")
        subprocess.run(
            [
                str(EDGE),
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--user-data-dir={profile}",
                f"--print-to-pdf={grid_target}",
                grid_source.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        print(f"{grid_target.name}: grille mise à jour")


if __name__ == "__main__":
    main()
