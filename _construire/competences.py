"""Les compétences du BTS (épreuve E5) mobilisées par chaque réalisation : la seule liste.

Elle sert deux fois : la ligne « Compétences du BTS » de chaque compte rendu (construire.py)
et le tableau de synthèse officiel (tableau_e5.py). Une compétence n'est écrite que si la page la prouve.
Le TP « MAC flooding » est laissé de côté volontairement : c'est un essai d'attaque, pas une réalisation pour une organisation.
"""

# Les intitulés sont ceux du référentiel, dans l'ordre des colonnes du tableau.
INTITULES = {
    'patrimoine': 'Gérer le patrimoine informatique',
    'incidents': "Répondre aux incidents et aux demandes d'assistance et d'évolution",
    'presence': "Développer la présence en ligne de l'organisation",
    'projet': 'Travailler en mode projet',
    'service': 'Mettre à disposition des utilisateurs un service informatique',
    'dev': 'Organiser son développement professionnel',
}

# (page ou None, intitulé du tableau, période, {compétence: ce que la page montre})
FORMATION = [
    ('superviz', "SUPERVIZ : superviser l'infrastructure de RIOCA avec Zabbix", '24/11/26 au 15/12/26',
     {'patrimoine': 'recenser les équipements, sauvegarder et restaurer', 'projet': 'tâches, Gantt et Trello', 'service': 'tests et mise en production'}),
    ('proxy', 'Un proxy transparent pour filtrer Internet', '12/26',
     {'patrimoine': "faire respecter les règles d'accès à Internet", 'service': 'déploiement par GPO et neuf tests'}),
    ('audit-ad', "Audit de sécurité de l'Active Directory avec PingCastle", '12/11/26 au 04/12/26',
     {'patrimoine': "référentiel de l'ANSSI, contrôle des comptes et des droits"}),
    ('glbp', 'GLBP : faire travailler les deux routeurs Internet', '24/11/26',
     {'patrimoine': "continuité de l'accès à Internet"}),
    ('spanning-tree', 'Spanning Tree : des liens de secours sur le LAN', '17/11/26 au 20/11/26',
     {'patrimoine': 'continuité du réseau local'}),
    ('radius-8021x', "802.1X et RADIUS : un VLAN selon l'utilisateur", '10/26 au 11/26',
     {'patrimoine': 'droits selon le groupe', 'service': 'déploiement et rapport de tests'}),
    ('nas-gpo', 'Serveur NAS TrueNAS et GPO', '10/26 au 11/26',
     {'patrimoine': 'droits sur les partages, disques en miroir', 'service': 'déploiement sur les postes et tests'}),
    ('archisite', 'ArchiSite : site web sécurisé dans la DMZ', '10/26 au 11/26',
     {'patrimoine': "recommandations de l'ANSSI", 'projet': 'Gantt et Trello', 'service': 'tests, mise en production et procédure pour les développeurs'}),
    ('hsrp', 'HSRP : un deuxième accès à Internet', '10/26',
     {'patrimoine': "continuité de l'accès à Internet", 'service': 'onze tests validés'}),
    ('glpi', 'Serveur GLPI dans Microsoft Azure', '10/26',
     {'patrimoine': "inventaire automatique d'un poste", 'service': 'installation et vérification'}),
    ('infra-site', 'Infra-Site : DMZ, pare-feu et routage', '09/26 au 10/26',
     {'patrimoine': 'sauvegarde automatique des configurations', 'projet': 'Gantt, Trello et écarts expliqués', 'service': 'tests de chaque accès'}),
    ('maquette-rioca', 'Maquette du réseau RIOCA : LAN et infrastructure Windows', '09/26',
     {'patrimoine': 'sauvegarde des configurations', 'projet': 'une carte Trello par étape de la mission', 'service': 'réseau et domaine mis en service'}),
    ('nextcloud', 'Cloud interne avec Nextcloud', '03/25',
     {'service': "installation, tests et application mobile"}),
    ('intranet-web-ftp', 'Intranet web et FTP à accès restreints', '02/25 au 03/25',
     {'patrimoine': 'habilitations par groupe', 'service': 'installation et validation'}),
    ('utilisateurs-active-directory', "Gestion des utilisateurs avec un contrôleur de domaine", '01/25',
     {'patrimoine': 'habilitations sur les dossiers', 'projet': 'onze activités planifiées sur Trello', 'service': 'intégration des postes et tests'}),
    ('scripts-gpo', 'Automatisation par scripts et GPO', '1re année (24/25)',
     {'patrimoine': 'droits et sauvegarde planifiée', 'service': 'lecteurs réseau déployés aux utilisateurs'}),
    ('serveur', "Démontage et remontage d'un serveur", '1re année (24/25)',
     {'patrimoine': 'inventaire des composants', 'incidents': "évolutions proposées pour un serveur ancien"}),
    ('homelab', 'Homelab : un ancien PC devenu serveur (projet personnel)', '22/10/26 au 30/10/26',
     {'patrimoine': 'sauvegarde automatique et restauration testée', 'dev': "mon environnement d'apprentissage"}),
    ('homelab-si', 'Homelab n°2 : un petit SI segmenté, défendu et supervisé (projet personnel)', 'depuis le 02/11/26',
     {'dev': "mon environnement d'apprentissage"}),
    (None, 'Veille technologique, certifications et portfolio', 'depuis 10/24',
     {'dev': 'veille, certifications et identité professionnelle'}),
]
ANNEE_1 = [
    (None, 'Stage au service informatique de Pyroalliance', '02/06/25 au 04/07/25',
     {'patrimoine': 'étiquetage et inventaire des téléphones', 'incidents': 'assistance aux utilisateurs', 'service': "préparation des postes et guides d'utilisation"}),
]
ANNEE_2 = [
    ('sitedepoche', "Site de Poche : héberger et protéger le site d'un client (ma micro-entreprise)", 'depuis 10/26',
     {'patrimoine': 'accès réservés, sauvegarde et restauration', 'presence': 'site, nom de domaine et HTTPS', 'service': 'espace de gestion en service chez un client'}),
]


def ligne(page):
    """« Compétences du BTS : … » pour un compte rendu ou un stage (son intitulé), vide si la page n'est pas dans le tableau."""
    for p, nom, _, comp in FORMATION + ANNEE_1 + ANNEE_2:
        if page in (p, nom):
            return ' ; '.join(f'{INTITULES[c]} ({quoi})' for c, quoi in comp.items()) + '.'
    return ''
