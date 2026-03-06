import customtkinter as ctk
from tkinter import filedialog, messagebox
from tkinterdnd2 import TkinterDnD, DND_FILES
import os
import json

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class Tk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class LocalOCRApp(Tk):
    def __init__(self, orchestrator):
        super().__init__()
        self.orchestrator = orchestrator
        
        self.title("LocalOCR - LMStudio Vision")
        self.geometry("800x600")
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        
        # Configure Drag and Drop
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.handle_drop)
        
        # Top Frame: Controls
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        self.top_frame.grid_columnconfigure(1, weight=1)
        
        self.btn_select_file = ctk.CTkButton(self.top_frame, text="Fichier PDF", command=self.select_file)
        self.btn_select_file.grid(row=0, column=0, padx=5, pady=10)
        
        self.btn_select_dir = ctk.CTkButton(self.top_frame, text="Dossier", command=self.select_dir)
        self.btn_select_dir.grid(row=0, column=1, padx=5, pady=10)
        
        self.lbl_file = ctk.CTkLabel(self.top_frame, text="Aucun élément sélectionné")
        self.lbl_file.grid(row=0, column=2, padx=10, pady=10, sticky="w")
        
        self.btn_start = ctk.CTkButton(self.top_frame, text="Lancer l'OCR", command=self.start_ocr, state="disabled")
        self.btn_start.grid(row=0, column=3, padx=10, pady=10)
        
        self.btn_cancel = ctk.CTkButton(self.top_frame, text="Arrêter", command=self.cancel_ocr, state="disabled", fg_color="red", hover_color="darkred")
        self.btn_cancel.grid(row=0, column=4, padx=10, pady=10)
        
        self.btn_check_lmstudio = ctk.CTkButton(self.top_frame, text="Vérifier LMStudio", command=self.check_lmstudio)
        self.btn_check_lmstudio.grid(row=1, column=0, columnspan=2, padx=10, pady=10)
        
        self.combo_model = ctk.CTkComboBox(self.top_frame, values=["Aucun modèle"], command=self.on_model_change)
        self.combo_model.grid(row=1, column=2, columnspan=2, padx=10, pady=10, sticky="ew")
        self.combo_model.set("Aucun modèle")
        
        # Middle Frame: Progress & Logs
        self.mid_frame = ctk.CTkFrame(self)
        self.mid_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")
        self.mid_frame.grid_columnconfigure(0, weight=1)
        
        self.progress_bar = ctk.CTkProgressBar(self.mid_frame)
        self.progress_bar.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.progress_bar.set(0)
        
        self.lbl_progress = ctk.CTkLabel(self.mid_frame, text="Prêt")
        self.lbl_progress.grid(row=0, column=1, padx=10, pady=10)
        
        # Bottom Frame: Results
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.bottom_frame.grid_rowconfigure(0, weight=1)
        self.bottom_frame.grid_columnconfigure(0, weight=1)
        
        self.txt_result = ctk.CTkTextbox(self.bottom_frame, font=("Consolas", 14))
        self.txt_result.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        self.export_ctrl_frame = ctk.CTkFrame(self.bottom_frame, fg_color="transparent")
        self.export_ctrl_frame.grid(row=1, column=0, padx=10, pady=10, sticky="e")
        
        self.combo_format = ctk.CTkComboBox(self.export_ctrl_frame, values=[".txt", ".docx", ".pdf"], width=80, command=self.on_format_change)
        self.combo_format.pack(side="left", padx=10)
        
        self.btn_export = ctk.CTkButton(self.export_ctrl_frame, text="Exporter", command=self.export_text, state="disabled")
        self.btn_export.pack(side="left")

        # Set callbacks in orchestrator
        self.orchestrator.log = self.log_message
        self.orchestrator.update_progress = self.update_progress
        self.orchestrator.on_complete = self.on_ocr_complete
        
        self.selected_path = None
        self.current_results = {}
        
        self.config_path = "config.json"
        self.load_config()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    if "format" in config:
                        self.combo_format.set(config["format"])
                    if "model" in config:
                        self.combo_model.set(config["model"])
            except Exception as e:
                self.log_message(f"Erreur de lecture de la configuration: {e}")

    def save_config(self):
        config = {
            "format": self.combo_format.get(),
            "model": self.combo_model.get()
        }
        try:
            with open(self.config_path, "w", encoding="utf-8") as f:
                json.dump(config, f)
        except Exception as e:
            self.log_message(f"Erreur d'écriture de la configuration: {e}")

    def on_model_change(self, value):
        self.save_config()

    def on_format_change(self, value):
        self.save_config()

    def check_lmstudio(self):
        self.btn_check_lmstudio.configure(state="disabled")
        try:
            models = self.orchestrator.get_available_models()
            if models:
                prev_model = self.combo_model.get()
                self.combo_model.configure(values=models)
                
                if prev_model in models:
                    self.combo_model.set(prev_model)
                else:
                    self.combo_model.set(models[0])
                    self.save_config()
                    
                messagebox.showinfo("Succès", f"LMStudio connecté.\n{len(models)} modèle(s) trouvé(s).")
            else:
                self.combo_model.configure(values=["Aucun modèle"])
                self.combo_model.set("Aucun modèle")
                self.save_config()
                messagebox.showerror("Erreur", "Impossible de se connecter à LMStudio ou aucun modèle n'est chargé.")
        finally:
            self.btn_check_lmstudio.configure(state="normal")

    def handle_drop(self, event):
        # Format the dropped path (strip curly braces often added by Windows Drag&Drop)
        dropped_path = event.data.strip('{}')
        
        if not os.path.exists(dropped_path):
            self.log_message("Lieu déposé invalide.")
            return

        if os.path.isdir(dropped_path):
            self.selected_path = dropped_path
            self.lbl_file.configure(text=os.path.basename(dropped_path) + " (Dossier)")
        elif dropped_path.lower().endswith(".pdf"):
            self.selected_path = dropped_path
            self.lbl_file.configure(text=os.path.basename(dropped_path))
        else:
            self.log_message("Format non supporté. Déposez un PDF ou un Dossier.")
            return
            
        self.btn_start.configure(state="normal")
        self.txt_result.delete("0.0", "end")
        self.progress_bar.set(0)
        self.lbl_progress.configure(text="Prêt")

    def select_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if file_path:
            self.selected_path = file_path
            self.lbl_file.configure(text=os.path.basename(file_path))
            self.btn_start.configure(state="normal")
            self.txt_result.delete("0.0", "end")
            self.progress_bar.set(0)
            self.lbl_progress.configure(text="Prêt")

    def select_dir(self):
        dir_path = filedialog.askdirectory(title="Sélectionner un dossier de PDF(s)")
        if dir_path:
            self.selected_path = dir_path
            self.lbl_file.configure(text=os.path.basename(dir_path) + " (Dossier)")
            self.btn_start.configure(state="normal")
            self.txt_result.delete("0.0", "end")
            self.progress_bar.set(0)
            self.lbl_progress.configure(text="Prêt")

    def start_ocr(self):
        if not self.selected_path:
            return
            
        self.btn_start.configure(state="disabled")
        self.btn_select_file.configure(state="disabled")
        self.btn_select_dir.configure(state="disabled")
        self.btn_export.configure(state="disabled")
        self.btn_check_lmstudio.configure(state="disabled")
        
        # Activer le bouton d'annulation
        self.btn_cancel.configure(state="normal")
        
        self.txt_result.delete("0.0", "end")
        self.progress_bar.set(0)
        
        selected_model = self.combo_model.get()
        if selected_model == "Aucun modèle":
            selected_model = None
            
        self.orchestrator.process_pdf_async(self.selected_path, selected_model)

    def cancel_ocr(self):
        self.btn_cancel.configure(state="disabled")
        self.orchestrator.cancel_processing()

    def log_message(self, message):
        def append_log():
            self.txt_result.insert("end", message + "\n")
            self.txt_result.see("end")
        self.after(0, append_log)

    def update_progress(self, current, total, text=None):
        def set_prog():
            pct = current / total if total > 0 else 0
            self.progress_bar.set(pct)
            self.lbl_progress.configure(text=text if text else f"{current}/{total}")
        self.after(0, set_prog)

    def on_ocr_complete(self, success, results_dict):
        def complete():
            self.btn_start.configure(state="normal")
            self.btn_select_file.configure(state="normal")
            self.btn_select_dir.configure(state="normal")
            self.btn_check_lmstudio.configure(state="normal")
            self.btn_cancel.configure(state="disabled")
            
            if success:
                self.current_results = results_dict
                self.txt_result.delete("0.0", "end")
                
                # Construit le texte d'aperçu
                display_text = ""
                for p, text in results_dict.items():
                    display_text += f"=== {os.path.basename(p)} ===\n{text}\n\n"
                    
                self.txt_result.insert("end", display_text)
                self.btn_export.configure(state="normal")
                messagebox.showinfo("Succès", f"Extraction de {len(results_dict)} document(s) terminée.")
            else:
                self.current_results = {}
                messagebox.showerror("Erreur", "Une erreur s'est produite. Consultez les logs pour plus de détails.")
        self.after(0, complete)

    def save_file_content(self, file_path, text_content):
        import markdown
        
        # Convert format to HTML so markdown/HTML tables and formatting are compiled
        html_content = markdown.markdown(text_content, extensions=['tables'])
        
        if file_path.lower().endswith('.docx'):
            import docx
            from htmldocx import HtmlToDocx
            doc = docx.Document()
            parser = HtmlToDocx()
            try:
                parser.add_html_to_document(html_content, doc)
            except Exception as e:
                # Fallback to direct text if HTML parsing crashes due to malformed LLM HTML
                self.log_message(f"Warning: HTML parsing failed for DOCX ({e}), falling back to raw text.")
                doc = docx.Document()
                for line in text_content.splitlines():
                    if line.strip() == "":
                        doc.add_paragraph()
                    else:
                        doc.add_paragraph(line)
            doc.save(file_path)
        elif file_path.lower().endswith('.pdf'):
            from xhtml2pdf import pisa
            # Wrap in basic HTML structure to ensure proper charset encoding in PDF
            pdf_html = f"<html><head><meta charset='utf-8'><style>body {{ font-family: Helvetica, sans-serif; }} table {{ border-collapse: collapse; width: 100%; }} th, td {{ border: 1px solid black; padding: 5px; }}</style></head><body>{html_content}</body></html>"
            with open(file_path, "w+b") as result_file:
                status = pisa.CreatePDF(pdf_html, dest=result_file)
                if status.err:
                    self.log_message(f"Error compiling PDF: {status.err}")
        else:
            normalized_text = os.linesep.join(text_content.splitlines())
            with open(file_path, "w", encoding="utf-8", newline="") as f:
                f.write(normalized_text)

    def export_text(self):
        if not self.current_results:
            return
            
        fmt = self.combo_format.get()
        file_types = {
            ".txt": [("Fichier Texte", "*.txt")],
            ".docx": [("Document Word", "*.docx")],
            ".pdf": [("Fichier PDF", "*.pdf")]
        }
        
        if len(self.current_results) == 1:
            pdf_path, text = list(self.current_results.items())[0]
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
            
            file_path = filedialog.asksaveasfilename(
                initialfile=base_name,
                defaultextension=fmt,
                filetypes=file_types[fmt]
            )
            if file_path:
                try:
                    self.save_file_content(file_path, text)
                    messagebox.showinfo("Export", "Fichier sauvegardé avec succès.")
                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de la sauvegarde : {e}")
        else:
            dir_path = filedialog.askdirectory(title="Choisir le dossier d'export pour le lot")
            if dir_path:
                success_count = 0
                for pdf_path, text in self.current_results.items():
                    base_name = os.path.splitext(os.path.basename(pdf_path))[0]
                    save_path = os.path.join(dir_path, base_name + fmt)
                    try:
                        self.save_file_content(save_path, text)
                        success_count += 1
                    except Exception as e:
                        self.log_message(f"Erreur d'export pour {base_name}: {e}")
                messagebox.showinfo("Export", f"{success_count} fichier(s) sauvegardé(s) dans le dossier.")
