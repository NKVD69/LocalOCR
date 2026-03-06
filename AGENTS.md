# Configuration des Agents pour LocalOCR

Ce document définit les rôles et responsabilités des différents agents (ou modules) impliqués dans le développement et l'exécution de l'outil de reconnaissance optique de caractères (OCR) basé sur un LLM local.

## 1. Agent de Traitement PDF (PDF Processor)
**Rôle :** Gérer l'ingestion, le découpage et la préparation des fichiers PDF.
**Responsabilités :**
- Charger les fichiers PDF sélectionnés par l'utilisateur.
- Convertir les pages du PDF en images (rasterization) avec une résolution optimale (ex: 300 DPI) pour faciliter la reconnaissance par le LLM.
- Gérer les erreurs liées aux fichiers corrompus, protégés par mot de passe ou illisibles.

## 2. Agent OCR (Vision LLM Interface)
**Rôle :** Interagir avec l'API locale de LMStudio pour extraire le texte des images.
**Responsabilités :**
- Préparer les images (encodage en base64) pour l'envoi au modèle de vision-langage.
- Construire les requêtes API (format compatible OpenAI) pointant vers le serveur local LMStudio (généralement `http://localhost:1234/v1`).
- Gérer le prompt système pour forcer le LLM à extraire fidèlement le texte sans hallucinations ni commentaires.
- Traiter, nettoyer et formater la réponse générée.

## 3. Agent Interface Utilisateur (Windows UI)
**Rôle :** Fournir une interface graphique de bureau fluide et intuitive.
**Responsabilités :**
- Permettre l'importation de fichiers PDF (Bouton d'exploration et fonction de Glisser-Déposer / Drag & Drop).
- Afficher la progression du traitement (barre de chargement, compteur de pages, logs en temps réel).
- Présenter les résultats de l'OCR avec des options pour éditer, copier, ou exporter le texte (vers `.txt`, `.md`, ou `.docx`).
- Informer l'utilisateur de l'état du serveur LMStudio (connecté/déconnecté).

## 4. Agent Orchestrateur (Workflow Manager)
**Rôle :** Coordonner les opérations entre l'Interface, le Traitement PDF et le LLM.
**Responsabilités :**
- Piloter le pipeline de bout en bout : Fichier -> Images -> Requêtes LLM -> Agrégation -> Affichage.
- Gérer l'exécution asynchrone (multithreading) pour éviter que l'interface graphique ne fige pendant que le LLM génère du texte.
- Assembler les textes fractionnés des différentes pages en un document cohérent.
