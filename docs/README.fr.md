🌐 **Langues :** [English](../README.md) · [中文 (简体)](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · **Français**

# MiUnlock Auth Companion

[![CI](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml/badge.svg)](https://github.com/FreddyRamirez202/miunlock-auth-companion/actions/workflows/ci.yml)

**Utilitaire indépendant, gratuit et open source (Apache 2.0), conçu avec une approche axée sur la sécurité pour aider les propriétaires légitimes d'appareils Xiaomi, Redmi et POCO à effectuer la vérification d'un numéro de téléphone mobile international et à obtenir leur session officielle Mi Unlock pour Termux (`miunlock-ng`).**

> [!TIP]
> ### Télécharger l'APK et Démarrage rapide (3 étapes)
>
> **Téléchargement direct de l'APK :** **[Télécharger `miunlock-auth-companion.apk` (v2.0.0)](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/download/v2.0.0/miunlock-auth-companion.apk)** · **[Releases et sommes de contrôle `SHA256SUMS.txt`](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest)**
>
> 1. **Téléchargez et installez** `miunlock-auth-companion.apk` depuis Releases sur votre téléphone Android.
> 2. **Ouvrez l'application**, connectez-vous avec votre **compte Xiaomi** ou **Google**, puis saisissez et vérifiez votre numéro de téléphone mobile par SMS officiel (`checkSafePhone=true`, n'importe quel pays ou région).
> 3. **C'est fait !** Si vous aviez uniquement besoin d'associer votre numéro à votre compte Xiaomi, appuyez sur **Fermer la session** (`Cerrar sesión`). Si vous déverrouillez avec Termux, appuyez sur **Copier la session pour Termux** (`Copiar sesión para Termux`).

---

## Objectif unique et clair

L'**unique objectif** de `miunlock-auth-companion` est d'aider les propriétaires légitimes d'appareils Xiaomi à :

1. **Enregistrer, ajouter ou associer un numéro de téléphone mobile vérifié** à leur compte Xiaomi — quel que soit le pays ou la région (norme internationale UIT-T E.164) — via le flux officiel de Xiaomi (`checkSafePhone=true`), en prenant en charge aussi bien la **connexion par compte Xiaomi** que **Google Sign-In**.
2. **Obtenir proprement leur session officielle Mi Unlock** (`userId`, `passToken`, `deviceId` et région détectée) afin de l'utiliser dans Termux (`miunlock-ng`) ou sur ordinateur, dans le strict respect de toutes les exigences définies par Xiaomi pour le déverrouillage légal du bootloader.

---

## Contribution gratuite aux consommateurs, conformité stricte et clause de non-responsabilité

- **À but non lucratif et gratuit** : ce projet est **100 % gratuit et open source**, créé uniquement comme une contribution aux consommateurs pour répondre aux exigences officielles imposées par Xiaomi afin de déverrouiller légalement leurs propres appareils. Il n'a aucun but commercial et ne vise ni à tirer profit de Xiaomi ni à exploiter ses services.
- **Conformité stricte** : `miunlock-auth-companion` et `miunlock-ng` communiquent exclusivement avec les serveurs officiels de Xiaomi et **ne contournent pas et ne contourneront jamais** les délais d'attente obligatoires (7, 14 ou 30 jours), les quotas, l'association compte-appareil, les CAPTCHA ni les vérifications 2FA/SMS.
- **Clause de non-responsabilité (*Disclaimer*)** : ce logiciel est fourni **« EN L'ÉTAT » (*AS IS*)**, sans aucune garantie expresse ou implicite, sous la licence [Apache License, Version 2.0](../LICENSE). Les auteurs et contributeurs ne peuvent être tenus responsables d'une mauvaise utilisation, d'une perte de données (le déverrouillage du bootloader réinitialise l'appareil aux paramètres d'usine), d'une annulation de garantie ou de modifications des politiques ou des API de Xiaomi.
- **Absence d'affiliation** : Xiaomi, Mi, MIUI, HyperOS, Redmi et POCO sont des marques déposées de Xiaomi Inc. Ce projet est indépendant et **n'est ni affilié, ni approuvé, ni parrainé, ni officiellement lié à Xiaomi Inc.**

---

## Garanties de sécurité

L'architecture du projet repose sur le principe de confiance minimale et d'auditabilité complète :

- **`FLAG_SECURE`** : l'application Android bloque les captures d'écran, les enregistrements d'écran et les aperçus dans le sélecteur d'applications récentes tant que la session de connexion est active.
- **Liste blanche HTTPS stricte** : la WebView intégrée n'autorise que les connexions HTTPS (port 443) vers des domaines officiels vérifiés de Xiaomi (`account.xiaomi.com`, `account.mi.com`, `id.xiaomi.com`, points de terminaison de déverrouillage `*.miui.com`) ainsi que les fournisseurs officiels requis pour Google Sign-In et reCAPTCHA. Elle bloque les rétrogradations HTTP, les schémas `javascript:`/`file:`/`intent:` et les domaines tiers ou traceurs.
- **Protection du presse-papiers (`EXTRA_IS_SENSITIVE`)** : lors de la copie de la session JSON vers Termux, les données sont marquées avec `ClipDescription.EXTRA_IS_SENSITIVE` (Android 13+) pour éviter leur affichage dans l'aperçu du presse-papiers système, et la session ainsi que les cookies sont effacés de la mémoire à la fermeture.
- **Zéro télémétrie et permissions minimales** : l'application demande uniquement `android.permission.INTERNET`, avec `usesCleartextTraffic="false"` et `allowBackup="false"`. Elle ne collecte aucune métrique, analyse ni donnée personnelle.
- **Zéro binaire opaque dans Git** : ce dépôt contient exclusivement du code source auditable (Java/XML et Python/Bash). Aucun fichier `.apk`, `.jar` ou magasin de clés (`.keystore`/`.jks`) n'est versionné dans Git.
- **Distribution vérifiable dans Releases** : les versions prêtes à installer de `miunlock-auth-companion.apk` sont publiées **exclusivement sur GitHub Releases** accompagnées de leur fichier de sommes de contrôle `SHA256SUMS.txt`, et peuvent être compilées de manière reproductible depuis le code source.

Pour tous les détails de sécurité et le signalement de vulnérabilités, consultez [SECURITY.md](../SECURITY.md).

---

## Comment utiliser `miunlock-auth-companion.apk` (étape par étape)

1. **Téléchargez l'APK officiel** depuis la [dernière release](https://github.com/FreddyRamirez202/miunlock-auth-companion/releases/latest) (`miunlock-auth-companion.apk` + `SHA256SUMS.txt`) et vérifiez son intégrité en comparant `sha256sum` avec `SHA256SUMS.txt`. *(Vous pouvez également le compiler vous-même depuis le code source en suivant la section ci-dessous.)*
2. **Installez `miunlock-auth-companion.apk`** sur votre téléphone Android (autorisez l'installation depuis la source choisie si Android le demande).
3. **Ouvrez MiUnlock Auth Companion** : l'application ouvre directement le portail HTTPS officiel de Xiaomi avec `checkSafePhone=true`.
4. **Connectez-vous et vérifiez votre numéro mobile** :
   - Connectez-vous avec votre **compte Xiaomi** ou via **Google Sign-In**.
   - Si votre compte n'a pas encore de numéro vérifié, Xiaomi vous guidera dans le flux officiel pour **enregistrer, ajouter ou associer votre numéro de téléphone mobile** (n'importe quel pays/région au format international `+<indicatif_pays>`) par code SMS.
   - Effectuez toute vérification 2FA ou CAPTCHA demandée par Xiaomi.
5. **Copiez votre session en toute sécurité** : une fois l'authentification officielle terminée, l'application détecte la session de déverrouillage et active le bouton permettant de copier le JSON de session protégé (`EXTRA_IS_SENSITIVE`) dans le presse-papiers.
6. **Collez la session dans Termux (`miunlock-ng`)** : exécutez `miunlock-ng login` ou `miunlock-ng unlock` dans Termux et collez le JSON lorsque vous y êtes invité de manière interactive.
7. **Effacez la session** : une fois terminé, fermez/effacez la session depuis l'application afin de purger les cookies et les données temporaires de la WebView.

---

## Comment compiler `miunlock-auth-companion.apk` depuis le code source

Ni Gradle ni Android Studio ne sont nécessaires ; le script de compilation utilise directement les outils officiels du SDK Android (`aapt2`, `javac`, `d8`, `zipalign` et `apksigner`).

### Prérequis
- **JDK 17** (`JAVA_HOME` pointant vers votre installation JDK 17)
- **Android SDK** (`ANDROID_HOME` avec `platforms;android-34` et `build-tools;34.0.0`)

### Compiler et vérifier
```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion

# 1. Exécuter les tests unitaires de la politique de sécurité et de l'extracteur de session :
mkdir -p android-companion/build/test-classes
javac --release 11 -encoding UTF-8 -d android-companion/build/test-classes \
  android-companion/src/com/miunlockng/companion/SecurityPolicy.java \
  android-companion/src/com/miunlockng/companion/SessionExtractor.java \
  android-companion/tests/CompanionUnitTest.java
java -cp android-companion/build/test-classes CompanionUnitTest

# 2. Compiler, aligner, signer et vérifier l'APK :
./android-companion/build-apk.sh
```

L'APK généré et vérifié avec `apksigner verify --verbose` se trouve à :
`android-companion/build/miunlock-auth-companion.apk` (chemin ignoré par `.gitignore`), avec son empreinte **SHA-256** affichée dans la console.

---

## Client Python pour Termux et ordinateur (`miunlock-ng`)

Ce dépôt inclut également le client 100 % pur Python `miunlock-ng` permettant d'interagir avec l'appareil en mode Fastboot depuis Termux (Android + USB OTG) ou depuis un ordinateur (Linux, macOS et Windows).

### Installation sous Termux (Android + USB OTG)

1. Installez **Termux** et **Termux:API** depuis [F-Droid](https://f-droid.org/).
2. Clonez le dépôt et exécutez le script d'installation :

```bash
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh

# Installation interactive (demandera une confirmation explicite pour termux-adb/termux-fastboot) :
./setup.sh

# Ou en confirmant directement l'installation de termux-adb pour USB OTG :
./setup.sh --install-termux-adb
```

### Installation sur ordinateur (Linux, macOS et Windows)

Prérequis : **Python >= 3.9** et **`fastboot`** (`android-tools-fastboot` / `android-platform-tools`).

```bash
# Linux / macOS
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
chmod +x setup.sh
./setup.sh
source .venv/bin/activate
```

```powershell
# Windows (PowerShell)
git clone https://github.com/FreddyRamirez202/miunlock-auth-companion.git
cd miunlock-auth-companion
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

### Commandes principales de `miunlock-ng`

> **Avertissement** : le déverrouillage du bootloader **efface toutes les données de l'appareil** (réinitialisation d'usine). Effectuez une sauvegarde complète avant de continuer.

```bash
# 1. Valider votre numéro mobile international (UIT-T E.164, saisie interactive) :
miunlock-ng phone-check

# 2. Vérifier l'appareil connecté en mode Fastboot (Volume Bas + Alimentation) :
miunlock-ng device-info

# 3. Se connecter (recommandé : --method browser avec la session de MiUnlock Auth Companion) :
miunlock-ng login --region auto --method browser

# 4. Simulation sûre avant déverrouillage (vérifie l'éligibilité sans modifier le bootloader) :
miunlock-ng unlock --region auto --dry-run

# 5. Exécuter le déverrouillage officiel du bootloader :
miunlock-ng unlock --region auto
```

Options utiles :
- `--method {browser,credentials}` : méthode d'authentification (`browser` par défaut ; `credentials` pour une saisie interactive avec `getpass`).
- `--region {auto,global,europe,india,russia,china}` : serveur régional officiel de Xiaomi.
- `--dry-run` : vérifie l'éligibilité sur `/api/v3/ahaUnlock` tout en ignorant `fastboot stage` et `fastboot oem unlock`.
- `--debug` : sortie détaillée avec masquage automatique des mots de passe, jetons et numéros de téléphone.

### Gestion des erreurs Xiaomi courantes
- **Erreur `20041` (aucun numéro de téléphone vérifié)** : ouvrez `miunlock-auth-companion.apk` ou rendez-vous sur `https://account.xiaomi.com/pass/auth/security/home` pour associer et vérifier votre numéro mobile par SMS.
- **Erreur `20045` (incompatibilité de région)** : spécifiez la région correcte de votre compte via `--region` (`global`, `europe`, `india`, `russia`, `china`).

---

## Tests automatisés

```bash
pip install -e ".[dev]"
pytest -v
```

---

## Licence et attribution

- Distribué sous la **Apache License, Version 2.0**. Consultez [LICENSE](../LICENSE) et [NOTICE](../NOTICE) pour les mentions légales et d'attribution complètes.
