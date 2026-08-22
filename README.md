# AI-Insight-Agent

## AI-Powered CSV Data Analysis Agent

AI-Insight-Agent allows users to ask questions about a CSV dataset using
natural language.

The system uses:

-   **Gemini Flash** to understand the user's question and explain the
    results.
-   **Pandas** to perform the actual data analysis and calculations.

------------------------------------------------------------------------

## Architecture

``` text
                    CSV DATASET
                         │
                         ▼
                    DataLoader
                         │
                         ▼
                  Dataset Profile
        Columns • Data Types • Numeric Columns
                    • Date Columns
                         │
                         ▼
                 User Question
                         │
                         ▼
                   Gemini Flash
              Understands Question
                         │
                         ▼
                  Analysis Plan
                         │
                         ▼
                     Pandas
        Filter • Group • Aggregate • Sort
                         │
                         ▼
               Calculated Data Evidence
                         │
                         ▼
                   Gemini Flash
            Generates Final Explanation
                         │
                         ▼
              Business-Friendly Answer
```

> **Gemini understands the question, Pandas analyzes the data, and
> Gemini explains the result.**

------------------------------------------------------------------------

# Setup Instructions

## 1. Clone the Repository

``` bash
git clone <your-repository-url>
cd Ai-Insight-Agent
```

Or download the project and open the project folder.

------------------------------------------------------------------------

## 2. Create a Virtual Environment

### Windows

``` bash
python -m venv venv
venv\Scripts\activate
```

After activation, you should see:

``` text
(venv)
```

in your terminal.

------------------------------------------------------------------------

## 3. Install Dependencies

Install the required packages:

``` bash
pip install pandas python-dotenv google-genai
```

Alternatively, if a `requirements.txt` file is available:

``` bash
pip install -r requirements.txt
```

Example `requirements.txt`:

``` text
pandas
python-dotenv
google-genai
```

------------------------------------------------------------------------

## 4. Configure the Gemini API Key

Create a file named `.env` in the project root.

Add your Gemini API key:

``` env
GEMINI_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual API key.

### Important

Do not hardcode your API key in Python files and do not upload the
`.env` file to GitHub.

Add this to `.gitignore`:

``` text
.env
venv/
__pycache__/
```

------------------------------------------------------------------------

## 5. Add the Dataset

Place your CSV dataset inside the `data` folder.

Example:

``` text
Ai-Insight-Agent/
│
├── app.py
├── .env
├── requirements.txt
│
└── data/
    └── dataset.csv
```

The agent dynamically reads the dataset columns and data types, allowing
it to work with different CSV datasets.

------------------------------------------------------------------------

## 6. Run the Agent

From the project root, run:

``` bash
python app.py
```

Example:

``` text
=================================================================
                 INSIGHTAGENT
              AI DATA ANALYST
=================================================================

Loading dataset...

Dataset loaded successfully!

Ask a question (type 'exit' to quit):
>
```

You can now ask questions about the dataset.

Examples:

``` text
Which city generated the highest total order value?
```

``` text
Compare the average actual delivery time across different traffic levels.
```

``` text
Why do late deliveries have a higher actual delivery time compared to non-late deliveries?
```

To exit:

``` text
exit
```

------------------------------------------------------------------------

## End-to-End Workflow

``` text
1. Start the application
        ↓
2. Load the CSV dataset
        ↓
3. Create a dataset profile
        ↓
4. User asks a question
        ↓
5. Gemini understands the required analysis
        ↓
6. Pandas performs the calculations
        ↓
7. Calculated evidence is generated
        ↓
8. Gemini explains the evidence
        ↓
9. Final business-friendly answer is displayed
```

The core calculations are performed by **Pandas on the actual dataset**,
while Gemini is used for **natural-language understanding and
explanation**.
