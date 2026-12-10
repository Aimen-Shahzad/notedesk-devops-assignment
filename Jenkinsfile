pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        buildDiscarder(logRotator(numToKeepStr: '15'))
        timestamps()
        timeout(time: 25, unit: 'MINUTES')
    }

    triggers {
        githubPush()
    }

    environment {
        COMPOSE_PROJECT_NAME = 'notedesk'
        APP_IMAGE = "notedesk-app:${BUILD_NUMBER}"
        TEST_IMAGE = "notedesk-selenium:${BUILD_NUMBER}"
        APP_PORT = '8000'
        REPORT = 'reports/report.xml'
    }

    stages {
        stage('Code Linting') {
            steps {
                deleteDir()
                checkout scm
                sh '''
                    docker run --rm -v "$PWD:/src:ro" -w /src python:3.12-slim-bookworm \
                        sh -ec 'pip install --quiet ruff==0.13.2; ruff check --no-cache .'
                '''
            }
        }

        stage('Code Build') {
            steps {
                sh '''
                    docker run --rm -v "$PWD:/src:ro" -w /src python:3.12-slim-bookworm sh -ec '
                        pip install --quiet -r requirements.txt
                        pip check
                        PYTHONPYCACHEPREFIX=/tmp/notedesk-build python -m compileall app.py
                        flask --app app routes
                    '
                '''
            }
        }

        stage('Containerized Deployment') {
            steps {
                script {
                    docker.build(env.APP_IMAGE)
                }
                withCredentials([string(credentialsId: 'notedesk-db-password', variable: 'DB_PASSWORD')]) {
                    sh '''
                        docker compose up -d --wait --wait-timeout 100
                        docker compose ps
                        curl --fail --silent --show-error "http://127.0.0.1:$APP_PORT/health"
                    '''
                }
            }
        }

        stage('Containerized Selenium Testing') {
            steps {
                script {
                    docker.build(env.TEST_IMAGE, 'selenium')
                }
                sh '''
                    mkdir -p reports
                    docker run --rm --network "${COMPOSE_PROJECT_NAME}_default" --shm-size 512m \
                        --user "$(id -u):$(id -g)" --env HOME=/tmp \
                        --env BASE_URL=http://app:8000 \
                        --mount "type=bind,src=$PWD/reports,dst=/reports" "$TEST_IMAGE"
                '''
            }
            post {
                cleanup {
                    sh(returnStatus: true, script: 'docker image rm "$TEST_IMAGE" >/dev/null 2>&1')
                }
            }
        }
    }

    post {
        always {
            script {
                if (fileExists(env.REPORT)) {
                    junit testResults: env.REPORT
                } else {
                    sh 'mkdir -p reports'
                    writeFile file: env.REPORT, text: '''<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="selenium" tests="1" failures="0" errors="0" skipped="1">
  <testcase classname="pipeline" name="selenium_report_unavailable">
    <skipped message="The pipeline exited before the Selenium runner produced a report. See the Jenkins console output."/>
  </testcase>
</testsuite>
'''
                }
            }
            archiveArtifacts artifacts: env.REPORT, fingerprint: true
        }
        cleanup {
            emailext to: env.NOTEDESK_NOTIFY_TO,
                subject: "NoteDesk #${env.BUILD_NUMBER} - ${currentBuild.currentResult}",
                body: """Build number: ${env.BUILD_NUMBER}
Status: ${currentBuild.currentResult}
Jenkins build URL: ${env.BUILD_URL}

The JUnit XML report (report.xml) is attached.
""",
                attachmentsPattern: env.REPORT
        }
    }
}
