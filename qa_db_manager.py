# qa_db_manager.py
import sqlite3
import re
from difflib import SequenceMatcher

DB_NAME = 'youtube_qa.db' # Nama database diubah dari 'moodle_qa.db' menjadi 'youtube_qa.db' sesuai permintaan

def normalize_text(text):
    """Menghilangkan spasi berlebih, mengubah ke huruf kecil, dan menghapus karakter non-alfanumerik.
       Sangat penting untuk perbandingan yang konsisten."""
    text = text.lower()
    text = re.sub(r'\s+', ' ', text).strip() # Ganti multiple spaces dengan single space, lalu trim
    text = re.sub(r'[^a-z0-9\s]', '', text) # Hapus karakter non-alfanumerik kecuali spasi
    return text

def create_db_and_table():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS youtube_qa (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL UNIQUE,
            normalized_question TEXT NOT NULL UNIQUE,
            answer TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def add_Youtube(question, answer):
    normalized_question = normalize_text(question)
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    try:
        c.execute("INSERT INTO youtube_qa (question, normalized_question, answer) VALUES (?, ?, ?)",
                  (question, normalized_question, answer))
        conn.commit()
        return True # Berhasil ditambahkan
    except sqlite3.IntegrityError:
        print(f"Pertanyaan sudah ada di database: {question}")
        return False # Gagal ditambahkan karena sudah ada
    finally:
        conn.close()

def get_all_questions_from_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT question, normalized_question, answer FROM youtube_qa")
    results = c.fetchall()
    conn.close()
    return [{'question': q, 'normalized_question': nq, 'answer': a} for q, nq, a in results]

def find_answer_in_db(user_question, all_bank_qa, similarity_threshold=0.8):
    """
    Mencari jawaban untuk pertanyaan pengguna di bank soal.
    Menggunakan SequenceMatcher untuk perbandingan yang lebih fleksibel.
    """
    normalized_user_question = normalize_text(user_question)
    
    best_match = None
    highest_similarity = 0.0

    for qa_pair in all_bank_qa:
        bank_normalized_question = qa_pair['normalized_question']
        
        # Hitung rasio kemiripan antara pertanyaan pengguna dan pertanyaan di bank soal
        similarity = SequenceMatcher(None, normalized_user_question, bank_normalized_question).ratio()
        
        if similarity > highest_similarity:
            highest_similarity = similarity
            best_match = {
                'original_question_in_db': qa_pair['question'],
                'answer_in_db': qa_pair['answer'],
                'similarity_score': similarity
            }
    
    if best_match and best_match['similarity_score'] >= similarity_threshold:
        return best_match
    else:
        return None