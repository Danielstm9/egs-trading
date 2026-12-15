# Plateforme de pilotage du négoce · Phase 0 : cadrage

Statut : **en attente de validation écrite de Daniel**. Aucun code applicatif n'est écrit avant cette validation.

Ce document ne contient volontairement aucun nom de client, de fournisseur, aucun prix ni aucune adresse e-mail : le dépôt qui l'héberge est public.

---

## 1. Ce que j'ai lu de l'existant

| Élément | Constat | Conséquence |
| --- | --- | --- |
| Dépôt `egs-trading` | Site vitrine statique (HTML, CSS, GSAP, formulaire PHP). **Dépôt public.** | La plateforme ne peut pas vivre ici : prix d'achat, marges et contacts seraient exposés. Il faut un dépôt **privé** séparé (question 1). |
| Feuille « Suivi des offres » | 14 colonnes conformes au cahier des charges, une seule ligne d'exemple. | Import trivial, mais pas d'historique réel à reprendre. |
| Feuille « Offres » (modifiée aujourd'hui) | Même structure sans en-têtes, une ligne de test. | Probablement la feuille réellement pilotée par le script. À confirmer. |
| Classeur « Pilotage offres GMS » (plusieurs copies) | Onglets Fournisseurs, Acheteurs, Template produit (19 colonnes), Historique envois, Listes de valeurs. | Le meilleur point de départ pour le schéma produit et les listes (catégories, types d'acheteur, statuts, incoterms, pays). Une dizaine de contacts acheteurs, **sans e-mails**. |
| Suivi des deals (commissions) | Modèle N°, fournisseur, client, commission estimée et confirmée, n° de facture, statut. Vide. | Alimente le module 13 et l'entité Commission. |
| Suivi de commandes d'un client | Quelques commandes réelles 2026 : date, produits multiples par ligne, quantités en palettes, prix unitaire, statut, n° de facture. | Bon jeu de test pour Commande, Paiement et mémoire des prix. Montre des cellules multi-produits à découper. |
| Tableau de prix multi-origines | Prix unitaires par origine, format et saveur. | Premières données de la mémoire des prix. |
| Script Apps Script trouvé | Un seul script autonome, sans rapport avec l'envoi : il corrige un nom d'enseigne et une formule dans un onglet de commissions. | **Le script d'envoi et de relance J+3 / J+7 n'est pas accessible** : il est sans doute lié à la feuille. J'en ai besoin (question 2). |

---

## 2. Questions, en une seule fois

### A. Décisions bloquantes avant de coder

1. **Dépôt.** Le dépôt `egs-trading` est public. Je propose de créer un dépôt privé `egs-pilotage` pour la plateforme et de laisser ici le site vitrine. D'accord ?
2. **Script d'envoi.** Peux-tu ouvrir la feuille de suivi, menu Extensions > Apps Script, et me coller le code (ou me dire quelle feuille le porte) ? Je dois reproduire exactement ses règles avant de le remplacer.
3. **Mode de marge par défaut.** 7 % s'entend-il :
   - a) sur le prix de vente : PV = PA / (1 − 0,07), soit 100 € → 107,53 € ;
   - b) en majoration du prix d'achat : PV = PA × 1,07, soit 100 € → 107,00 €.
4. **Arrondis commerciaux.** Arrondi au centime supérieur, au 0,5 centime, au 0,05 € ? Par unité, par carton ou par palette ? Le prix affiché au client est-il par unité, par carton ou les deux ?
5. **Feuille de référence.** Laquelle des feuilles fait foi : « Suivi des offres », « Offres », ou l'une des copies de « Pilotage offres GMS » ? Les autres copies peuvent-elles être ignorées ?

### B. Sociétés émettrices

6. Pour EGS Trading, LVL Distribution et Mimosa Advisory : raison sociale, forme juridique, SIREN ou numéro serbe (PIB / MB), TVA, adresse, téléphone, signature, mentions légales et logo.
7. LVL Distribution : quelle structure juridique porte cette marque ? Le compte Gmail est-il un Gmail gratuit (plafond d'envoi ~500/jour, risque de blocage en prospection) ou un Workspace ?
8. Mimosa Advisory envoie-t-il depuis une boîte dédiée ? Laquelle ?

### C. Données

9. **10 vraies offres fournisseurs** de formats variés (PDF texte, PDF scanné, Excel, Numbers, photo, corps de mail), en français, anglais et serbe. Elles serviront de jeu de test anonymisé. Où les déposer : un dossier Drive dédié ?
10. **Liste clients.** Les acheteurs dans « Pilotage offres GMS » n'ont pas d'e-mail. Existe-t-il une autre liste (Lusha, export CRM, carnet Gmail) avec e-mails ? Combien de contacts au total ?
11. **Champs obligatoires d'une offre fournisseur.** Ma proposition : produit, EAN unité, conditionnement (unités/carton, cartons/palette), prix d'achat, devise, incoterm et lieu de chargement, quantité disponible, DLC/DDM. Ajouter ou retirer ?
12. **DLC courte.** À partir de combien de jours restants l'outil doit-il avertir ? Un seuil général, puis par client ?

### D. Transport, conformité, financement

13. Quels transporteurs utilises-tu, sur quels trajets, et as-tu des grilles ou des devis récents à importer ?
14. Exigences des grands clients : DLC restante minimale, étiquetage français obligatoire, documents (fiche technique, certificat d'authenticité, origine).
15. Comment sont financés tes deals aujourd'hui (fournisseur, investisseur, trésorerie) et quelles règles de partage de marge appliques-tu avec tes partenaires ?
16. Commissions : sur quelle base (pourcentage du CA, montant par palette, par camion, forfait) ?

### E. Cadre et usage

17. Budget mensuel acceptable pour l'hébergement et l'API Claude (voir estimation section 4) ?
18. Qui d'autre utilisera l'outil, et quand : partenaires, assistant, clients (portail) ?
19. Canaux d'arrivée des offres par ordre d'importance : mail, WhatsApp, Drive, autre ? Les offres arrivent-elles sur ds@egs-trading.fr (OVH), sur un Gmail, ou les deux ? Pour l'ingestion par mail OVH, il faut lire la boîte en IMAP.
20. Possèdes-tu déjà un compte WhatsApp Business API (Meta) ou seulement l'application WhatsApp Business ?
21. Durées de conservation souhaitées : contacts prospects sans réponse, offres, pièces de deal (je propose 3 ans pour les prospects inactifs, 10 ans pour les pièces comptables).

---

## 3. Schéma de données proposé

PostgreSQL. Montants en `numeric(18,6)` (des prix comme 0,418 €/unité exigent plus de 2 décimales), devise ISO sur chaque montant, aucune valeur flottante. Chaque table porte `id` (UUID), `created_at`, `updated_at`, `created_by`. Suppression logique (`deleted_at`) partout sauf audit.

### Référentiels

| Table | Champs clés | Relations |
| --- | --- | --- |
| `issuing_company` | nom, forme juridique, identifiant légal (SIREN ou PIB/MB), TVA, adresse, téléphone, signature, mentions légales, logo, couleurs | 1-n `mailbox` |
| `mailbox` | adresse, type (smtp_ovh, gmail_api), plafond quotidien, montée en charge, référence du secret (jamais le secret) | appartient à `issuing_company` |
| `product` | EAN unité, EAN carton, marque, désignation, catégorie, format (valeur + unité), unités/carton, cartons/palette, poids, langues d'étiquette | catalogue maître |
| `supplier` | nom, pays, TVA, identifiant registre, date de création, score fiabilité (vert/orange/rouge) + raisons, conditions de paiement | 1-n `supplier_offer`, contacts |
| `customer` | enseigne, type (GMS, grossiste, déstockage, cash & carry, export), pays, catégories, langue, conditions de paiement, limite d'encours, solvabilité | 1-n `contact`, `compliance_rule` |
| `contact` | prénom, nom, fonction, e-mail, téléphone, langue, statut (actif, à relancer, ne pas contacter), désinscrit le, source (feuille, Lusha, manuel) | appartient à `customer` ou `supplier` |
| `suppression_list` | e-mail ou domaine, motif, date | vérifiée avant tout envoi |

### Flux d'offres

| Table | Champs clés | Relations |
| --- | --- | --- |
| `document` | type, nom, mime, empreinte SHA-256, chemin S3, source (gmail, drive, upload, whatsapp, imap), date de réception | polymorphe : rattachable à toute entité |
| `supplier_offer` | fournisseur, date, validité, devise, incoterm, lieu de chargement, conditions de paiement, statut de complétude, statut (reçue, à compléter, prête, archivée) | document source, 1-n `offer_line` |
| `offer_line` | produit, quantité min et disponible, unité de quantité, prix d'achat (unité, carton, palette), DLC/DDM, origine, langues d'étiquette | appartient à `supplier_offer`, liée à `product` |
| `extracted_field` | ligne, nom du champ, valeur brute, valeur normalisée, confiance, référence source (document, page, cellule, extrait de texte), saisi à la main oui/non | justifie chaque valeur de `offer_line` |
| `validation_issue` | objet, champ, gravité (bloquant, avertissement), code, message, résolu le, résolu par | issue du contrôle de complétude |
| `customer_offer` | ligne d'offre, client, mode de marge, taux, prix de vente, prix rendu, marge brute et nette, devise, validité, statut | issue de `offer_line`, liée à `transport_quote` |
| `outbound_message` | offre client, contact, boîte, objet, corps, PDF, statut (brouillon, validé, en file, envoyé, échec), validé par, validé le, envoyé le, message-id | relances J+3 et J+7 en `follow_up` |
| `inbound_message` | canal, expéditeur, contenu, pièces jointes, classement IA (intéressé, info, négociation, refus, hors sujet), injection détectée oui/non | lié à contact, fournisseur ou deal ; stoppe les relances |

### Deal, logistique, argent

| Table | Champs clés | Relations |
| --- | --- | --- |
| `deal` | référence (D-AAAA-NNN), statut pipeline, société porteuse, marge prévue, marge réalisée | relie offre fournisseur, offres clients, commande, financement |
| `order` / `delivery` | quantités, dates, transporteur, lieu, documents (CMR, BL) | appartient à `deal` |
| `carrier`, `transport_lane`, `transport_quote` | trajet, transporteur, coût par camion et par palette, poids max, palettes max, délai, validité, source | utilisé par `customer_offer` et `deal` |
| `financing_tranche` | source (fournisseur, investisseur, trésorerie, affacturage, crédoc…), montant, décaissement, remboursement, coût (taux, frais ou part de marge), garanties, statut | rattachée à `deal` ; **schéma isolé `finance`** |
| `partner` | nom, type (investisseur, partenaire, apporteur), règles de partage par défaut | participe à `financing_tranche`, `commission` |
| `payment` | sens (entrant, sortant), montant, échéance, date réelle, statut, n° de facture | rattaché à `deal` ; aucun ordre de paiement émis |
| `commission` | bénéficiaire, base (% CA, €/palette, forfait), montant, statut (estimée, confirmée, payée) | rattachée à `deal` |
| `price_history` | produit, côté (achat, vente), fournisseur ou client, prix, devise, unité, date, origine de la donnée | alimente mémoire des prix et alertes |

### Transverse

| Table | Champs clés | Relations |
| --- | --- | --- |
| `rule` | type (marge, conformité, plafond d'envoi, DLC minimale), paramètres JSON validés, portée (global, société, client, produit, catégorie), priorité | résolue du plus spécifique au plus général |
| `compliance_rule` | client ou pays, DLC restante minimale, étiquetage FR, documents requis | vérifiée avant envoi |
| `audit_event` | acteur, action, type et id d'objet, avant, après, horodatage, hash chaîné avec l'événement précédent | **ajout seul** : droits UPDATE/DELETE retirés au niveau base |
| `app_user` / `role` | Google ID, rôle (admin, partenaire, client) | les clients ne lisent que des vues sans prix d'achat ni marge |

Diagramme et DDL détaillés livrés au début de la phase 1, une fois ce tableau validé.

---

## 4. Stack proposée

**En trois lignes.** Un monolithe Next.js en TypeScript sur PostgreSQL géré couvre l'interface, l'API et les modules avec une seule base de code, installable sur téléphone. Les tâches longues (lecture de fichiers, extraction IA, envois, relances) passent par une file de jobs idempotents avec reprise automatique. Un petit service Python lit les PDF, scans, Excel et Numbers, parce que ses bibliothèques sont nettement plus fiables que leurs équivalents JavaScript.

| Brique | Choix | Raison |
| --- | --- | --- |
| Application | Next.js (App Router), TypeScript strict, Tailwind, PWA | une interface Mac et téléphone |
| Base | Supabase PostgreSQL, région Francfort | géré, sauvegardes quotidiennes, stockage S3 inclus, UE pour le RGPD |
| Accès base | Drizzle ORM, migrations SQL versionnées | SQL lisible, pas de magie |
| Validation | Zod partout (entrées, sorties IA, règles) | une donnée non conforme est rejetée, jamais devinée |
| Jobs | Inngest | idempotence, reprises, planification J+3 / J+7, mode pas à pas, offre gratuite suffisante au départ |
| IA | API Claude, sorties structurées validées par schéma, cache de prompts ; modèle le plus puissant pour l'extraction, modèle rapide pour le classement | coût maîtrisé, précision là où elle compte |
| Lecture de fichiers | Service Python (FastAPI) : pdfplumber, OCR (Tesseract ou vision Claude sur les scans), openpyxl, numbers-parser | fiabilité |
| Envoi | Nodemailer en SMTP direct sur pro3.mail.ovh.net:587 pour ds@egs-trading.fr ; Gmail API pour LVL | pas d'alias Gmail |
| Auth | Auth.js avec Google, liste blanche d'adresses, rôles | un utilisateur au départ |
| PDF | rendu HTML vers PDF (Playwright) aux couleurs de chaque société | |
| Tests | Vitest (calculs, règles), jeu d'évaluation d'extraction sur vraies offres anonymisées, Playwright (parcours) | aucune régression |
| Hébergement | Vercel (région Paris) + Supabase + Railway ou Fly.io pour Python | |

**Estimation mensuelle**, à confirmer : Vercel Pro 20 $, Supabase Pro 25 $, service Python 5 à 10 $, Inngest 0 $ au départ, API Claude 20 à 80 $ selon le volume d'offres. Soit **environ 70 à 135 $ par mois**. Une version plus économique (Supabase gratuit, Vercel Hobby) tient autour de 30 $ mais sans sauvegardes quotidiennes garanties : je la déconseille pour un outil de production.

**Sécurité dès la phase 1.** Secrets uniquement en variables d'environnement, `.env.example` sans valeur, analyse des secrets en CI, données des prix d'achat et du module finance inaccessibles aux rôles non admin par politiques de sécurité au niveau des lignes (RLS), tout contenu externe passé à l'IA encadré comme donnée avec détection d'instructions injectées.

---

## 5. Plan de livraison

| Phase | Contenu | Critère d'acceptation |
| --- | --- | --- |
| 0. Cadrage | Ce document | Validation écrite |
| 1. De l'offre au tableau | Squelette, auth, schéma, audit, téléversement web et libellé Gmail, service Python, extraction Claude avec confiance et source par champ, contrôle de complétude, saisie manuelle, brouillon de mail fournisseur, calcul de marge avec simulateur, export Excel | 10 vraies offres : ≥ 95 % de champs justes, 100 % des manques signalés, aucun prix inventé |
| 2. Clients et envoi | Import feuilles et Lusha, matching avec score et raison, modèles d'offres, PDF, écran de validation, file d'envoi plafonnée, relances J+3 / J+7, classement des réponses, désinscriptions | 30 offres envoyées après validation, relances stoppées à la réponse, désinscriptions respectées |
| 3. Prix rendu et financement | Transport, remplissage camion, groupage, prix rendu, tranches de financement, BFR, plan de trésorerie 12 semaines, partage de marge | 5 deals réels à moins de 1 % de ton calcul |
| 4. Sécurité commerciale | Conformité, anti-fraude (VIES, registres), radar, mémoire des prix | une offre douteuse réelle signalée, une opportunité sous le marché alertée |
| 5. Pilotage et portail | Pipeline, portail client, WhatsApp et voix, brief du matin | envoi complet depuis le téléphone en moins d'une minute |
| 6. Durcissement | Restauration de sauvegarde, rôles, documentation, supervision | restauration démontrée, aucun secret dans le dépôt |

**Première étape de la phase 1 après validation** : dépôt privé, squelette Next.js, schéma et migrations, journal d'audit, tests du calcul de marge écrits d'abord. Puis extraction sur tes 10 offres.

**Ce que je ne fais jamais sans ton accord explicite** : envoi réel, paiement, suppression de données. En développement, tout envoi part vers des adresses de test.
