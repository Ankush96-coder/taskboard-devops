// Jenkins CI/CD pipeline for TaskBoard ("pipeline as code").
// Jenkins runs ON the AWS EC2 server (see deploy/ec2-setup.sh), so "deploy" means
// "start the new container on this same machine".
//
// Flow on every push:  Checkout -> Test -> Build image -> Deploy -> Smoke test
// If any stage fails, the next stages do not run and the old version keeps running.

pipeline {
    agent any                       // run on any available Jenkins machine (here: the EC2 server itself)

    options {
        timestamps()                // time on every log line
        disableConcurrentBuilds()   // never two deploys at the same time
        buildDiscarder(logRotator(numToKeepStr: '10'))
        timeout(time: 20, unit: 'MINUTES')
    }

    environment {
        IMAGE = "taskboard:${env.BUILD_NUMBER}"   // every build gets its own image tag: taskboard:1, :2, ...
        PORT  = '80'                               // public web port on the server
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm                       // download the code of this commit from Git
                sh 'git log -1 --oneline'
            }
        }

        stage('Test') {
            steps {
                // Run pytest inside a throwaway Python container: nothing to install on the server.
                sh '''
                    docker run --rm -v "$PWD":/src -w /src python:3.12-slim \
                      sh -c "pip install -q -r requirements-dev.txt && python -m pytest -q -p no:cacheprovider"
                '''
            }
        }

        stage('Build image') {
            steps {
                script {
                    def version = sh(script: 'git rev-parse --short HEAD', returnStdout: true).trim()
                    sh "docker build --build-arg APP_VERSION=${version} -t ${IMAGE} ."
                }
            }
        }

        stage('Deploy') {
            steps {
                // Replace the running container with the new image (the data volume is kept).
                sh 'docker compose up -d --no-build --remove-orphans'
            }
        }

        stage('Smoke test') {
            steps {
                // Wait up to ~60 s for the new version to answer on /api/health.
                sh '''
                    for i in $(seq 1 20); do
                      if curl -fsS "http://localhost:${PORT}/api/health"; then echo; echo "Deploy OK"; exit 0; fi
                      sleep 3
                    done
                    echo "App did not become healthy"; docker compose logs --tail 50; exit 1
                '''
            }
        }
    }

    post {
        success { echo "Live: build ${env.BUILD_NUMBER}" }
        failure { echo 'Pipeline FAILED - check the red stage above. The previous version is still running if Deploy did not start.' }
        always  { sh 'docker image prune -f || true' }   // delete unused old images (saves disk)
    }
}
