# 🔒 Offline Document Q&A Assistant (DocGuard)

A privacy-first, offline-capable document question-answering system built with Python. Process your documents locally and ask questions without ever sending data to the cloud.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-windows%20%7C%20linux%20%7C%20macos-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

- **🔐 Complete Privacy**: All processing happens locally on your machine
- **📚 Multi-format Support**: PDF, DOCX, TXT, and Markdown files
- **🤖 Local LLM**: Uses llama.cpp for offline inference (CPU optimized)
- **🔍 Semantic Search**: Intelligent chunk retrieval using sentence transformers
- **📊 Source Citations**: Clear attribution of answer sources with confidence scores
- **💡 Step-by-step Answers**: Structured responses for technical queries
- **⚡ Efficient Storage**: ChromaDB vector database for fast retrieval
- **🎛️ Configurable**: Flexible configuration via YAML
- **🚀 CLI Interface**: Simple command-line usage with interactive mode
- **🪟 Windows Optimized**: Tested and working on Windows 10/11 with CPU-only setups

## 🛠️ Installation

### Prerequisites

- **Python 3.8 or higher**
- **4GB+ RAM** (8GB+ recommended for larger document collections)
- **~2GB storage** for models and vector database
- **Windows 10/11** (also works on Linux/macOS)

### Setup Steps

#### 1. Clone the Repository

git clone https://github.com/gauravoza/DocGuard.git
cd DocGuard

#### 2. Create Virtual Environment

**For Windows Command Prompt:**
```bash
python -m venv venv
venv\Scripts\activate
```

**For Windows PowerShell (if you get execution policy errors):**
Fix PowerShell execution policy first
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate
```bash
python -m venv venv
venv\Scripts\activate
```

**For Linux/macOS:**
```bash
python -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies

Upgrade pip first
```bash
python -m pip install --upgrade pip
```

Install requirements
```bash
pip install -r requirements.txt
```

**Note**: Installation may take 5-15 minutes as it downloads ML models.

#### 4. Download LLM Model

**Option A: Manual Download (Recommended for Windows)**
1. Visit: https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF
2. Download `llama-2-7b-chat.q4_0.gguf` (3.8GB)
3. Place it in the `models/` directory

**Option B: Command Line (Linux/macOS)**
```bash
mkdir models
wget -O models/llama-2-7b-chat.q4_0.gguf
https://huggingface.co/TheBloke/Llama-2-7B-Chat-GGUF/resolve/main/llama-2-7b-chat.q4_0.gguf
```

#### 5. Configure the System

The default `config.yaml` should work out of the box, but verify the model path:

```bash
llm:
model_path: "./models/llama-2-7b-chat.q4_0.gguf"
```

## 🚀 Quick Start

### 1. Verify Installation

Test all dependencies
```bash
python -c "import chromadb; import sentence_transformers; import llama_cpp; print('✅ All dependencies working!')"
```

### 2. Add Documents

Place your documents in the `documents/` directory:
```bash
Copy your files to documents/
Supported: .pdf, .docx, .txt, .md
```

### 3. Ingest Documents

Process all documents in the documents/ folder
```bash
python -m src.cli ingest
```

Or specify a custom directory
```bash
python -m src.cli ingest --directory /path/to/your/documents
```

### 4. Ask Questions

**Single Question:**
```bash
python -m src.cli query "What is Python used for?"
```

**Interactive Mode:**
```bash
python -m src.cli interactive
```

**Check Statistics:**
```bash
python -m src.cli stats
```

## 📖 Usage Examples

### Sample Interactive Session

```bash
🤖 Offline Document Q&A Assistant
📊 Loaded 1,247 document chunks
💡 Type 'quit' or 'exit' to stop

❓ Ask a question: What is Python used for?

🔍 Question: What is Python used for?
⏳ Processing query...

📝 Answer:
According to Source 1, Python is used for web development with frameworks like
Django and Flask, data science and machine learning with libraries like pandas,
NumPy, scikit-learn, and TensorFlow, automation and scripting tasks, artificial
intelligence, scientific computing, desktop applications, and mobile app development.

📚 Sources Used: (2 chunks)

python_guide.txt (similarity: 0.892)

development_best_practices.md (similarity: 0.834)

🎯 Confidence: 0.863
```

### Step-by-Step Technical Responses

❓ Ask a question: How do I set up a Python virtual environment?

📝 Answer:
To set up a Python virtual environment, follow these steps:

Create the virtual environment

```bash
python -m venv myenv
Activate the environment
```

On Windows: myenv\Scripts\activate

On macOS/Linux: source myenv/bin/activate

Install packages

```bash
pip install package_name
```
Deactivate when done
```bash
deactivate
```


## ⚙️ Configuration

Edit `config.yaml` to customize the system:

embedding:
```bash
model_name: "all-MiniLM-L6-v2" # Embedding model
chunk_size: 500 # Text chunk size
chunk_overlap: 50 # Overlap between chunks

llm:
model_path: "./models/llama-2-7b-chat.q4_0.gguf"
max_tokens: 2048
temperature: 0.1 # Lower = more focused answers

retrieval:
top_k: 5 # Number of chunks to retrieve
score_threshold: 0.7 # Minimum similarity score (0.0-1.0)

documents:
input_directory: "./documents"
supported_formats: [".pdf", ".txt", ".docx", ".md"]
```


### Performance Tuning

**For better performance:**
- Increase `top_k` to 10 for more comprehensive answers
- Lower `score_threshold` to 0.5 for more results (with potentially lower quality)
- Adjust `chunk_size` based on your document types (larger for technical docs)

**For faster responses:**
- Use smaller models (q2_k instead of q4_0)
- Reduce `max_tokens` to 1024
- Decrease `top_k` to 3

## 📁 Supported File Types

- **PDF** (`.pdf`) - Extracts text from PDF documents
- **Word Documents** (`.docx`) - Microsoft Word files
- **Plain Text** (`.txt`) - Basic text files
- **Markdown** (`.md`) - Markdown formatted files

### File Processing Features

- **Automatic encoding detection** for text files
- **Duplicate detection** - skips already processed files
- **Batch processing** - handles entire directories
- **Metadata preservation** - tracks source files and chunk information

## 🔧 Troubleshooting

### Common Windows Issues

#### PowerShell Execution Policy Error
Error: cannot be loaded because running scripts is disabled
```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```


#### Virtual Environment Activation Issues
Use Command Prompt instead of PowerShell
```bash
venv\Scripts\activate.bat
```

#### ChromaDB Installation Issues
If chromadb fails to install
```bash
pip uninstall chromadb -y
pip install chromadb
```

#### llama-cpp-python Compilation Errors
Try pre-built wheels first
```bash
pip install llama-cpp-python --prefer-binary
```

If that fails, install Visual Studio Build Tools
```bash
Download: "Build Tools for Visual Studio 2022" (not the full IDE)
```

### Common Runtime Issues

#### "No Relevant Information" Responses
- **Cause**: Confidence threshold too high for your documents
- **Solution**: Lower `score_threshold` in config.yaml from 0.7 to 0.5

#### Slow Performance
- **Cause**: Large documents or insufficient RAM
- **Solutions**: 
  - Use smaller model (q2_k instead of q4_0)
  - Reduce chunk_size to 300
  - Close other applications

#### Memory Issues
- **Cause**: Model too large for available RAM
- **Solutions**:
  - Download smaller model variant
  - Increase virtual memory (Windows page file)
  - Process documents in smaller batches

### Performance Benchmarks

**Typical Windows laptop (8GB RAM, Intel i5):**
- Model loading: 8-12 seconds (one-time startup cost)
- Document ingestion: 50-200 docs/minute
- Query processing: 2-5 seconds per query
- Memory usage: 2-6GB during operation

## 🔒 Privacy Policy

This system is designed with privacy as the core principle:

- ✅ **No internet required** after initial setup
- ✅ **No data transmission** to external servers
- ✅ **Local processing only** - your documents never leave your machine
- ✅ **Open source** - full transparency of data handling
- ✅ **No telemetry** or usage tracking (ChromaDB telemetry can be disabled)
- ✅ **Encrypted local storage** - vector database stored locally

### Disabling Telemetry

To completely disable ChromaDB telemetry, set environment variable:
Windows
```bash
set ANONYMIZED_TELEMETRY=False
```

Linux/macOS
```bash
export ANONYMIZED_TELEMETRY=False
```

## 🏗️ Architecture

```bash
Documents (PDF,DOCX,TXT) → Ingestor → Embeddings (Vector DB)
↓
User Query → Query Engine ← Local LLM ← Retrieved Context
```

### Component Overview

- **Document Ingestor**: Processes multiple file formats with duplicate detection
- **Embedder**: Uses SentenceTransformers for semantic understanding
- **Vector Store**: ChromaDB for efficient similarity search
- **Query Engine**: Combines retrieval with local LLM inference
- **CLI Interface**: User-friendly command-line interaction

## 🛣️ Roadmap

### Completed Features ✅
- CPU-optimized local inference
- Multi-format document support
- Windows compatibility
- Quality filtering with confidence scores
- Source citation system
- Interactive CLI mode

### Near-term Features
- [ ] **Web interface** using FastAPI/Streamlit
- [ ] **Conversation history** and context memory
- [ ] **Document similarity clustering**
- [ ] **Export functionality** for answers and sources
- [ ] **Bulk query processing** from files

### Advanced Features
- [ ] **Multi-language support** for documents and queries
- [ ] **Custom prompt templates** for domain-specific use cases
- [ ] **Integration with note-taking apps** (Obsidian, Notion)
- [ ] **GPU acceleration** support for faster processing

## 📊 System Requirements

### Minimum Requirements
- **OS**: Windows 10, Linux, macOS
- **RAM**: 4GB (system will work but may be slow)
- **Storage**: 5GB (2GB for models, 3GB for documents and database)
- **CPU**: Any modern processor

### Recommended Setup
- **RAM**: 8GB+ for smooth operation
- **Storage**: 10GB+ for larger document collections
- **CPU**: Multi-core processor for faster document processing
- **SSD**: For faster vector database access

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
git clone https://github.com/yourusername/offline-doc-qa.git
cd offline-doc-qa
python -m venv venv
source venv/bin/activate # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### Running Tests

Test core functionality
```bash
python -c "import chromadb; import sentence_transformers; import llama_cpp; print('All dependencies working!')"
```

Test document processing
```bash
python -m src.cli ingest --directory ./test_documents
```

Test querying
```bash
python -m src.cli query "Test question"
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Sentence Transformers** for embedding models
- **ChromaDB** for vector storage
- **llama.cpp** for local LLM inference
- **Hugging Face** for model hosting
- **TheBloke** for quantized model variants

## 📞 Support

### Common Solutions Tested in Development

This project has been tested and debugged for common Windows issues:

1. **PowerShell execution policy problems** - Solutions included
2. **Virtual environment activation** - Multiple methods provided
3. **Dependency installation conflicts** - Resolved with proper pip usage
4. **Model loading and memory management** - Optimized for mid-range hardware
5. **Document processing edge cases** - Robust error handling implemented

### Getting Help

If you encounter issues:

1. **Check this README** - Most common issues are documented above
2. **Verify your setup** using the troubleshooting section
3. **Check the [Issues](https://github.com/yourusername/offline-doc-qa/issues)** page
4. **Create a new issue** with detailed error information including:
   - Operating system and Python version
   - Complete error message
   - Steps to reproduce the issue

## 🎯 Success Indicators

Your system is working correctly when you see:

✅ All dependencies working!
INFO - Successfully ingested X chunks from Y files
🎯 Confidence: 0.XXX (with actual confidence scores)
📚 Sources Used: (with actual source citations)

---

**Built with ❤️ for privacy-conscious AI applications**

*"Your documents, your data, your machine - complete privacy guaranteed."*