SKILLS = [
    "python", "java", "javascript", "react",
    "node.js", "html", "css", "sql",
    "mongodb", "git"
]

def extract_skills(text):
    text = text.lower()
    return list({skill for skill in SKILLS if skill in text})
