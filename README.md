# 🔧 Nexus Correcteur

[![Rejoindre le Discord Nexus](https://img.shields.io/badge/Discord-Rejoindre-5865F2?logo=discord&logoColor=white)](https://discord.gg/KV7V337FuM)

> 💬 **Une question, une idée, un bug ?** Rejoignez le Discord Nexus : https://discord.gg/KV7V337FuM
>
> ⭐ **Ce projet vous est utile ?** Mettez-lui une étoile, en haut à droite de cette page : cela aide les autres à le trouver.

*Anciennement « Correcteur en direct ».*

Intégration HACS qui **surveille le journal de Home Assistant en direct** et corrige les erreurs
avec **Mistral AI**, dès qu'elles apparaissent, sans attendre une analyse programmée.

> Inspiré de [DomoLink-Mistral](https://github.com/SocrateMobile/DomoLink-Mistral), qui analyse le journal
> de 1 à 24 fois par jour. Ici, chaque nouvelle erreur est prise en charge dans la seconde.

![Panneau Correcteur](images/panneau.png)

Le panneau tient sur un seul écran : liste des erreurs à gauche, détail et boutons à droite.
Sur une tablette en portrait, la liste occupe l'écran et le détail s'ouvre d'un appui (bouton « ← Liste » pour revenir).

## Ce que ça fait

1. **Détection instantanée** : l'intégration s'abonne au journal de Home Assistant. Une erreur écrite
   à 14 h 03 min 12 s est captée à 14 h 03 min 12 s.
2. **Regroupement** : une même erreur répétée 500 fois = un seul problème, une seule analyse IA
   (les nombres et horodatages sont ignorés pour reconnaître les doublons).
3. **Fichier en cause affiché en entier** : chemin complet et numéro de ligne
   (ex. `/config/packages/energie.yaml — ligne 4`), dans le panneau, les notifications et
   l'attribut `fichier` du capteur « Dernière erreur ».
4. **Contexte automatique** : les entités citées et les extraits YAML concernés (`packages/`,
   `automations.yaml`, `templates.yaml`…) sont retrouvés et envoyés avec l'erreur.
5. **Masquage local** avant tout envoi : mots de passe, jetons, clés API, adresses IP et MAC,
   e-mails, coordonnées GPS. `secrets.yaml` et `.storage/` ne sont jamais lus.
6. **Correction mixte** :
   | Type de correctif | Par défaut |
   |---|---|
   | Recharger une intégration ou un domaine YAML (`template.reload`…) | ✅ automatique |
   | Modifier un fichier YAML | 🔔 notification avec bouton **Appliquer** (automatique en option) |
   | Redémarrer Home Assistant | 🔔 jamais automatique |
7. **Vérification et retour arrière** : après chaque correction, l'erreur est surveillée pendant
   2 minutes. Si elle revient, le fichier sauvegardé est remis en place automatiquement
   et le problème passe en « Échec ».
8. **Contrôle de configuration** : après toute modification de fichier, la configuration est
   vérifiée. Si la modification ajoute une erreur, le fichier est restauré immédiatement.

## ✔️ « J'ai corrigé » et « Tout vérifier »

Après avoir corrigé un fichier vous-même (et rechargé ou redémarré Home Assistant) :

- **✔️ J'ai corrigé** sur une carte : l'erreur est surveillée pendant 5 minutes (réglable).
  Si elle ne revient pas, la carte passe dans **Corrigés** ; si elle revient, elle repasse
  immédiatement dans **À traiter** avec « La correction n'a pas suffi ». Aucun appel à l'IA.
  Pour une erreur de syntaxe YAML, le fichier est relu tout de suite.
- **✔️ Tout vérifier** (barre du haut) : la même chose pour toutes les erreurs non résolues d'un coup.
- Un compte à rebours ⏱️ s'affiche pendant la vérification ; elle reprend après un redémarrage.
- Si une erreur « corrigée » revient plus tard, sa carte réapparaît automatiquement.

## 🛠️ Bouton « Corriger les erreurs YAML »

Un appui vérifie **tous** les fichiers YAML de `/config` et répare les erreurs de syntaxe :

| Erreur | Réparation |
|---|---|
| Ligne mal indentée (un espace de trop ou de moins) | réalignée sur le niveau voisin |
| Tabulations | remplacées par des espaces |
| `name:Vacances` (espace manquante) | `name: Vacances` |
| Guillemet oublié en fin de ligne | guillemet fermant ajouté |
| Cas plus difficiles (crochet non fermé…) | proposé par Mistral |

- Les réparations simples se font **sur place, sans IA et sans connexion internet**.
- **Aucune réparation n'est appliquée si le fichier ne se relit pas parfaitement ensuite**,
  y compris celles proposées par Mistral.
- Sauvegarde avant chaque modification, bouton **Annuler la modification** sur chaque carte.
- `known_devices.yaml` peut être réparé localement mais n'est jamais envoyé à l'IA (données personnelles).
  `secrets.yaml`, `_archive/`, `blueprints/` et les fichiers « sauvegarde » ne sont jamais modifiés.
- Dans l'avant/après, chaque espace de début de ligne est affiché par un point `·`.
- Service équivalent : `correcteur_direct.corriger_yaml` (`appliquer: false` pour seulement proposer).
- Quand une erreur YAML apparaît dans le journal, la vérification se lance aussi toute seule.

![Réparation YAML](images/panneau-yaml.png)

## Nouveautés de la version 1.5.0

**Sécurité et données**
- Les mots de passe à préfixe (`mqtt_password`, `wifi_password`…) ou contenant des espaces, et les
  codes d'alarme (`code:`), sont maintenant masqués avant l'envoi à Mistral.
- Annuler une correction n'efface plus les changements que vous avez faits dans le fichier depuis.
- Une modification qui rend une intégration invalide est maintenant annulée, même quand
  Home Assistant ne la signale que comme un avertissement.
- Les fins de ligne Windows des fichiers sont conservées.

**Corrections**
- Fichier et ligne retrouvés pour les messages du type `Invalid config … at packages/energie.yaml, line 12`.
- « J'ai corrigé » sur une erreur YAML relit le fichier au lieu d'attendre 5 minutes.
- Les cartes YAML se ferment quand le fichier est réparé, et une carte ignorée le reste.
- « Ignorer » pendant une analyse ou une vérification est respecté.
- Un fichier mal encodé ou une date impossible ne bloque plus « Corriger YAML ».
- Quand Mistral est en panne, une même erreur n'est réessayée que toutes les 15 minutes.
- Rafales d'erreurs : capteurs mis à jour une fois par seconde au plus.
- Panneau : plus de « Chargement… » bloqué au retour sur la page, position de lecture conservée,
  affichage corrigé sur téléphone.

## Installation

### Par HACS (recommandé)
1. HACS → menu ⋮ → **Dépôts personnalisés** → `https://github.com/xez7082/ha-correcteur-direct`,
   catégorie **Intégration**.
2. Installer **Correcteur en direct (Mistral)**, puis redémarrer Home Assistant.
3. Paramètres → Appareils et services → **Ajouter une intégration** → « Correcteur en direct ».
4. Coller votre clé API Mistral (gratuite sur [console.mistral.ai](https://console.mistral.ai) → *API Keys*).

### Manuelle
Copier `custom_components/correcteur_direct` dans `/config/custom_components/`, redémarrer, puis
ajouter l'intégration.

## Réglages

| Réglage | Défaut | Rôle |
|---|---|---|
| Modèle | `mistral-small-latest` | Suffit pour la plupart des erreurs |
| Niveau surveillé | Erreurs | Ou erreurs + avertissements (plus d'appels IA) |
| Rechargements automatiques | Oui | |
| Fichiers YAML automatiques | Non | Oui = modification sans demander (avec sauvegarde, contrôle et retour arrière) |
| Confiance minimale | 75 % | En dessous, le correctif est seulement proposé |
| Service de notification | vide | ex. `mobile_app_pixel_8` → notifications avec boutons **Appliquer / Ignorer** |
| Appels IA max / heure | 20 | Protège votre quota Mistral |
| Durée de vérification | 120 s | |
| Délai avant réanalyse | 6 h | Une erreur déjà analysée n'est pas renvoyée à l'IA avant ce délai |

## Panneau « Correcteur »

Un panneau apparaît dans la barre latérale (administrateurs) : onglets *À traiter*, *Corrigés*,
*Sans correctif*, *Ignorés*, avec pour chaque erreur la cause, le correctif proposé
(avant / après pour les fichiers) et des boutons de 52 px : **Appliquer**, **Annuler la modification**,
**Réanalyser**, **Ignorer**. Le bouton 🧪 **Tester** écrit une fausse erreur dans le journal pour
vérifier que la détection en direct fonctionne.

## Capteurs

- `sensor.correcteur_en_direct_problemes_detectes` : nombre de problèmes ouverts (attribut `critiques`, `liste`)
- `sensor.correcteur_en_direct_corrections_appliquees`
- `sensor.correcteur_en_direct_derniere_erreur` : résumé, cause et correctif de la dernière erreur

Exemple d'automatisation :

```yaml
automation:
  - alias: "Alerte erreur critique"
    triggers:
      - trigger: numeric_state
        entity_id: sensor.correcteur_en_direct_problemes_detectes
        attribute: critiques
        above: 0
    actions:
      - action: notify.mobile_app_mon_telephone
        data:
          title: "Erreur critique Home Assistant"
          message: "{{ states('sensor.correcteur_en_direct_derniere_erreur') }}"
```

## Services

`correcteur_direct.analyser_maintenant`, `appliquer_correctif`, `annuler_correctif`, `reanalyser`,
`ignorer`, `reactiver`, `vider_historique`, `tester`. Les services qui portent sur un problème
prennent son `id` (affiché dans le panneau).

## Sécurité

- Seuls des services de **rechargement** peuvent être appelés (liste blanche dans `const.py`).
- Les modifications de fichier : YAML uniquement, dans `/config`, hors `secrets.yaml`, `.storage`,
  `custom_components`, `www`… Le texte remplacé doit exister **une seule fois** dans le fichier.
- Une modification qui toucherait une valeur masquée est refusée.
- Un fichier modifié après la correction n'est jamais restauré automatiquement (la sauvegarde reste disponible).
- Sauvegardes dans `/config/correcteur_direct_sauvegardes/` (50 dernières conservées).
- Jamais de suppression d'entité, d'intégration ou de fichier ; jamais de redémarrage automatique.

## Limites

- Les intégrations et entrées créées par l'interface sont stockées dans `.storage` : l'IA peut alors
  expliquer quoi faire, ou recharger l'intégration, mais pas modifier leur configuration.
- Les erreurs écrites avant le chargement de l'intégration sont reprises au démarrage
  (3 minutes après) depuis le journal système.
- L'IA peut se tromper : c'est pour cela que les fichiers sont, par défaut, modifiés uniquement après
  votre accord.

## Licence

MIT
