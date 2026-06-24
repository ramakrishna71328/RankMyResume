from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def rule_based_score(resume_skills, job_skills):
    if not job_skills:
        return 0
    return round((len(set(resume_skills) & set(job_skills)) / len(job_skills)) * 100, 2)

def ml_score(resume_skills, job_skills):
    docs = [" ".join(resume_skills), " ".join(job_skills)]
    tfidf = TfidfVectorizer(stop_words="english")
    matrix = tfidf.fit_transform(docs)
    return round(cosine_similarity(matrix[0:1], matrix[1:2])[0][0] * 100, 2)
