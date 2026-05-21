import fitz
import os
from config import CV_FOLDER

def load_cv(candidate_id):

    file_path = os.path.join(
        CV_FOLDER,
        f"{candidate_id}.pdf"
    )

    if not os.path.exists(file_path):
        return ""

    text = ""

    doc = fitz.open(file_path)

    for page in doc:
        text += page.get_text()

    doc.close()

    return text