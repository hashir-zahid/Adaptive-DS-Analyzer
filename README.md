# 🧠 Adaptive Data Structure Analyzer

**Adaptive Data Structure Analyzer** is a FastAPI web application that analyzes uploaded source-code projects and recommends the most suitable data structures for their workload.

The application identifies operations such as searching, inserting, deleting, updating, range queries, and priority processing. It also detects data structures already used in the uploaded code, benchmarks common alternatives, and displays generated replacement-code examples. 🚀

---

## ✨ Features

- 📦 Upload a project as a ZIP archive
- 🌐 Analyze Python, Java, C++, C, JavaScript, and TypeScript source files
- 🔍 Detect data structures used in the project
- 📊 Measure workload operations:
  - Search
  - Insert / Create
  - Delete
  - Update
  - Range query
  - Priority processing
- 💡 Recommend data structures such as:
  - Hash Table / Dictionary
  - Binary Heap
  - B-Tree / Red-Black Tree
  - Dynamic Array / Vector
- ⚡ Compare execution time and peak memory for benchmark structures
- 🕒 View project versions and compare their analysis results
- 📄 View generated recommended code, one file at a time
- 🗑️ Delete projects and their stored versions from the dashboard
- 🔎 Search projects by name or description

---

## ✅ Requirements

- 🐍 Python 3.10 or newer
- 🍃 MongoDB, either:
  - MongoDB Atlas, or
  - A local MongoDB server running on port `27017`

---

## ⚙️ Installation

Open a terminal in the project directory:

```cmd
cd /d D:\Hashir\adaptive_ds_analyzer
```

Create and activate a virtual environment:

```cmd
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```cmd
python -m pip install -r requirements.txt
```

---

## 🔧 Configuration

Create a `.env` file in the project root:

```env
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
UPLOAD_DIR=./uploads
SIGNIFICANCE_THRESHOLD=0.25
```

The application accepts either `MONGODB_URI` or `MONGO_URL`. `MONGODB_URI` is recommended.

> ⚠️ **Security note:** Do not commit `.env` to source control. Never share a database password publicly. If credentials are exposed, rotate them immediately in MongoDB Atlas.

---

## ▶️ Run the Application

With the virtual environment activated:

```cmd
uvicorn main:app --reload
```

Open the application in a browser:

```text
http://127.0.0.1:8000
```

Stop the development server with `Ctrl+C`. 🛑

---

## 📖 How to Use

1. 🏠 Open the dashboard
2. ➕ Select **New Project**
3. ✍️ Enter a project name and optional description
4. 📦 Upload a ZIP archive containing source files
5. 📂 Open the created project
6. 🔍 Review the detected language, data structures, workload, recommendations, and benchmark results
7. 🕓 Select a version from version history
8. 📄 Select a file in the generated-code tabs to view its recommended replacement code
9. 🔁 Upload another ZIP to analyze a new project version

> ℹ️ The generated code is a replacement-code example. It does **not** overwrite the uploaded project files.

---

## 🗂️ Supported Source Extensions

| Language 🌐 | Extensions |
| --- | --- |
| Python | `.py` |
| Java | `.java` |
| C++ | `.cpp`, `.hpp` |
| C | `.c`, `.h` |
| JavaScript | `.js` |
| TypeScript | `.ts` |

---

## 🧩 Recommendation Logic

Recommendations are based on the detected workload:

| Workload pattern 📈 | Typical recommendation 💡 |
| --- | --- |
| Frequent key lookup | Hash Table / Dictionary |
| Sorted or range access | B-Tree / Red-Black Tree |
| Priority processing | Min/Max Binary Heap |
| Balanced or low-intensity workload | Dynamic Array / Vector |

A project can receive multiple recommendations. For example, an order system may use a **Hash Table** for order-ID lookup and a **Binary Heap** for priority delivery. 📦⚡

---

## 🏗️ Project Structure

```text
adaptive_ds_analyzer/
├── main.py
├── database.py
├── config.py
├── models.py
├── schemas.py
├── requirements.txt
├── engine/
│   ├── parser.py
│   ├── decision_engine.py
│   ├── battle_arena.py
│   └── diff_engine.py
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── project_detail.html
│   └── generated_file_code.html
└── uploads/
```

---

## 📝 Notes

- 📦 Uploaded ZIP files are extracted into the `uploads/` directory
- 🧪 Analysis is currently static source analysis; the uploaded application is **not** executed
- 🐍 Python analysis uses AST parsing
- 🔤 Other supported languages use pattern-based source analysis
- ⏱️ Benchmark results are simulated locally using representative Python data structures
- ⚠️ The generated replacement code is not a full automatic conversion of an arbitrary project and should be reviewed before use

---

## 🛠️ Troubleshooting

### ❌ `ModuleNotFoundError`

Activate the virtual environment and install the dependencies again:

```cmd
venv\Scripts\activate
python -m pip install -r requirements.txt
```

### ❌ `Could not import module "app"`

Use the correct ASGI command. The application entry point is `main.py` and the FastAPI object is `app`:

```cmd
uvicorn main:app --reload
```

### ❌ MongoDB connection timeout

Check that:

- ✅ `MONGODB_URI` is present in `.env`
- ✅ The MongoDB Atlas cluster is running
- ✅ Your current IP address is allowed in Atlas Network Access
- ✅ The database username and password are correct

### ❌ No data structures detected

Make sure the ZIP contains supported source extensions and upload a new version after changing source files. Existing version records are refreshed when their project page is opened. 🔄