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
- **Testing:** pytest, mongomock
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
## 2. Create a `.env` file
```
MONGO_URI=<your-mongodb-connection-string>
SECRET_KEY=<your-secret-key>
MONGO_DBNAME=studentDB
```
`MONGO_DBNAME` is optional. Never commit `.env`.
## 3. Start the app
```bash
python app.py
```
Open http://localhost:5000. The health check is at http://localhost:5000/health and returns `"status": "ok"` when MongoDB is reachable.
![Health check](images/Picture3.png)
![Student list](images/Picture6.png)
![Update student](images/Picture7.png)
Data stored in MongoDB:
![MongoDB data](images/Picture8.png)
## 4. Run the tests
```bash
python -m pytest -v
```
The app needs `MONGO_URI` and `SECRET_KEY` to start, so set them before testing. The tests use an in-memory database.
![Test results](images/Picture9.png)
# Run with Docker
```bash
docker build -t student-app .
docker run -d -p 5000:5000 --env-file .env student-app
```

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
## 6. Create an IAM user for GitHub Actions
Attach `AmazonEC2ContainerRegistryPowerUser` and create an access key.
# Email Setup
In your Google account, turn on 2-Step Verification and create an App Password. Use it as `SMTP_PASSWORD`.
![Email Set Up](images/Picture10.png)
# GitHub Actions Secrets
Go to Settings → Secrets and variables → Actions and add:

## GitHub Actions Secrets Configuration

Configure the following secrets under **GitHub Repository → Settings → Secrets and variables → Actions → New repository secret**.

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

# Results

1. **Docker Image Successfully Pushed to Amazon ECR**

   ![Images in ECR](images/Picture20.png)

2. **Flask Application Successfully Deployed on AWS EC2**

   ![App on EC2](images/Picture21.png)

3. **Student Successfully Added to the Application on EC2**

   ![Student added on EC2](images/Picture23.png)

4. **CI/CD Pipeline Success Email Notification**

   ![Success email](images/Picture24.png)

5. **CI/CD Pipeline Failure Email Notification**

   ![Failure email](images/Picture25.png)

