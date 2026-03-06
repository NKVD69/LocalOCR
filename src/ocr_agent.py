import base64
import io
import requests
from openai import OpenAI
from PIL import Image

class OCRAgent:
    def __init__(self, base_url="http://localhost:1234/v1", api_key="lm-studio"):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.base_url = base_url
    
    def is_server_available(self):
        """Check if LMStudio local server is reachable."""
        try:
            response = requests.get(f"{self.base_url}/models", timeout=3)
            return response.status_code == 200
        except:
            return False

    def get_first_available_model(self):
        """Fetches the first loaded model name in LMStudio."""
        try:
            models = self.client.models.list()
            if models.data:
                return models.data[0].id
            return "local-model"
        except:
            return "local-model"

    def get_available_models(self):
        """Fetches all loaded model names in LMStudio."""
        try:
            models = self.client.models.list()
            if models.data:
                return [m.id for m in models.data]
            return []
        except:
            return []

    def pil_to_base64(self, img: Image.Image) -> str:
        """Encodes a PIL Image to a base64 string."""
        buffered = io.BytesIO()
        # Convert to RGB if needed to save as JPEG
        if img.mode != "RGB":
            img = img.convert("RGB")
        img.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode("utf-8")

    def analyze_image(self, image: Image.Image, model_name=None) -> str:
        """Sends the image to the Vision LLM and returns the extracted text."""
        if not model_name:
            model_name = self.get_first_available_model()

        base64_image = self.pil_to_base64(image)

        system_prompt = (
            "Tu es un expert en OCR de très haute précision. Ton unique tâche est d'extraire tout le "
            "texte lisible sur l'image fournie. Rédige uniquement le texte extrait. N'ajoute aucune "
            "explication, aucune introduction, et aucun formatage MarkDown non présent sur l'image."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Extrais le texte de cette image."},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]

        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=0.0
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise RuntimeError(f"OCR Error: {e}")
