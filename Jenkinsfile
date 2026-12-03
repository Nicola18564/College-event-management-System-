
pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                echo 'Project source code is available in workspace'
                checkout scm
            }
        }

        stage('Validate Python') {
    steps {
        bat '"C:\\Users\\ladyb\\AppData\\Local\\Programs\\Python\\Python311\\python.exe" -m compileall -q app.py'
    }
}
        }

        stage('Validate Docker') {
            steps {
                bat 'docker compose config -q'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat 'docker compose build'
            }
        }

        stage('Deploy Application') {
            steps {
                bat 'docker compose up -d'
            }
        }

        stage('Verify Deployment') {
            steps {
                powershell '''
                    $response = Invoke-WebRequest `
                        -Uri "http://localhost:5000/health" `
                        -TimeoutSec 60

                    if ($response.StatusCode -ne 200) {
                        throw "Health check failed"
                    }

                    Write-Host "Application deployed successfully!"
                '''
            }
        }
    }

    post {
        success {
            echo 'CI/CD Pipeline completed successfully!'
        }
        failure {
            echo 'Pipeline failed. Check Console Output.'
        }
    }
}
