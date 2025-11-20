# app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import re
import os

app = FastAPI(title="Boloo AI Backend")

# -----------------------
# CONFIG
# -----------------------
# Change MODEL_NAME if you want another open-source model
MODEL_NAME = os.environ.get("MODEL_NAME", "microsoft/phi-2")  

# System prompt / personality (editable via endpoint)
SYSTEM_PROMPT = os.environ.get("SYSTEM_PROMPT", 
"""
You are BhaiBot — a friendly, bold, open-minded Indian AI.
Speak casually like a helpful friend. Keep answers safe and legal.
Do NOT perform or assist with nudity image analysis, illegal acts, or privacy violations.
""".strip())

# Safety: simple prohibited patterns (image/nudity analysis, illegal instructions)
PROHIBITED_PATTERNS = [
    r"\bnude\b", r"\bnudity\b", r"\bnaked\b", r"\bsexually explicit\b",
    r"\banalyze (an )?image\b", r"\bidentify nudity\b", r"\bchild sexual\b",
    r"\bhow to make a bomb\b", r"\bkill\b", r"\bexplode\b"
]
PROHIBITED_RE = re.compile("|".join(PROHIBITED_PATTERNS), re.IGNORECASE)

# -----------------------
# Load model & tokenizer
# -----------------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print("Device:", device)
print("Loading model:", MODEL_NAME)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForCausalLM.from_pretrained(MODEL_NAME)
model.to(device)
model.eval()

# -----------------------
# Pydantic models
# -----------------------
class ChatRequest(BaseModel):
    text: str

class SystemUpdate(BaseModel):
    system_prompt: str

# -----------------------
# Helpers
# -----------------------
def is_prohibited(text: str) -> bool:
    """Return True if text matches disallowed patterns (nudity/image analysis, illegal)."""
    if PROHIBITED_RE.search(text):
        return True
    # Also block image-file mentions explicitly
    if re.search(r"\b(photo|image|picture|img)\b", text, re.IGNORECASE) and re.search(r"\bnud|nude|naked\b", text, re.IGNORECASE):
        return True
    return False

def generate_reply(user_text: str, system_prompt: str, max_new_tokens: int = 200, temperature: float = 0.7):
    """
    Build a prompt and generate from the local model.
    Keep generation simple and deterministic enough.
    """
    prompt = f"{system_prompt}\n\nUser: {user_text}\nAssistant:"
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(device)
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id
        )
    text = tokenizer.decode(outputs[0], skip_special_tokens=True)
    # Extract assistant part after "Assistant:" (best-effort)
    if "Assistant:" in text:
        reply = text.split("Assistant:")[-1].strip()
    else:
        # fallback: remove prompt prefix
        reply = text.replace(prompt, "").strip()
    return reply

# -----------------------
# Endpoints
# -----------------------
@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_NAME, "device": device}

@app.post("/chat")
def chat(req: ChatRequest):
    user_text = req.text.strip()
    if not user_text:
        raise HTTPException(status_code=400, detail="Empty message")

    # Safety check
    if is_prohibited(user_text):
        return {"reply": "Maaf bhai — main aisi cheezen process nahi kar sakta (nudity/image analysis/illegal). Agar koi aur sawal ho to bata."}

    # Generate reply
    try:
        reply = generate_reply(user_text, SYSTEM_PROMPT)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model generation failed: {str(e)}")

    return {"reply": reply}

@app.post("/system")
def update_system(data: SystemUpdate):
    global SYSTEM_PROMPT
    SYSTEM_PROMPT = data.system_prompt.strip()
    return {"status": "ok", "system_prompt": SYSTEM_PROMPT}