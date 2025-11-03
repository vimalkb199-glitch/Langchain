# Task Planner Agent

A simple task planning agent built with LangChain and Streamlit.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set your Google API key in `.env`:
```
GOOGLE_API_KEY=your_actual_api_key_here
```

3. Run the application:
```bash
streamlit run task_planner.py
```

## Usage

1. Enter a task description in the text area
2. Click "Generate Plan" to get a step-by-step breakdown
3. The agent will provide actionable steps for your task