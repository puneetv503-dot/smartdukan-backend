import os
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from PIL import Image
import io
import json

app = FastAPI()

# CORS Middleware: Isse aapka mobile app ya website is backend se bina kisi error ke baat kar payegi
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Gemini Client Setup (API Key hum server par set karenge, code me likhne ki zaroorat nahi)
API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY)

@app.get("/")
def home():
    return {"status": "SmartDukan AI Backend Live Hai!"}

@app.post("/scan-bill")
async def scan_bill(file: UploadFile = File(...)):
    try:
        # 2. Mobile se aayi photo ko read karna
        image_data = await file.read()
        bill_image = Image.open(io.BytesIO(image_data))
        
        # 3. AI ko bilkul saaf instruction (Prompt) dena taki wo JSON format me data de
        prompt = """
        Aap ek expert accountant hain. Is invoice/bill ki photo ko dhyan se dekhiye. 
        Isme jitne bhi products hain, unka Name, Rate, Quantity, aur Expiry Date extract kariye.
        Mujhe output sirf aur sirf ek saaf JSON array ke format me chahiye, bina kisi extra text ya markdown block (```json) ke.
        Format aisa hona chahiye:
        [
          {"item": "Maggi 2-Min", "rate": 14, "qty": 5, "expiry": "12/2026"},
          {"item": "Lux Soap", "rate": 35, "qty": 2, "expiry": "N/A"}
        ]
        """
        
        # 4. Gemini 2.5 Flash model se data nikalwana
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=[bill_image, prompt]
        )
        
        # 5. AI se mile data ko clean karke JSON me badalna
        clean_text = response.text.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text.replace("```json", "").replace("```", "").strip()
            
        result_json = json.loads(clean_text)
        return {"status": "success", "products": result_json}
        
    except Exception as e:
        return {"status": "error", "message": str(e)}