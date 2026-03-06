import fitz  # PyMuPDF
from PIL import Image
import io

class PDFProcessor:
    def __init__(self, dpi=300):
        self.dpi = dpi
        self.zoom = dpi / 72.0
        self.mat = fitz.Matrix(self.zoom, self.zoom)

    def extract_images_from_pdf(self, pdf_path):
        """
        Extracts each page from the PDF as a PIL Image.
        Returns a list of PIL Images.
        """
        images = []
        try:
            doc = fitz.open(pdf_path)
            for page_num in range(len(doc)):
                page = doc.load_page(page_num)
                pix = page.get_pixmap(matrix=self.mat)
                
                # Convert Pixmap to PIL Image
                # We save it to bytes then load it to Pillow to avoid complex array manipulation
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                images.append(img)
            
            doc.close()
            return images
        except Exception as e:
            raise RuntimeError(f"Failed to process PDF: {e}")
