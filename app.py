# app.py
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
import os
from bs4 import BeautifulSoup
import re

# Import fungsi dari qa_db_manager.py
from qa_db_manager import create_db_and_table, add_Youtube, get_all_questions_from_db, find_answer_in_db, normalize_text

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Max 16MB file size per file, tapi Flask akan mengelola total ukuran.
ALLOWED_EXTENSIONS = {'html'}

# Pastikan folder uploads ada
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Inisialisasi database saat aplikasi dimulai
create_db_and_table()

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Fungsi scraping tetap sama seperti sebelumnya
def scrape_questions_answers_from_moodle_html(html_file_path):
    qa_pairs = []
    try:
        with open(html_file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')

        question_divs = soup.find_all('div', class_=lambda val: val and 'que' in val.split())

        for q_div in question_divs:
            question_text = ""
            correct_answer = ""

            qtext_div = q_div.find('div', class_='qtext')
            if qtext_div:
                for img_tag in qtext_div.find_all('img'):
                    img_tag.decompose()
                question_text = qtext_div.get_text(strip=True)

            correct_feedback_div = q_div.find('div', class_='feedback')
            if correct_feedback_div:
                right_answer_div = correct_feedback_div.find('div', class_='rightanswer')
                if right_answer_div:
                    answer_raw = right_answer_div.get_text(strip=True)
                    if answer_raw.startswith("The correct answer is "):
                        correct_answer = answer_raw[len("The correct answer is "):].strip().strip("'").strip(".").strip()
                    elif answer_raw.startswith("The correct answer is: "):
                        correct_answer = answer_raw[len("The correct answer is: "):].strip().strip("'").strip(".").strip()
                    else:
                        correct_answer = answer_raw.strip()

            if "match" in q_div.get('class', []):
                outcome_div = q_div.find('div', class_='outcome')
                if outcome_div:
                    feedback_div = outcome_div.find('div', class_='feedback')
                    if feedback_div:
                        rightanswer_div = feedback_div.find('div', class_='rightanswer')
                        if rightanswer_div:
                            correct_answer = rightanswer_div.get_text(strip=True)

            if question_text and correct_answer:
                qa_pairs.append({'question': question_text, 'answer': correct_answer})
    except Exception as e:
        print(f"Error scraping HTML: {e}")
    return qa_pairs

def scrape_questions_from_moodle_html_for_search(html_file_path):
    questions = []
    try:
        with open(html_file_path, 'r', encoding='utf-8') as f:
            soup = BeautifulSoup(f, 'html.parser')

        question_divs = soup.find_all('div', class_=lambda val: val and 'que' in val.split())

        for q_div in question_divs:
            qtext_div = q_div.find('div', class_='qtext')
            if qtext_div:
                for img_tag in qtext_div.find_all('img'):
                    img_tag.decompose()
                question_text = qtext_div.get_text(strip=True)
                if question_text:
                    questions.append(question_text)
    except Exception as e:
        print(f"Error scraping questions from HTML for search: {e}")
    return questions


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload_and_populate', methods=['POST'])
def upload_and_populate():
    if 'files[]' not in request.files:
        return render_template('index.html', populate_error="Tidak ada file yang dipilih.")
    
    files = request.files.getlist('files[]')
    
    if not files or all(f.filename == '' for f in files):
        return render_template('index.html', populate_error="Tidak ada file yang dipilih.")

    total_added = 0
    total_skipped = 0
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            qa_pairs = scrape_questions_answers_from_moodle_html(filepath)
            
            for pair in qa_pairs:
                if add_Youtube(pair['question'], pair['answer']):
                    total_added += 1
                else:
                    total_skipped += 1
            
            os.remove(filepath) # Hapus file setelah diproses
        else:
            return render_template('index.html', populate_error=f"File '{file.filename}' memiliki format tidak didukung. Harap unggah file HTML.")
            
    message = f"Proses bank soal selesai untuk {len(files)} file. Ditambahkan: {total_added}, Dilewati (sudah ada): {total_skipped}."
    return render_template('index.html', populate_message=message)

@app.route('/search_from_html', methods=['POST'])
def search_from_html():
    if 'files[]' not in request.files:
        return render_template('index.html', search_error="Tidak ada file yang dipilih.")
    
    files = request.files.getlist('files[]')

    if not files or all(f.filename == '' for f in files):
        return render_template('index.html', search_error="Tidak ada file yang dipilih.")

    all_results = []
    # Muat semua data bank soal ke memori sekali saja untuk efisiensi
    all_bank_qa = get_all_questions_from_db()
    print(f"Bank soal memiliki {len(all_bank_qa)} pasangan soal-jawaban.") # Debugging

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            questions_to_search = scrape_questions_from_moodle_html_for_search(filepath)
            os.remove(filepath) # Hapus file setelah diproses

            if questions_to_search:
                for q_html in questions_to_search:
                    found_match = find_answer_in_db(q_html, all_bank_qa)
                    if found_match:
                        all_results.append({
                            'question': q_html,
                            'status': 'Ditemukan',
                            'original_question_in_db': found_match['original_question_in_db'],
                            'answer': found_match['answer_in_db'],
                            'similarity': found_match['similarity_score'],
                            'source_file': filename # Tambahkan nama file sumber
                        })
                    else:
                        all_results.append({
                            'question': q_html,
                            'status': 'Baru',
                            'original_question_in_db': '-',
                            'answer': 'Tidak ditemukan di bank soal.',
                            'similarity': 0,
                            'source_file': filename # Tambahkan nama file sumber
                        })
            else:
                all_results.append({
                    'question': f"Tidak ada soal yang diekstrak dari file '{filename}'.",
                    'status': 'N/A',
                    'original_question_in_db': '-',
                    'answer': '-',
                    'similarity': 0,
                    'source_file': filename
                })
        else:
            return render_template('index.html', search_error=f"File '{file.filename}' memiliki format tidak didukung. Harap unggah file HTML.")
            
    return render_template('index.html', search_results=all_results)

@app.route('/ask_question', methods=['POST'])
def ask_question():
    user_question = request.form['user_question']
    if not user_question:
        return render_template('index.html', text_search_result={'status': 'error', 'message': 'Pertanyaan tidak boleh kosong.'})

    all_bank_qa = get_all_questions_from_db()
    found_match = find_answer_in_db(user_question, all_bank_qa)

    if found_match:
        result = {
            'status': 'Ditemukan',
            'question': user_question,
            'original_question_in_db': found_match['original_question_in_db'],
            'answer': found_match['answer_in_db'],
            'similarity': found_match['similarity_score']
        }
    else:
        result = {
            'status': 'Baru',
            'question': user_question,
            'original_question_in_db': '-',
            'answer': 'Tidak ditemukan di bank soal.',
            'similarity': 0
        }
    
    return render_template('index.html', text_search_result=result)


@app.route('/view_all_questions', methods=['GET'])
def view_all_questions():
    all_questions = get_all_questions_from_db()
    return render_template('index.html', all_questions=all_questions)

if __name__ == '__main__':
    app.run(debug=True)