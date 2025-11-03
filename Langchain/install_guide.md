# Installation Guide

To avoid the tiktoken/Rust compiler error, follow these steps:

## Step 1: Upgrade pip
```bash
pip install --upgrade pip
```

## Step 2: Install dependencies
```bash
pip install -r requirements.txt
```

## Step 3: Run the application
```bash
streamlit run task_planner.py
```

If you still encounter the tiktoken error, try:
```bash
pip install --upgrade setuptools wheel
pip install -r requirements.txt
```