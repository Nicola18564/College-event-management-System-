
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

        stage('Build and Deploy') {
            steps {
                withCredentials([file(credentialsId: 'event-env-file', variable: 'ENV_FILE')]) {
                    bat '''
                        copy /Y "%ENV_FILE%" .env
                        if errorlevel 1 exit /b 1
                    '''

                    bat 'docker compose build'

                    bat 'docker compose up -d --force-recreate'

                    bat 'docker compose ps'
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                powershell '''
                    $success = $false

                    for ($i = 1; $i -le 12; $i++) {
                        try {
                            $response = Invoke-WebRequest `
                                -UseBasicParsing `
                                -Uri "http://localhost:5000/health" `
                                -TimeoutSec 10

                            if ($response.StatusCode -eq 200) {
                                Write-Host "Application health check passed!"
                                Write-Host $response.Content
                                $success = $true
                                break
                            }
                        }
                        catch {
                            Write-Host "Waiting for application... Attempt $i of 12"
                            Start-Sleep -Seconds 5
                        }
                    }

                    if (-not $success) {
                        throw "Application health check failed after retries."
                    }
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
