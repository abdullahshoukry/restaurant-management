pipeline {
    agent any

    environment {
        IMAGE_NAME = 'restaurant-management'
        CONTAINER_NAME = 'restaurant_app'
    }

    stages {
        stage('Checkout') {
            steps {
                echo 'Checking out source code...'
                checkout scm
            }
        }

        stage('Build') {
            steps {
                echo 'Building Docker image...'
                sh 'docker build -t ${IMAGE_NAME}:${BUILD_NUMBER} .'
                sh 'docker tag ${IMAGE_NAME}:${BUILD_NUMBER} ${IMAGE_NAME}:latest'
            }
        }

        stage('Test') {
            steps {
                echo 'Running pytest tests...'
                sh '''
                    docker run --rm \
                        -e MYSQL_HOST=localhost \
                        -e MYSQL_USER=test \
                        -e MYSQL_PASSWORD=test \
                        -e MYSQL_DB=test_db \
                        -e SECRET_KEY=test-secret \
                        -e TESTING=true \
                        ${IMAGE_NAME}:latest \
                        python -m pytest tests/ -v --tb=short
                '''
            }
        }

        stage('Deploy') {
            steps {
                echo 'Deploying with docker-compose...'
                sh 'docker-compose down || true'
                sh 'docker-compose up -d --build'
                echo 'Application deployed at http://localhost:5000'
            }
        }
    }

    post {
        success {
            echo 'Pipeline succeeded!'
        }
        failure {
            echo 'Pipeline failed!'
            sh 'docker-compose down || true'
        }
    }
}
