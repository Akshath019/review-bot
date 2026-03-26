pipeline {
    agent any

    environment {
        GROQ_API_KEY      = credentials('groq-api-key')
        GITHUB_TOKEN      = credentials('github-token')
        GITHUB_REPO       = 'Akshath019/review-bot'
        GITHUB_PR_NUMBER  = "${env.CHANGE_ID}"
        GITHUB_COMMIT_SHA = "${env.GIT_COMMIT}"
    }

    stages {
        stage('Checkout') {
            steps {
                echo '=== Stage 1: Checkout ==='
                checkout scm
            }
        }

        stage('Generate Diff') {
            steps {
                echo '=== Stage 2: Generating PR Diff ==='
                script {
                    // env.CHANGE_TARGET is 'main' or 'develop', set by Jenkins Multibranch
                    def baseBranch = env.CHANGE_TARGET ?: 'main'
                    sh """
                        git fetch origin ${baseBranch}
                        git diff FETCH_HEAD...HEAD > pr_diff.txt
                        echo "Diff file size: \$(wc -c < pr_diff.txt) bytes"
                    """
                }
            }
        }

        stage('Build Bot Image') {
            steps {
                echo '=== Stage 3: Building Docker Image ==='
                sh 'docker build -t review-bot:latest -f Dockerfile.bot .'
            }
        }

        stage('Run Review') {
            steps {
                echo '=== Stage 4: Running AI Review ==='
                sh '''
                    mkdir -p reports
                    docker run --rm \
                        -e GROQ_API_KEY=$GROQ_API_KEY \
                        -e GITHUB_TOKEN=$GITHUB_TOKEN \
                        -e GITHUB_REPO=$GITHUB_REPO \
                        -e GITHUB_PR_NUMBER=$GITHUB_PR_NUMBER \
                        -e GITHUB_COMMIT_SHA=$GITHUB_COMMIT_SHA \
                        -v "$WORKSPACE:/workspace" \
                        review-bot:latest \
                        sh -c "cp /workspace/pr_diff.txt /app/bot/pr_diff.txt && python /app/bot/main.py"
                '''
            }
        }
    }

    post {
        always {
            echo '=== Pipeline Complete ==='
        }
        cleanup {
            sh 'docker rmi review-bot:latest || true'
        }
    }
}
