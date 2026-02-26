# ⚡ Legacy Lifeline
### AI-Powered Code Modernization for Bharat

> Built for **AWS AI for Bharat Hackathon 2026** | Team: Insight Architects | Leader: BATTINA VARUN

---

## 🧠 What Is This?

Legacy Lifeline is an AI-powered developer tool that **converts old C/C++/Java code into clean, modern Python 3.12** — automatically, in seconds.

Think of it as a **"Universal Translator"** for code. It doesn't just swap syntax — it **understands the intent** of the original code and **refactors it properly** using Amazon Bedrock (Claude AI).

---

## 🏗️ Architecture

```
User (Browser)
    ↓
Streamlit Frontend (app.py)
    ↓
Amazon Bedrock (Claude 3.5 Sonnet)  ← AI Brain
    ↓
AWS Lambda (serverless backend)
    ↓
Amazon S3 (file storage)
```

---

## ⚙️ Tech Stack

| Component | Technology |
|-----------|------------|
| AI Model | Amazon Bedrock (Claude 3.5 Sonnet) |
| Backend | AWS Lambda (serverless) |
| Frontend | Streamlit |
| Storage | Amazon S3 |
| Language | Python 3.12 |
| Input Supported | C, C++, Java |

---

## 🚀 Quick Start (Local Development)

### Step 1: Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/legacy-lifeline.git
cd legacy-lifeline
```

### Step 2: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure AWS credentials
```bash
aws configure
# Enter your AWS Access Key ID
# Enter your AWS Secret Access Key
# Default region: ap-south-1
# Output format: json
```

### Step 4: Enable Amazon Bedrock
1. Go to AWS Console → Amazon Bedrock
2. Go to "Model access" in the left menu
3. Enable **Claude 3.5 Sonnet** model
4. Wait for access approval (usually instant)

### Step 5: Run the app!
```bash
streamlit run app.py
```

Open your browser to: **http://localhost:8501**

---

## 📁 Project Structure

```
legacy-lifeline/
├── app.py              ← Main Streamlit web UI
├── converter.py        ← Core AI conversion logic (Amazon Bedrock)
├── utils.py            ← S3 storage + helper functions
├── lambda_function.py  ← AWS Lambda deployment handler
├── requirements.txt    ← Python dependencies
└── README.md           ← This file
```

---

## 🌐 Deploy to AWS (for live prototype URL)

### Option A: Deploy Streamlit on EC2 (Recommended for demo)

```bash
# Launch EC2 instance (t2.micro - free tier)
# SSH into it, then:
git clone https://github.com/YOUR_USERNAME/legacy-lifeline.git
cd legacy-lifeline
pip install -r requirements.txt
aws configure  # Enter your credentials

# Run on port 80 (public access)
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Your live URL will be: `http://YOUR_EC2_IP:8501`

### Option B: AWS Lambda + API Gateway (Serverless)

Deploy `lambda_function.py` to AWS Lambda with:
- Runtime: Python 3.12
- Handler: `lambda_function.lambda_handler`
- Memory: 512 MB
- Timeout: 5 minutes
- IAM Role: With `bedrock:InvokeModel` and `s3:*` permissions

---

## 🎯 Key Features

1. **Intent-Aware Refactoring** — AI understands *what* the code does, not just *how* it looks
2. **Pythonic Conversion** — Old loops → list comprehensions, NumPy arrays, dataclasses
3. **Auto Documentation** — Generates docstrings, inline comments, and a full README
4. **Cloud-Ready Output** — Modular code ready for AWS Lambda deployment
5. **S3 Storage** — Save all conversions to Amazon S3 for later access

---

## 💰 Cost Estimate (with $100 AWS Credits)

| Service | Estimated Cost |
|---------|----------------|
| Amazon Bedrock (Claude) | ~$0.003 per conversion |
| AWS Lambda | Free tier (1M requests/month) |
| Amazon S3 | ~$0.023 per GB |
| EC2 (t2.micro) | ~$8.50/month |
| **Total for demo** | **< $20 of $100 credits** |

---

## 🇮🇳 Impact for Bharat

- India has **millions of lines** of legacy C/COBOL/Java code in government systems, banks, and PSUs
- Manual modernization takes **months and costs crores**
- Legacy Lifeline reduces this to **hours and near-zero cost**
- Enables **Digital India** transformation at scale

---

## 👥 Team

**Team Name:** Insight Architects  
**Team Leader:** BATTINA VARUN  
**Team Member:** TEKKAM YASASWINI  
**Hackathon:** AWS AI for Bharat 2026