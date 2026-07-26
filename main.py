try:
    from fastapi import FastAPI, UploadFile, File
    from PyPDF2 import PdfReader
    import io
    import re
except ImportError as e:
    raise ImportError("fastapi is not installed. Install it with 'pip install fastapi'.") from e

app = FastAPI()

employees = [
    {"id": 1, "name": "sasi", "designation": "AI developer", "salary": 120000},
    {"id": 2, "name": "jhansi", "designation": "Java full stack developer", "salary" :100000},
    {"id": 3, "name": "johnny", "designation": "tester","salary" :40000},
    {"id": 4, "name": "jhan", "designation": "mern developer","salary" :30000}
]

# 1. Home
@app.get("/")
def home():
    return {"message": "Welcome to FastAPI"}


@app.get("/employees")
def get_employees():
    return employees


@app.get("/employees/{id}")
def get_employee(id: int):
    for s in employees:
        if s["id"] == id:
            return s
    return {"message": "employe not found"}


@app.post("/employees")
def add_employe(employe: dict):
    employees.append(employe)
    return {"message": "employe Added", "employe": employe}


@app.put("/employees/{id}")
def update_employe(id: int, employe: dict):
    for i in range(len(employees)):
        if employees[i]["id"] == id:
            employees[i] = employe
            return {"message": "Updated"}
    return {"message": "employe not found"}


@app.delete("/employees/{id}")
def delete_employe(id: int):
    for s in employees:
        if s["id"] == id:
            employees.remove(s)
            return {"message": "Deleted"}
    return {"message": "employee not found"}


@app.get("/search/{name}")
def search(name: str):
    for s in employees:
        if s["name"].lower() == name.lower():
            return s
    return {"message": "employee not found"}


@app.get("/count")
def count():
    return {"Total employees": len(employees)}

# 9. Health check
@app.get("/health")
def health():
    return {"status": "Running"}

@app.get("/about")
def about():
    return {"Application": "employe API", "Version": "1.0"}

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    return {
        "filename": file.filename,
        "content_type": file.content_type
    }
def extract_resume_sections(text: str):
    result = {
        "name": "",
        "email": "",
        "phone": "",
        "technical_skills": [],
        "projects": [],
        "experience": [],
        "education": [],
        "certifications": [],
        "achievements": [],
        "languages": [],
        "others": []
    }

    email = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)
    if email:
        result["email"] = email.group()

    phone = re.search(r'(\+91[- ]?)?[6-9]\d{9}', text)
    if phone:
        result["phone"] = phone.group()

    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if lines:
        first_line = lines[0]
        if not re.search(r"(email|phone|contact|address|linkedin|github|portfolio)", first_line.lower()):
            result["name"] = first_line

    section_aliases = {
        "technical skills": "technical_skills",
        "technical skill": "technical_skills",
        "skills": "technical_skills",
        "projects": "projects",
        "project": "projects",
        "experience": "experience",
        "work experience": "experience",
        "professional experience": "experience",
        "education": "education",
        "education india": "education",
        "educational qualification": "education",
        "educational qualifications": "education",
        "academic qualification": "education",
        "academic qualifications": "education",
        "qualifications": "education",
        "certifications": "certifications",
        "certification": "certifications",
        "achievements": "achievements",
        "languages": "languages",
        "language": "languages",
        "languages known": "languages",
        "known languages": "languages",
        "language proficiency": "languages"
    }

    def normalize_heading(value: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()

    def is_heading(line: str) -> bool:
        normalized = normalize_heading(line)
        if not normalized:
            return False

        if re.match(r"^(email|phone|contact|address|linkedin|github|portfolio)\s*:", line.lower()):
            return True

        if normalized in section_aliases:
            return True

        for key in section_aliases:
            if key in normalized and key != "skills":
                return True
        return False

    current_section = "others"

    for line in lines:
        if line == result["name"]:
            continue

        if is_heading(line):
            normalized_key = normalize_heading(line)
            for key, target in section_aliases.items():
                if normalized_key == key or (key in normalized_key and key != "skills"):
                    current_section = target
                    break
            continue

        if re.match(r"^(email|phone|contact|address|linkedin|github|portfolio)\s*:", line.lower()):
            continue

        if line != result["name"]:
            result[current_section].append(line)

    return result


@app.post("/extract-pdf")
async def extract_pdf(file: UploadFile = File(...)):
    data = await file.read()

    reader = PdfReader(io.BytesIO(data))

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"

    extracted_data = extract_resume_sections(text)

    return {
        "message": "PDF extracted successfully",
        "data": extracted_data
    }