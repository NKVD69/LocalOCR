---
name: Développement LocalOCR
description: Instructions, bibliothèques recommandées et bonnes pratiques pour le développement de l'outil OCR local avec LMStudio et application Windows.
---

# Compétences et Instructions de Développement : LocalOCR

Ce document rassemble les connaissances techniques, les bibliothèques de choix et les directives pour guider les Agents (et le développement) de l'application LocalOCR.

## 1. Architecture et Stack Technique
- **Langage :** Python 3.10 ou supérieur.
- **Paradigme :** Code modulaire et orienté objet pour séparer l'interface graphique de la logique métier.
- **Environnement :** Isolation avec `venv` contenant les dépendances de base listées dans `requirements.txt`.

## 2. Traitement des Fichiers PDF (PDF to Image)
- **Bibliothèque recommandée :** `PyMuPDF` (import `fitz`).
  - *Pourquoi ?* Très rapide, de haute qualité, et ne nécessite pas l'installation laborieuse d'outils externes (comme Poppler sur Windows), au contraire de `pdf2image`.
- **Bonnes pratiques :**
  - Convertir chaque page en PNG ou JPEG.
  - Définir une matrice d'échelle lors du rendu pour atteindre une qualité s'approchant de 300 DPI (`zoom = 300 / 72`).

## 3. Interaction avec le LLM (LMStudio)
- **Modèle requis :** L'utilisateur doit charger un modèle "Vision" (Multimodal) dans LMStudio (par exemple Qwen-VL, LLaVA, ou Phi-3-Vision).
- **Communication :** Utiliser la librairie standard `openai` de Python configurée pour pointer en local.
  ```python
  from openai import OpenAI
  client = OpenAI(base_url="http://localhost:1234/v1", api_key="lm-studio")
  ```
- **Prompting pour OCR :**
  - Prompt Système suggéré : *"Tu es un expert en OCR de très haute précision. Ton unique tâche est d'extraire tout le texte lisible sur l'image fournie. Rédige uniquement le texte extrait. N'ajoute aucune explication, aucune introduction, et aucun formatage MarkDown non présent sur l'image."*

## 4. Application Bureautique (Windows UI)
- **Bibliothèque recommandée :** `CustomTkinter` ou `PyQt6`.
  - *CustomTkinter* : Plus simple à implémenter pour un design moderne (Dark mode natif, coins arrondis) en un minimum de temps.
  - *PyQt6* : Plus puissant s'il y a besoin d'options complexes.
- **Multithreading :**
  - **Critique :** Toutes les opérations liées au PDF et surtout les appels API vers LMStudio doivent s'exécuter dans des Threads (ex: `threading.Thread`) pour ne pas bloquer la boucle principale (`mainloop()`) de l'interface.

## 5. Gestion des Erreurs et Robustesse
- **Vérification du serveur :** Avant de lancer l'OCR, l'outil doit faire un test (ping ou list models) sur l'URL de LMStudio pour s'assurer que le serveur local est actif.
- **Limites matérielles :** Traiter les pages une par une (séquentiellement) pour ne pas saturer la VRAM de la carte graphique lors de l'inférence locale.
