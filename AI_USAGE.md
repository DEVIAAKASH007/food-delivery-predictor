# AI Usage Disclosure

## 1. Overview

AI tools were used as development assistants during the implementation of the Food Delivery Time Prediction project.

The primary purpose was to accelerate development, support technical problem-solving, improve code quality, and assist with documentation.

All AI-assisted outputs were reviewed, executed, tested, and adapted as part of the project development process.

## 2. AI Tools Used

| Tool | Purpose |
|---|---|
| ChatGPT | Project planning, implementation guidance, debugging, code explanations and documentation |
| VS Code | Development environment and code editing |

## 3. Areas Where AI Assistance Was Used

### 3.1 Project Planning
- Breaking down the hackathon requirements into implementation stages.
- Planning the dataset generation and chronological splitting workflow.
- Designing the machine learning and deployment architecture.

### 3.2 Data Generation and Processing
- Assistance with synthetic dataset generation logic.
- Reviewing feature-generation assumptions.
- Debugging data preprocessing and missing-value handling.
- Reviewing chronological train, validation and test splitting.

### 3.3 SQL and Database Engineering
- Assistance with PostgreSQL schema design.
- Developing historical feature queries.
- Reviewing timestamp-based leakage prevention.
- Understanding and interpreting query execution plans.
- Debugging database integration.

### 3.4 Machine Learning
- Assistance with preprocessing pipelines and model implementation.
- Comparing regression models.
- Understanding evaluation metrics such as MAE, RMSE and R².
- Assistance with SHAP-based model explainability.
- Reviewing festival-season distribution-shift evaluation.

### 3.5 API and Deployment
- Assistance with FastAPI implementation.
- Pydantic request validation and API structure.
- Dockerfile and Docker Compose configuration.
- Debugging API and database integration.

### 3.6 Documentation
- Assistance with preparing README.md, DATA.md and technical documentation.
- Reviewing project descriptions and implementation explanations.

## 4. Human Review and Validation

AI-generated suggestions were not treated as automatically correct.

The development process included:

- Reviewing generated code before using it.
- Running Python scripts and resolving execution errors.
- Testing database connectivity and SQL queries.
- Checking model evaluation results.
- Running API tests.
- Verifying Docker deployment.
- Reviewing historical feature generation to identify and correct temporal leakage.

The developer remains responsible for understanding, maintaining and explaining the submitted implementation.

## 5. Limitations of AI Assistance

AI-generated code and explanations may contain errors or assumptions.

Therefore, outputs were checked against the actual project implementation and execution results.

Model performance, database query results and deployment status are based on project execution rather than AI-generated estimates.

## 6. Declaration

AI tools were used as development assistants, not as substitutes for understanding or validating the implementation.

The project developer takes responsibility for the submitted code, technical decisions, experimental results and documentation.