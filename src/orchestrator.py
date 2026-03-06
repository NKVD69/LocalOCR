import threading
from src.pdf_processor import PDFProcessor
from src.ocr_agent import OCRAgent

class Orchestrator:
    def __init__(self, log_callback=None, progress_callback=None, on_complete_callback=None):
        """
        Callbacks:
        - log_callback(message: str) -> Prints to UI log console
        - progress_callback(current: int, total: int) -> Updates UI progress bar
        - on_complete_callback(success: bool, result_text: str) -> Triggers when OCR finishes
        """
        self.pdf_processor = PDFProcessor()
        self.ocr_agent = OCRAgent()
        
        # Callbacks
        self.log = log_callback if log_callback else print
        self.update_progress = progress_callback if progress_callback else lambda c, t: None
        self.on_complete = on_complete_callback if on_complete_callback else lambda s, r: print("Done:", r)
        
        self.is_processing = False
        self.is_cancelled = False

    def cancel_processing(self):
        """Request the orchestrator to stop current processing."""
        if self.is_processing:
            self.is_cancelled = True
            self.log("⚠️ Demande d'annulation envoyée. Arrêt en cours...")

    def get_available_models(self):
        """Returns a list of available models from LMStudio."""
        if not self.ocr_agent.is_server_available():
            return []
        return self.ocr_agent.get_available_models()

    def process_pdf_async(self, target_path, model_name=None):
        if self.is_processing:
            self.log("⚠️ Traitement déjà en cours.")
            return
            
        self.is_processing = True
        self.is_cancelled = False
        
        # Run in a background thread to keep UI responsive
        thread = threading.Thread(target=self._process_workflow, args=(target_path, model_name))
        thread.daemon = True
        thread.start()

    def _process_workflow(self, target_path, model_name):
        results = {}
        try:
            # Step 0: Check server
            self.log("📡 Vérification de la connexion à LMStudio...")
            if not self.ocr_agent.is_server_available():
                self.log("❌ Erreur : Serveur LMStudio introuvable à l'adresse http://localhost:1234/v1")
                self.is_processing = False
                self.on_complete(False, "")
                return
            
            self.log("✅ Connexion à LMStudio établie.")

            import os
            import glob
            
            if os.path.isdir(target_path):
                pdf_files = glob.glob(os.path.join(target_path, "*.pdf"))
            else:
                pdf_files = [target_path]
                
            if not pdf_files:
                self.log("❌ Aucun fichier PDF trouvé.")
                self.is_processing = False
                self.on_complete(False, {})
                return

            if not model_name:
                model_name = self.ocr_agent.get_first_available_model()
            self.log(f"🤖 Utilisation du modèle : {model_name}")

            total_pdfs = len(pdf_files)
            
            for pdf_idx, pdf_path in enumerate(pdf_files):
                if self.is_cancelled:
                    break
                    
                self.log(f"📄 Traitement [{pdf_idx+1}/{total_pdfs}] : {os.path.basename(pdf_path)}...")
                images = self.pdf_processor.extract_images_from_pdf(pdf_path)
                total_pages = len(images)
                
                if total_pages == 0:
                    self.log(f"⚠️ {os.path.basename(pdf_path)} est vide.")
                    results[pdf_path] = ""
                    continue
                    
                extracted_text_chunks = []
                for idx, img in enumerate(images):
                    if self.is_cancelled:
                        self.log("🚫 Annulé par l'utilisateur.")
                        break
                        
                    page_num = idx + 1
                    self.log(f"⏳ Page {page_num}/{total_pages} en cours d'analyse...")
                    
                    text = self.ocr_agent.analyze_image(img, model_name)
                    extracted_text_chunks.append(f"--- Page {page_num} ---\n{text}\n")
                    
                    self.update_progress(page_num, total_pages, text=f"Doc {pdf_idx+1}/{total_pdfs} | Page {page_num}/{total_pages}")
                    self.log(f"✅ Page {page_num} terminée.")
                    
                results[pdf_path] = "\n".join(extracted_text_chunks)

            if self.is_cancelled:
                self.log("❌ Traitement interrompu.")
                self.on_complete(False, {})
            else:
                self.update_progress(100, 100, text="Terminé")
                self.log("🎉 Extraction terminée avec succès !")
                self.on_complete(True, results)

        except Exception as e:
            self.log(f"❌ Erreur critique lors du traitement : {e}")
            self.on_complete(False, {})
        finally:
            self.is_processing = False
