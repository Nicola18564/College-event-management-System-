
pipeline {
    agent any

    stages {
        stage('Validate Python') {
            steps {
                bat '"C:\\Users\\ladyb\\AppData\\Local\\Programs\\Python\\Python311\\python.exe" -m compileall -q app.py'
            }
        }

        stage('Validate Docker') {
            steps {
                bat 'docker --version'
                bat 'docker compose version'
            }
        }

        stage('Build Docker Image') {
            steps {
                bat 'docker compose build'
            }
        }

        stage('Deploy Application') {
            steps {
                withCredentials([file(credentialsId: 'event-env-file', variable: 'ENV_FILE')]) {
                    bat '''
                        copy /Y "%ENV_FILE%" .env
                        if errorlevel 1 exit /b 1
                    '''

                    bat 'docker compose up -d --force-recreate'

                    bat '''
                        docker compose ps
                    '''
                }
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
        always {
            bat 'if exist .env del /Q .env'
        }

        success {
            echo 'CI/CD Pipeline completed successfully!'
        }

        failure {
            echo 'Pipeline failed. Check Console Output.'
        }
    }
}
