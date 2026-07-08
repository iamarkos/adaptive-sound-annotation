from fastapi import FastAPI, Query
import uvicorn
import os
import torch
from panns import pann
from user import get_interface

app = FastAPI()
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'

@app.get("/get-audio-classes")
def get_audio_classes(user_id: str = Query(...), recording_id: str = Query(...)):
    try:
        audio_path = f"recordings/{recording_id}.wav"
        if not os.path.isfile(audio_path):
            return {"error": "Audio file not found."}

        top_classes, intervals = pann(audio_path, DEVICE)
        #labels = get_all_labels()

        interface = get_interface(user_id)

        return {
           # "allClasses": labels,
            "aiClasses": [{"label": label, "prob": float(prob)} for label, prob in top_classes],
            "aiRegions": [
                {"start": float(start), "end": float(end), "annotation": label}
                for label, times in intervals.items()
                for start, end in times
            ],

            "interface": interface
        }

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)

