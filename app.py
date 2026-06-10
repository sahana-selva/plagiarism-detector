
from flask import Flask, request, render_template, redirect, url_for, session
import os
import fitz
import hashlib
import docx
from itertools import combinations

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.secret_key = os.urandom(24)  # Secret key for session management

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Function to read content from DOCX
def read_docx(file_path):
    doc = docx.Document(file_path)
    full_text = []
    for para in doc.paragraphs:
        full_text.append(para.text)
    return ' '.join(full_text)

# Function to read content from PDF
def read_pdf(file_path):
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

# Function to read the content of both DOCX and PDF
def read_document(file_path):
    if file_path.endswith('.docx'):
        return read_docx(file_path)
    elif file_path.endswith('.pdf'):
        return read_pdf(file_path)
    else:
        return ""

def get_shingles(doc, shingle_size=5):
    words = doc.split()
    shingles = [' '.join(words[i:i + shingle_size]) for i in range(len(words) - shingle_size + 1)]
    return shingles


def hash_shingle(shingle):
    return hashlib.sha256(shingle.encode()).hexdigest()

def get_hashed_shingles(doc, shingle_size=5):
    shingles = get_shingles(doc, shingle_size)
    hashed_shingles = set(hash_shingle(shingle) for shingle in shingles)
    return hashed_shingles

def jaccard_similarity(set1, set2):
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return intersection / union if union != 0 else 0

@app.route("/", methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Step 1: Handle file upload and saving
        uploaded_files = request.files.getlist("docs[]")
        file_paths = []
        for doc in uploaded_files:
            if doc:
                doc_path = os.path.join(app.config['UPLOAD_FOLDER'], doc.filename)
                doc.save(doc_path)
                file_paths.append(doc_path)

        docs_hashed_shingles = {}
        for file_path in file_paths:
            doc_content = read_document(file_path)
            docs_hashed_shingles[file_path] = get_hashed_shingles(doc_content)

        # Step 2: Calculate similarities
        results_cache = []
        for (file1, shingles1), (file2, shingles2) in combinations(docs_hashed_shingles.items(), 2):
            similarity = jaccard_similarity(shingles1, shingles2)
            similarity_percentage = similarity * 100
            results_cache.append({
                'file1': os.path.basename(file1),
                'file2': os.path.basename(file2),
                'similarity': similarity_percentage
            })

        # Step 3: Store results in session
        print("Storing results in session:", results_cache)  # Debugging: Check what results are being stored
        session['results_cache'] = results_cache

        # Step 4: Clean up uploaded files
        for file_path in file_paths:
            os.remove(file_path)

        # Step 5: Redirect to index page to show results
        return redirect(url_for('index'))

    # Step 6: Retrieve filtered results from session
    filtered_results = [result for result in session.get('results_cache', []) ]
    print("Filtered Results:", filtered_results)  # Debugging: Check what results are being displayed

    return render_template('index.html', results=filtered_results)

@app.route("/sociogram", methods=['GET'])
def sociogram():
    return render_template('sociogram.html', results=session.get('results_cache', []))

if __name__ == "__main__":
    app.run(debug=True)


# from flask import Flask, request, render_template, redirect, url_for, session
# import os
# import fitz
# import hashlib
# import docx
# from itertools import combinations

# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'uploads'
# app.secret_key = os.urandom(24)  # Secret key for session management

# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# # Function to read content from DOCX
# def read_docx(file_path):
#     doc = docx.Document(file_path)
#     full_text = []
#     for para in doc.paragraphs:
#         full_text.append(para.text)
#     return ' '.join(full_text)

# # Function to read content from PDF
# def read_pdf(file_path):
#     doc = fitz.open(file_path)
#     text = ""
#     for page in doc:
#         text += page.get_text()
#     return text

# # Function to read the content of both DOCX and PDF
# def read_document(file_path):
#     if file_path.endswith('.docx'):
#         return read_docx(file_path)
#     elif file_path.endswith('.pdf'):
#         return read_pdf(file_path)
#     else:
#         return ""

# # Rabin-Karp Hashing Function
# def rabin_karp_hash(shingle, base=256, prime=101):
#     hash_value = 0
#     for i in range(len(shingle)):
#         hash_value = (hash_value * base + ord(shingle[i])) % prime
#     return hash_value

# # Function to get hashed shingles using Rabin-Karp algorithm
# def get_hashed_shingles_rabin(doc, shingle_size=5):
#     words = doc.split()
#     shingles = [' '.join(words[i:i + shingle_size]) for i in range(len(words) - shingle_size + 1)]
#     hashed_shingles = set(rabin_karp_hash(shingle) for shingle in shingles)
#     return hashed_shingles

# # Function to calculate Rabin-Karp similarity
# def rabin_karp_similarity(set1, set2):
#     intersection = len(set1.intersection(set2))
#     union = len(set1.union(set2))
#     return intersection / union if union != 0 else 0

# @app.route("/", methods=['GET', 'POST'])
# def index():
#     if request.method == 'POST':
#         # Step 1: Handle file upload and saving
#         uploaded_files = request.files.getlist("docs[]")
#         file_paths = []
#         for doc in uploaded_files:
#             if doc:
#                 doc_path = os.path.join(app.config['UPLOAD_FOLDER'], doc.filename)
#                 doc.save(doc_path)
#                 file_paths.append(doc_path)

#         docs_hashed_shingles = {}
#         for file_path in file_paths:
#             doc_content = read_document(file_path)
#             docs_hashed_shingles[file_path] = get_hashed_shingles_rabin(doc_content)

#         # Step 2: Calculate similarities using Rabin-Karp
#         results_cache = []
#         for (file1, shingles1), (file2, shingles2) in combinations(docs_hashed_shingles.items(), 2):
#             similarity = rabin_karp_similarity(shingles1, shingles2)
#             similarity_percentage = similarity * 100
#             results_cache.append({
#                 'file1': os.path.basename(file1),
#                 'file2': os.path.basename(file2),
#                 'similarity': similarity_percentage
#             })

#         # Step 3: Store results in session
#         print("Storing results in session:", results_cache)  # Debugging: Check what results are being stored
#         session['results_cache'] = results_cache

#         # Step 4: Clean up uploaded files
#         for file_path in file_paths:
#             os.remove(file_path)

#         # Step 5: Redirect to index page to show results
#         return redirect(url_for('index'))

#     # Step 6: Retrieve filtered results from session
#     filtered_results = [result for result in session.get('results_cache', [])]
#     print("Filtered Results:", filtered_results)  # Debugging: Check what results are being displayed

#     return render_template('index.html', results=filtered_results)

# @app.route("/sociogram", methods=['GET'])
# def sociogram():
#     return render_template('sociogram.html', results=session.get('results_cache', []))

# if __name__ == "__main__":
#     app.run(debug=True)
