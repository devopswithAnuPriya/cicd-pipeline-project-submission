# Student Registration System: CI/CD Pipeline on AWS
A Flask web application to manage student records, with MongoDB as the database. Users can add, view, update and delete students. Every push to `main` is tested, packaged with Docker, pushed to Amazon ECR and deployed to EC2 by GitHub Actions, followed by an email notification.
# Features
List, add, update and delete students
`/health` endpoint that checks the MongoDB connection
Automated tests with pytest and mongomock
Docker image that runs Gunicorn as a non-root user
Automated deployment with success and failure emails

# Tech Stack

- **Backend:** Python 3.12, Flask, Gunicorn
- **Database:** MongoDB (Flask-PyMongo)
- **Frontend:** HTML, Jinja2, Bootstrap 5
- **Testing:** pytest
- **CI/CD:** GitHub Actions
- **Cloud:** Amazon ECR, EC2, IAM, Elastic IP

# Pipeline Flow
```

    A[Push to main] --> B[Run tests] --> C[Build Docker image] --> D[Push to ECR] --> E[Deploy to EC2] --> F[Email result]
```
A failed stage stops the later build and deploy stages, and the email is still sent.
# Project Structure
```
.
├── .github/workflows/ci-cd.yml
├── templates/
├── images/
├── app.py
├── test_app.py
├── requirements.txt
├── Dockerfile
└── .dockerignore
```
# Run Locally
## 1. Clone and create a virtual environment
```bash
git clone https://github.com/devopswithAnuPriya/cicd-pipeline-project-submission.git
cd cicd-pipeline-project-submission
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux / macOS
pip install -r requirements.txt
```
![Virtual environment](images/Picture1.png)
## 2. Adding Health Route to app.py
![Virtual environment](images/Picture2.png)
## 3. Testing the App Locally
```bash
python app.py
```
Open http://localhost:5000. The health check is at http://localhost:5000/health and returns `"status": "ok"` when MongoDB is reachable.
![Health check](images/Picture3.png)
![Student list](images/Picture6.png)
![Update student](images/Picture7.png)
### Data stored in MongoDB:
![MongoDB data](images/Picture8.png)
## 4. Run the tests
```bash
python -m pytest -v
```
![Test results](images/Picture9.png)
## Dockerfile

This Dockerfile containerizes the Flask application using Python 3.12, installs the required dependencies, configures a non-root user for security, and runs the application using Gunicorn.

```dockerfile
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Prevent Python from generating bytecode
ENV PYTHONDONTWRITEBYTECODE=1

# Display Python logs immediately
ENV PYTHONUNBUFFERED=1

# Create non-root user
RUN useradd -m appuser

# Copy dependencies
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files with correct ownership
COPY --chown=appuser:appuser app.py .
COPY --chown=appuser:appuser templates ./templates

# Run as non-root user
USER appuser

# Application port
EXPOSE 5000

# Start Flask application using Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "4", "app:app"]

```

# Email Setup
In your Google account, turn on 2-Step Verification and create an App Password. Use it as `SMTP_PASSWORD`.
![Email Set Up](images/Picture10.png)

# AWS Setup
## 1. Create an ECR repository
Create a private repository, for example `cicd-flask-project`.
![ECR repository](images/Picture11.png)
## 2. Create an IAM role for EC2
Attach `AmazonEC2ContainerRegistryReadOnly` so the server can pull images.
![EC2 IAM role](images/Picture12.png)
## 3. Launch the EC2 instance
Launch an Amazon Linux instance (t3.micro), assign the IAM role, and allow inbound ports 22 (SSH) and 5000 (app).
![EC2 instance](images/Picture13.png)
![Security group](images/Picture14.png)
## 4. Attach an Elastic IP
This keeps the server address the same after restarts.
![Elastic IP](images/Picture15.png)
## 5. Install Docker on EC2
```bash
sudo dnf install docker -y
sudo systemctl start docker
sudo systemctl enable docker
sudo systemctl status docker
sudo usermod -aG docker ec2-user
newgrp docker
docker --version
```
![Docker on EC2](images/Picture17.png)


# GitHub Actions Secrets

### 1.	Attaching policy “AmazonEC2ContainerRegistryPowerUser” and creating an access key for GitHub Actions
![Docker on EC2](images/Picture18.png)

Go to Settings → Secrets and variables → Actions and add:

## GitHub Actions Secrets Configuration

Configure the following secrets under **GitHub Repository → Settings → Secrets and variables → Actions → New repository secret**.
![Docker on EC2](images/Picture19.png)

| Secret Name | Description / Example Value |
|---|---|
| `AWS_ACCESS_KEY_ID` | IAM user access key ID |
| `AWS_SECRET_ACCESS_KEY` | IAM user secret access key |
| `AWS_REGION` | AWS region, e.g. `us-east-1` |
| `ECR_REPOSITORY` | Amazon ECR repository name |
| `EC2_HOST` | EC2 instance Elastic IP |
| `EC2_USER` | `ec2-user` |
| `EC2_SSH_KEY` | Private key of the EC2 key pair |
| `MONGO_URI` | MongoDB Atlas connection string |
| `SECRET_KEY` | Flask application secret key |
| `SMTP_SERVER` | `smtp.gmail.com` |
| `SMTP_USERNAME` | Sender Gmail address |
| `SMTP_PASSWORD` | Gmail App Password |
| `MAIL_TO` | Recipient email address |

# CI/CD Workflow
The workflow is in `.github/workflows/ci-cd.yml` and runs on every push to `main`:
Check out the code, set up Python and install dependencies.
Run the tests.
Log in to AWS and ECR.
Build the image, tag it with the commit SHA and push it.
SSH to EC2, pull the image and replace the `flask-app` container.
Check that the home page responds (up to 30 attempts).
Email the result, including any failed stage.

## CI/CD Pipeline YAML

The following GitHub Actions workflow automates the complete CI/CD process, including testing, Docker image creation, pushing the image to Amazon ECR, deploying the application on AWS EC2, and sending email notifications for success or failure.

```yaml
name: CI-CD

on:
  push:
    branches: [main]

concurrency:
  group: deploy-production
  cancel-in-progress: false

jobs:
  pipeline:
    runs-on: ubuntu-latest

    env:
      IMAGE_TAG: ${{ github.sha }}

    steps:
      - name: Checkout
        id: checkout
        uses: actions/checkout@v4

      - name: Set up Python
        id: setup
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: Install dependencies
        id: install
        run: pip install -r requirements.txt

      - name: Test
        id: test
        run: python -m pytest -v

      - name: Configure AWS credentials
        id: aws
        uses: aws-actions/configure-aws-credentials@v4
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ secrets.AWS_REGION }}

      - name: Log in to ECR
        id: ecr
        uses: aws-actions/amazon-ecr-login@v2

      - name: Build
        id: build
        env:
          IMAGE: ${{ steps.ecr.outputs.registry }}/${{ secrets.ECR_REPOSITORY }}:${{ github.sha }}
        run: docker build -t "$IMAGE" .

      - name: Push to ECR
        id: push
        env:
          IMAGE: ${{ steps.ecr.outputs.registry }}/${{ secrets.ECR_REPOSITORY }}:${{ github.sha }}
        run: docker push "$IMAGE"

      - name: Deploy to EC2
        id: deploy
        env:
          IMAGE: ${{ steps.ecr.outputs.registry }}/${{ secrets.ECR_REPOSITORY }}:${{ github.sha }}
          SSH_KEY: ${{ secrets.EC2_SSH_KEY }}
          TARGET: ${{ secrets.EC2_USER }}@${{ secrets.EC2_HOST }}
          MONGO_URI: ${{ secrets.MONGO_URI }}
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
        run: |
          install -m 600 /dev/null key.pem
          printf '%s\n' "$SSH_KEY" > key.pem
          SSH_OPTS="-i key.pem -o StrictHostKeyChecking=accept-new"

          printf 'MONGO_URI=%s\nSECRET_KEY=%s\n' "$MONGO_URI" "$SECRET_KEY" |
            ssh $SSH_OPTS "$TARGET" 'umask 077; cat > app.env'

          scp $SSH_OPTS scripts/deploy.sh "$TARGET:deploy.sh"
          ssh $SSH_OPTS "$TARGET" "bash deploy.sh '$IMAGE'"

      - name: Notify by email
        if: ${{ !cancelled() }}
        continue-on-error: true
        env:
          STATUS: ${{ job.status }}
          STEPS: ${{ toJSON(steps) }}
          BRANCH: ${{ github.ref_name }}
          RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
          TARGET: ${{ secrets.EC2_HOST }}
          REPO: ${{ secrets.ECR_REPOSITORY }}
          SMTP_SERVER: ${{ secrets.SMTP_SERVER }}
          SMTP_USERNAME: ${{ secrets.SMTP_USERNAME }}
          SMTP_PASSWORD: ${{ secrets.SMTP_PASSWORD }}
          MAIL_TO: ${{ secrets.MAIL_TO }}
        run: |
          python3 - <<'PY'
          import json, os, smtplib, ssl
          from email.message import EmailMessage

          e = os.environ
          steps = json.loads(e["STEPS"])
          sha = e["IMAGE_TAG"]

          stages = {
              "checkout": "Checkout",
              "setup": "Python setup",
              "install": "Install dependencies",
              "test": "Tests",
              "aws": "AWS authentication",
              "ecr": "ECR login",
              "build": "Docker build",
              "push": "ECR push",
              "deploy": "EC2 deployment"
          }

          failed = next(
              (label for key, label in stages.items()
               if steps.get(key, {}).get("outcome") == "failure"),
              "Pipeline setup"
          )

          if e["STATUS"] == "success":
              subject = f"SUCCESS: {sha[:7]} deployed from {e['BRANCH']}"
              body = (
                  "Deployment succeeded!\n\n"
                  f"Commit: {sha}\n"
                  f"Branch: {e['BRANCH']}\n"
                  f"ECR Image: {e['REPO']}:{sha}\n"
                  f"EC2 Target: {e['TARGET']}\n"
                  f"Pipeline: {e['RUN_URL']}\n"
              )
          else:
              subject = f"FAILURE: {sha[:7]} on {e['BRANCH']}"
              body = (
                  "Deployment pipeline failed.\n\n"
                  f"Failed stage: {failed}\n"
                  f"Commit: {sha}\n"
                  f"Branch: {e['BRANCH']}\n"
                  f"Pipeline logs: {e['RUN_URL']}\n"
              )

          msg = EmailMessage()
          msg["Subject"] = subject
          msg["From"] = e["SMTP_USERNAME"]
          msg["To"] = e["MAIL_TO"]
          msg.set_content(body)

          with smtplib.SMTP(e["SMTP_SERVER"], 587, timeout=30) as server:
              server.starttls(context=ssl.create_default_context())
              server.login(e["SMTP_USERNAME"], e["SMTP_PASSWORD"])
              server.send_message(msg)

          print("Email notification sent successfully.")
          PY
```
# Successful Pipeline Execution
 ![Pipeline Execution success](images/pipeline.png)

# Results

1. **Docker Image Successfully Pushed to Amazon ECR**

   ![Images in ECR](images/Picture20.png)

2. **Flask Application Successfully Deployed on AWS EC2**

   ![App on EC2](images/Picture21.png)

3. **Student Successfully Added to the Application on EC2**

   ![Student added on EC2](images/Picture23.png)
   ![Student added on EC2](images/reg2.png)
4. **Student records on Mongodb**

   
   ![Student added on EC2](images/mongodb.png)

5. **CI/CD Pipeline Success Email Notification**

   ![Success email](images/Picture24.png)

6. **CI/CD Pipeline Failure Email Notification**

   ![Failure email](images/Picture25.png)

