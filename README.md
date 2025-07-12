<div align="center">
  <h1 style="color:#0056b3;">CheatOC</h1>
  <p><b>Bank Soal Otomatis dari File Moodle HTML & Pencarian Jawaban Otomatis</b></p>
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/Flask-Web%20Framework-orange?logo=flask" alt="Flask">
  <img src="https://img.shields.io/badge/Status-Private-red" alt="Private">
</div>

---

## ✨ Fitur Utama

- **Populate Bank Soal Otomatis**  
  Upload file HTML Moodle berisi soal-jawaban untuk mengisi _bank soal_ secara otomatis.

- **Cari Jawaban dari Teks Input**  
  Masukkan pertanyaan, dan sistem akan mencari jawaban dari _bank soal_ menggunakan algoritma kemiripan (_similarity search_).

- **Cari Pertanyaan dari File HTML**  
  Cocokkan pertanyaan dari file HTML lain dengan _bank soal_ yang sudah ada, dan dapatkan hasil pencocokan lengkap.

- **Lihat Semua Soal di Bank Soal**  
  Tampilkan seluruh pertanyaan dan jawaban yang sudah terdata di _bank soal_.

---

## 🚀 Cara Instalasi & Menjalankan

1. **Clone repo ini**  
   ```bash
   git clone https://github.com/FahmiSaddam/CheatOC.git
   cd CheatOC
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi**
   ```bash
   python app.py
   ```
   Secara default akan berjalan di `localhost:5000`.

---

## 🧑‍💻 Penggunaan

1. **Upload HTML Moodle**
   - Klik tombol **Upload & Populate Bank Soal**.
   - Pilih satu atau beberapa file HTML Moodle untuk diunggah.

2. **Cari Jawaban**
   - Masukkan pertanyaan pada kolom yang tersedia.
   - Klik **Cari Jawaban**, hasil akan muncul dengan tingkat kemiripan.

3. **Cari dari File HTML**
   - Unggah file HTML berisi soal.
   - Sistem akan otomatis mencocokkan dengan _bank soal_ dan menampilkan hasil.

4. **Lihat Semua Soal**
   - Klik **Lihat Semua Soal** untuk menampilkan tabel seluruh data soal dan jawabannya.

---

## 🖼️ Tampilan & Styling

<details>
<summary>Contoh Styling (diambil dari <code>templates/index.html</code>):</summary>

```css
body {
    font-family: Arial, sans-serif;
    background-color: #f4f4f4;
}
.container {
    background-color: #fff;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}
h1, h2 {
    color: #0056b3;
}
.result-item {
    border: 1px solid #ccc;
    padding: 10px;
    border-radius: 5px;
    background-color: #e9f7ef;
}
.result-item.new {
    background-color: #ffe0e0;
}
.success {
    background-color: #d4edda;
    color: #155724;
}
.error {
    background-color: #f8d7da;
    color: #721c24;
}
table {
    width: 100%;
    border-collapse: collapse;
}
```
</details>

---

## ⚙️ Teknologi

- Python 3.8+
- Flask Web Framework
- SQLite (database lokal)
- BeautifulSoup (scraping HTML)

---

## 📂 Struktur Project

```
CheatOC/
├── app.py                # Entry point aplikasi Flask
├── qa_db_manager.py      # Manajemen database Q&A
├── templates/
│   └── index.html        # UI utama web app
├── uploads/              # Folder upload file HTML
└── requirements.txt      # Daftar dependency
```

---

## 👤 Author

- [FahmiSaddam](https://github.com/FahmiSaddam)

---

<div align="center">
  <sub>CheatOC &copy; 2025 &mdash; All rights reserved.</sub>
</div>
