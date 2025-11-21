import os
import google.generativeai as genai
from PIL import Image
import io
import json
import pdf2image

class VisionEngine:
    def __init__(self):
        api_key = os.environ.get("GEMINI_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(
                model_name="gemini-2.0-flash",
                generation_config={"response_mime_type": "application/json"}
            )
        else:
            print("Warning: GEMINI_API_KEY not found for VisionEngine.")
            self.model = None

    def extract_from_image(self, file_bytes: bytes, content_type: str) -> dict:
        if not self.model:
            raise ValueError("Vision Engine not initialized (Missing API Key)")

        images = []
        try:
            if "pdf" in content_type:
                # Convert PDF to images (first page only for now)
                images = pdf2image.convert_from_bytes(file_bytes, first_page=1)
            else:
                # Load image directly
                images = [Image.open(io.BytesIO(file_bytes))]
        except Exception as e:
            raise ValueError(f"Failed to process image/pdf: {str(e)}")

        if not images:
            raise ValueError("No images extracted")

        prompt = """
        Extract structured data from this invoice/bank statement. 
        Return JSON with standard keys: 
        - date (YYYY-MM-DD)
        - invoice_no
        - vendor_name
        - gstin
        - total_amount (float)
        - narration (description of goods/services)
        
        If it's a table, return a list of rows in a 'preview_data' key, where each row has the above fields.
        If it's a single invoice, return a single object but wrapped in a list under 'preview_data'.
        """

        try:
            response = self.model.generate_content([prompt, images[0]])
            return json.loads(response.text)
        except Exception as e:
            raise ValueError(f"Gemini Vision failed: {str(e)}")
