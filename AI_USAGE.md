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

## 6. Examples of AI-Assisted Mistakes and How They Were Caught

The following examples document incorrect AI-assisted suggestions or assumptions identified during repository review. They were checked against the committed implementation rather than accepted without verification.

1. **Docker Compose database assumption:** An earlier review treated the Compose setup as though it started PostgreSQL. Inspection of the actual `docker-compose.yml` showed that it only started the API and connected to a separately running host database. The Compose file was updated to define PostgreSQL as a service with a persistent volume and health check.

2. **Benchmark size assumption:** Earlier documentation showed index timings from the 350,000-row training table, which did not prove the assignment's requested benchmark on approximately 500,000 rows. The benchmark documentation was corrected to distinguish the historical 350K measurements from the new 500K benchmark, whose timings remain pending until the script is executed on PostgreSQL.

3. **Environment example containing a credential:** The committed `.env.example` was found to contain a password value instead of a placeholder. It was replaced with a non-secret example value. If that value was ever used as a real credential, it must be rotated; editing the file does not erase it from earlier Git history.

These examples demonstrate why generated guidance and code were verified against repository files and actual execution requirements.

## 7. Declaration

AI tools were used as development assistants, not as substitutes for understanding or validating the implementation.

The project developer takes responsibility for the submitted code, technical decisions, experimental results and documentation.