from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import pandas as pd
import io

app = FastAPI()

# Enable CORS so your browser doesn't block the request
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard():
    # This serves the professional UI we are about to create
    with open("index.html", "r") as f:
        return f.read()

@app.post("/audit")
async def run_audit(file: UploadFile = File(...)):
    contents = await file.read()
    df = pd.read_csv(io.BytesIO(contents))
    
    # Simple Bias Calculation Logic
    male_approval = df[df['gender'] == 'Male']['loan_approved'].mean()
    female_approval = df[df['gender'] == 'Female']['loan_approved'].mean()
    
    fairness_score = (female_approval / male_approval) * 100
    status = "FAIL" if fairness_score < 80 else "PASS"
    
    return {
        "score": round(fairness_score, 2),
        "status": status,
        "details": f"Female approval is {round(female_approval*100)}% vs Male {round(male_approval*100)}%"
    }
