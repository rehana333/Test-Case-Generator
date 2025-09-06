# 🧪 Test Case Generator

**Automatically generate comprehensive test cases from plain-English requirements using AI/NLP.**

## 🚀 Quick Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt --user
   ```

2. **Download NLP model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

3. **Run the app:**
   ```bash
   python app.py
   ```

4. **Open in browser:**
   - Professional: `http://127.0.0.1:5000`
   - Simple: `http://127.0.0.1:5000/simple`

## 📖 How to Use

1. **Enter requirements** in plain English:
   ```
   User should be able to login with valid credentials
   Admin can create new products in the catalog
   ```

2. **Choose format**: View Online or Download File

3. **Click Generate** - Get 4 types of test cases automatically!

## 🎯 What You Get

For each requirement, generates:
- ✅ **Positive Tests** - Valid scenarios
- ❌ **Negative Tests** - Invalid inputs  
- 🔄 **Boundary Tests** - Min/max values
- ⚠️ **Edge Cases** - Empty/null/special chars

## 📁 Project Structure

```
test-case-generator/
├── app.py              # Flask web app
├── test_generator.py   # NLP engine
├── requirements.txt    # Dependencies
├── templates/
│   ├── index.html     # Professional UI
│   └── simple.html    # Simple UI
└── outputs/           # Generated files
```

## 🛠️ Tech Stack

- **Flask** - Web framework
- **spaCy** - NLP processing
- **NLTK** - Language toolkit

## 🔧 Troubleshooting

**Module not found error:**
```bash
pip install -r requirements.txt --user
```

**SpaCy model missing:**
```bash
python -m spacy download en_core_web_sm
```

---

**Ready to use! 🌟 Both interfaces work perfectly with view online and download options.**

 