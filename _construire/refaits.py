"""Les schémas du homelab, recomposés en caractères : LARGE remplace celui de la page d'origine,
ETROIT est sa version en hauteur, pour le téléphone (46 colonnes au plus).
Mêmes mots que l'original ; {texte} = centré entre les accolades. croquis.py les trace au stylo."""

LARGE, ETROIT = {}, {}

LARGE['homelab-etape-6'] = '''
  python3 audit/historique.py enregistrer client.fr
          │
          │  lance les audits des étapes 4 et 5
          ▼
 ┌─────────────────────────────── tour « labo » ────────────────────────────────┐
 │  donnees/audits.db (SQLite, droits 600)                                      │
 │    domaines ──< audits ──< verifications                                     │
 │                                                                              │
 │  minuteur systemd (tous les jours à midi, rattrapé au démarrage)             │
 │    └─► historique.py sauvegarder ─► donnees/sauvegardes/audits-DATE.db (×30) │
 └──────────────────────────────────────────┬───────────────────────────────────┘
                                            │ scp par SSH (clé), à la main, 1×/mois
                                            ▼
                    {PC portable (WSL) : ~/sauvegardes-labo/ (dossier 700)}
'''
LARGE['homelab-etape-8'] = '''
┌──────────────────────────────────────────┐   ┌───────────────────────────────────────────┐
│ Diagnostic (prospection, sur le portable)│   │ Rapport mensuel (clients, sur la tour)    │
│ rapport.py diagnostic <site> --pdf       │   │ rapport.py mensuel <client> --pdf         │
│  ├─ dns_courrier.py                      │   │  └─ historique.py : base SQLite (étape 6) │
│  └─ web.py                               │   │     dernier audit + comparaison           │
│ audit fait sur le moment                 │   │     avec le mois d'avant                  │
│ RIEN n'est enregistré                    │   │                                           │
└─────────────────────┬────────────────────┘   └─────────────────────┬─────────────────────┘
                      │                                              │
                      └───────────────────────┬──────────────────────┘
                                              ▼
                       {page HTML autonome (polices et logo intégrés)}
                                              │
                                              │ WeasyPrint
                                              ▼
                                          {PDF A4}
                                              │
                                              ▼
           {rapports/ (lisible par moi seul, jamais dans Git) → je relis → j'envoie moi-même}
'''
LARGE['homelab-etape-9'] = '''
┌───────────────────┐                             ┌─ Tour « labo » (Ubuntu Server 24.04) ─┐
│ PC portable (WSL) │  tunnel SSH (ssh -L, clé)   │ Ollama 0.40.13                        │
│ audit/ia.py       ├────────────────────────────►│   n'écoute que sur 127.0.0.1:11434    │
│ (essais)          │  aucun port ouvert en plus  │   moteur CUDA 12                      │
└───────────────────┘                             │        │                              │
                                                  │        ▼                              │
                                                  │ pilote NVIDIA 580 (sans affichage)    │
                                                  │        │                              │
                                                  │        ▼                              │
                                                  │ GTX 1060 6 Go → gemma4:e4b-it-qat     │
                                                  └───────────────────────────────────────┘
'''
LARGE['homelab-etape-10'] = '''
 {Portable (réseau local)}      {iPhone en 4G + VPN (WireGuard de la Freebox)}
             │                                  │
             └──────────────┬───────────────────┘
                            ▼
          {https://kuma.labo.forestmaxime-pf.fr}
                            │
                            │ le DNS public répond 192.168.1.49 :
                            │ une adresse privée, injoignable sans VPN
                            ▼
 ┌────────────────────── Tour « labo » ───────────────────────┐
 │ ufw : 443 seulement depuis 192.168.1.0/24 et le VPN        │
 │                                                            │
 │ Traefik v3.7.16 (Docker, réseau de la tour)                │
 │   :443, utilisateur 10002, aucun droit système             │  preuve par un TXT posé
 │   certificat *.labo.forestmaxime-pf.fr                     │  chez Cloudflare avec le jeton
 │        │                                                   │◄─────── Let's Encrypt
 │        ▼                                                   │
 │ Uptime Kuma 2.5.8 (Docker) sur 127.0.0.1:3001              │  alertes
 │   utilisateur 10001, 7 sondes                              ├───────► Discord #labo
 └────────────────────────────────────────────────────────────┘
'''
LARGE['homelab-si-etape-2'] = '''
                                   {Internet}
                                        │
                                {Freebox (maison)}
                                        │
┌────────────────────── Tour « labo » (Ubuntu Server 24.04) ─────────────────────┐
│  homelab n°1 (inchangé)   {virbr0 : NAT libvirt « default »}                   │
│                                       │                                        │
│                              {WAN (vtnet0, DHCP)}                              │
│                           ┌───────────┴───────────┐                            │
│                           │ VM OPNsense 26.7      │ 1,5 Go de RAM, 2 vCPU      │
│                           │ .1 dans chaque zone   │ refus par défaut           │
│                           └───────────┬───────────┘                            │
│             ┌─────────────────┬───────┴─────────┬─────────────────┐            │
│       {LAN (mgmt)}          {SRV}             {CLI}             {DMZ}          │
│      {10.20.10.0/24}       {.20.0}           {.30.0}         {.40.0 /24}       │
│             │                 │                 │                 │            │
│  {la tour : .254 (admin)} {test-srv}       {test-cli}        {test-dmz}        │
│                            {.20.10}         {.30.10}          {.40.10}         │
│                                   (VM jetables Debian 13)                      │
│                                                                                │
│  La tour n'a une adresse que dans mgmt ; les ponts SRV, CLI, DMZ n'en ont pas. │
└────────────────────────────────────────────────────────────────────────────────┘
'''
LARGE['homelab-si'] = '''
                            {Internet}
                                 │
          {Freebox (maison) : injoignable depuis les zones}
                                 │
┌──────────── Tour « labo » · KVM/libvirt (étape 1) ─────────────┐
│                                                                │
│         {OPNsense : pare-feu, refus par défaut (étape 2)}      │
│       ┌───────────────┬────────┴───────┬───────────────┐       │
│    {mgmt}           {SRV}            {CLI}           {DMZ}     │
│   {la tour,}     {contrôleur}       {poste}       {service}    │
│   {seule à}      {de domaine}      {Windows}       {exposé}    │
│ {administrer}     {(étape 3)}     {(étape 3)}   {(plus tard)}  │
│                                                                │
│   Durcissement mesuré : PingCastle, Lynis, Ansible (étape 4)   │
│   Détection : Wazuh, agents Windows et Linux (étape 5)         │
│                                                                │
│   Homelab n°1 (inchangé) sur la même tour                      │
└────────────────────────────────────────────────────────────────┘
'''

ETROIT['homelab-etape-1'] = '''
                  {Internet}
                       │
             ┌─────────┴─────────┐
             │ Freebox Pop       │
             │ 192.168.1.254     │
             │ DHCP + bail fixe  │
             └─┬───────────────┬─┘
        Wi-Fi  │               │  Wi-Fi
┌──────────────┴────┐     ┌────┴────────────────┐
│ PC portable       │     │ Tour « labo »       │
│ Windows 11 + WSL2 │ SSH │ Ubuntu Server 24.04 │
│ 192.168.1.58      ├────►│ 192.168.1.49 (fixe) │
│ 2 clés ED25519    │     │ clé SSH seulement   │
└───────────────────┘     └─────────────────────┘
'''
ETROIT['homelab-etape-2'] = '''
┌───────────────────────────────────────────┐
│ GitHub : dépôt PRIVÉ homelab              │
└─────▲────────────────────────▲────────────┘
      │ clé du compte          │ clé de
      │ (avec phrase           │ déploiement
      │  de passe)             │ (ce dépôt
      │                        │  seulement)
      │ push / pull            │ clone / pull
      │                        │ / push
┌─────┴─────────────┐      ┌───┴────────────┐
│ PC portable (WSL2)│ SSH  │ Tour « labo »  │
│ 192.168.1.58      ├─────►│ 192.168.1.49   │
└───────────────────┘ port │ ufw : seul le  │
                      22   │ port 22 depuis │
                           │ 192.168.1.0/24 │
                           │ Docker, Python,│
                           │ Git,           │
                           │ Claude Code,   │
                           │ ~/homelab      │
                           └────────────────┘
'''
ETROIT['homelab-etape-3'] = '''
┌───────────── iPhone en 4G ─────────────┐
│ WireGuard                              │
│ 192.168.27.65                          │
│ Termius (SSH, clé ED25519)             │
└───────────────────┬────────────────────┘
                    │ tunnel chiffré
                    │ (UDP, IPv4 Full Stack)
                    ▼
┌──── Freebox Pop (toujours allumée) ────┐
│ Serveur VPN WireGuard                  │
│ réseau VPN 192.168.27.64/27            │
│ IP Full Stack (IPv4 fixe,              │
│ tous les ports)                        │
│ envoi du paquet de réveil (WoL)        │
└───────────────────┬────────────────────┘
                    │ réseau local
                    │ 192.168.1.0/24
                    │ (CPL, Wi-Fi
                    ▼  en secours)
┌────────────────────────────────────────┐
│ Tour « labo »                          │
│ ufw : port 22 seulement depuis         │
│ 192.168.1.0/24 et le VPN               │
│ carte filaire : Wake-on-LAN g          │
└────────────────────────────────────────┘
'''
ETROIT['homelab-etape-4'] = '''
{python3 audit/dns_courrier.py exemple.fr}
                    │ nettoyage de la saisie
                    │ (https://, www., chemin)
                    ▼
┌────────────────────────────────────────┐
│ dns_courrier.py                        │
│ MX, SPF (+ include), DMARC,            │
│ DKIM (19 noms), DS + AD                │
└───────┬───────────────────────▲────────┘
        │ questions DNS         │ réponses
        ▼                       │
┌───────────────────────────────┴────────┐
│ Résolveurs publics                     │
│ 1.1.1.1 (Cloudflare)                   │
│ 9.9.9.9 (Quad9)                        │
│ vérifient le DNSSEC                    │
└────────────────────────────────────────┘

{règles écrites → vert / orange / rouge / erreur}
                    │
                    ▼
       {JSON complet (par défaut) ou}
  {une ligne par vérification (--resume)}
'''
ETROIT['homelab-etape-5'] = '''
{python3 audit/web.py [--resume] [--versions-tls]}
                  {exemple.fr}
     │ adresses qui existent dans le DNS :
     │ exemple.fr, www.exemple.fr
     ▼
┌─────────────────────────────────────────┐
│ web.py                                  │
│ certificat, redirections                │
│ en-têtes, page d'accueil                │
│ expiration du domaine                   │
└──┬────▲────────────────────┬────────────┘
   │    │ http:// et         │ liste
   │    │ https://,          │ officielle
   │    │ redirections       │ des
   │    │ suivies            │ annuaires
   ▼    │ une à une          ▼
┌───────┴───────────┐ ┌───────────────────┐
│ Le site           │ │ IANA              │
│ (ports 80 et 443) │ │ (data.iana.org/   │
└───────────────────┘ │ rdap/dns.json)    │
                      │ annuaire RDAP de  │
                      │ l'extension (.fr…)│
                      └───────────────────┘

{règles écrites → vert / orange / rouge / erreur}
                     │
                     ▼
        {JSON complet (par défaut) ou}
   {une ligne par vérification (--resume)}
'''
ETROIT['homelab-etape-6'] = '''
{python3 audit/historique.py enregistrer client.fr}
                     │ lance les audits
                     │ des étapes 4 et 5
                     ▼
┌───────────── tour « labo » ──────────────┐
│ donnees/audits.db                        │
│ (SQLite, droits 600)                     │
│ domaines ──< audits ──< verifications    │
│                                          │
│ minuteur systemd (tous les jours à midi, │
│ rattrapé au démarrage)                   │
│  │                                       │
│  └─► historique.py sauvegarder           │
│       │                                  │
│       ▼                                  │
│ donnees/sauvegardes/audits-DATE.db (×30) │
└────────────────────┬─────────────────────┘
                     │ scp par SSH (clé),
                     │ à la main, 1×/mois
                     ▼
           {PC portable (WSL) :}
     {~/sauvegardes-labo/ (dossier 700)}
'''
ETROIT['homelab-etape-7'] = '''
┌────── Cloudflare (offre gratuite) ───────┐
│                                          │
│ Cron Trigger « */15 * * * * »            │
│    │                                     │
│    ▼                                     │
│ Worker « surveillance »                  │
│ (aucune adresse publique :               │
│ workers.dev coupé)                       │
│  ├─ variable DOMAINES ─►                 │
│  │  https://site-du-client/              │
│  │  (2 essais, 10 s max)                 │
│  ├─ KV « ETAT » : dernier état connu     │
│  │  de chaque site                       │
│  │  (ok / panne, depuis quand)           │
│  └─ secret DISCORD_WEBHOOK               │
└────────────────────┬─────────────────────┘
                     │ seulement si l'état
                     │ change,
                     │ + résumé à 8 h
                     ▼
   {Discord, salon privé #surveillance}
                     │
                     ▼
       {notification sur mon iPhone}
'''
ETROIT['homelab-etape-8'] = '''
┌──────────────────────────────────────────┐
│ Diagnostic (prospection, sur le portable)│
│ rapport.py diagnostic <site> --pdf       │
│  ├─ dns_courrier.py                      │
│  └─ web.py                               │
│ audit fait sur le moment                 │
│ RIEN n'est enregistré                    │
└──┬───────────────────────────────────────┘
   │ ┌───────────────────────────────────────┐
   │ │ Rapport mensuel (clients, sur la tour)│
   │ │ rapport.py mensuel <client> --pdf     │
   │ │  └─ historique.py :                   │
   │ │     base SQLite (étape 6)             │
   │ │     dernier audit + comparaison       │
   │ │     avec le mois d'avant              │
   │ └────────────────┬──────────────────────┘
   └──────────────────┤
                      ▼
            {page HTML autonome}
        {(polices et logo intégrés)}
                      │ WeasyPrint
                      ▼
                  {PDF A4}
                      │
                      ▼
                 {rapports/}
 {(lisible par moi seul, jamais dans Git)}
    {→ je relis → j'envoie moi-même}
'''
ETROIT['homelab-etape-9'] = '''
┌─────────── PC portable (WSL) ────────────┐
│ audit/ia.py (essais)                     │
└────────────────────┬─────────────────────┘
                     │ tunnel SSH
                     │ (ssh -L, clé)
                     │ aucun port ouvert
                     ▼ en plus
┌── Tour « labo » (Ubuntu Server 24.04) ───┐
│ Ollama 0.40.13                           │
│ n'écoute que sur 127.0.0.1:11434         │
│ moteur CUDA 12                           │
│    │                                     │
│    ▼                                     │
│ pilote NVIDIA 580 (sans affichage)       │
│    │                                     │
│    ▼                                     │
│ GTX 1060 6 Go → gemma4:e4b-it-qat        │
└──────────────────────────────────────────┘
'''
ETROIT['homelab-etape-10'] = '''
      {Portable}           {iPhone en 4G + VPN}
  {(réseau local)}   {(WireGuard de la Freebox)}
          │                      │
          └──────────┬───────────┘
                     ▼
   {https://kuma.labo.forestmaxime-pf.fr}
     │ le DNS public répond 192.168.1.49 :
     │ une adresse privée,
     ▼ injoignable sans VPN
┌───────────── Tour « labo » ──────────────┐
│ ufw : 443 seulement depuis               │
│ 192.168.1.0/24 et le VPN                 │
│                                          │
│ Traefik v3.7.16                          │
│ (Docker, réseau de la tour)              │
│ :443, utilisateur 10002,                 │
│ aucun droit système                      │
│ certificat *.labo.forestmaxime-pf.fr     │
│  ▲ Let's Encrypt (preuve par un TXT posé │
│  │ chez Cloudflare avec le jeton)        │
│                                          │
│  │                                       │
│  ▼                                       │
│ Uptime Kuma 2.5.8 (Docker)               │
│ sur 127.0.0.1:3001                       │
│ utilisateur 10001, 7 sondes              │
└────────────────────┬─────────────────────┘
                     │ alertes
                     ▼
              {Discord #labo}
'''
ETROIT['homelab-si'] = '''
                 {Internet}
                      │
              {Freebox (maison) :}
        {injoignable depuis les zones}
                      │
┌─ Tour « labo » · KVM/libvirt (étape 1) ──┐
│                                          │
│ OPNsense : pare-feu,                     │
│ refus par défaut (étape 2)               │
│  ├─ mgmt : la tour, seule à administrer  │
│  ├─ SRV : contrôleur de domaine (étape 3)│
│  ├─ CLI : poste Windows (étape 3)        │
│  └─ DMZ : service exposé (plus tard)     │
│                                          │
│ Durcissement mesuré : PingCastle,        │
│ Lynis, Ansible (étape 4)                 │
│ Détection : Wazuh, agents Windows        │
│ et Linux (étape 5)                       │
│                                          │
│ Homelab n°1 (inchangé) sur la même tour  │
└──────────────────────────────────────────┘
'''
ETROIT['homelab-si-etape-1'] = '''
┌─ Tour « labo » (Ubuntu Server 24.04) ────┐
│                                          │
│ Homelab n°1 (inchangé)                   │
│ Docker : Kuma, Traefik                   │
│ Ollama, scripts d'audit                  │
│                                          │
│ Homelab n°2                              │
│ libvirt + KVM                            │
│ ┌──────────────────────┐                 │
│ │ VM test-debian       │                 │
│ │ 192.168.122.250      │                 │
│ │ SSH par clé seulement│                 │
│ └──────────┬───────────┘                 │
│            ▼                             │
│ virbr0 (NAT, 192.168.122.0/24)           │
│                                          │
│ Disque 1 To (LVM ubuntu-vg)              │
│ ├─ ubuntu-lv 100 Go → /                  │
│ │  (système + homelab n°1)               │
│ ├─ vms 300 Go → /var/lib/libvirt/images  │
│ │  │ (disques des VM)                    │
│ │  ├─ modeles/debian13.qcow2             │
│ │  │  (image cloud Debian 13,            │
│ │  │  modèle commun)                     │
│ │  └─ test-debian.qcow2                  │
│ │     (20 Go annoncés, posé              │
│ │     « par-dessus » le modèle)          │
│ └─ ~528 Go libres pour plus tard         │
└────────────────────┬─────────────────────┘
                     │
      {enp0s31f6 → Freebox → internet}
'''
ETROIT['homelab-si-etape-2'] = '''
                 {Internet}
                      │
              {Freebox (maison)}
                      │
┌── Tour « labo » (Ubuntu Server 24.04) ───┐
│ homelab n°1 (inchangé)                   │
│                                          │
│    {virbr0 : NAT libvirt « default »}    │
│                     │                    │
│            {WAN (vtnet0, DHCP)}          │
│          ┌──────────┴──────────┐         │
│          │ VM OPNsense 26.7    │         │
│          │ .1 dans chaque zone │         │
│          │ refus par défaut    │         │
│          │ 1,5 Go de RAM,      │         │
│          │ 2 vCPU              │         │
│          └──────────┬──────────┘         │
│  ┌──────────────────┘                    │
│  ├─ LAN (mgmt) 10.20.10.0/24             │
│  │    la tour : .254 (admin)             │
│  ├─ SRV .20.0 : test-srv .20.10          │
│  ├─ CLI .30.0 : test-cli .30.10          │
│  └─ DMZ .40.0 /24 : test-dmz .40.10      │
│ (VM jetables Debian 13)                  │
│                                          │
│ La tour n'a une adresse que dans mgmt ;  │
│ les ponts SRV, CLI, DMZ n'en ont pas.    │
└──────────────────────────────────────────┘
'''
