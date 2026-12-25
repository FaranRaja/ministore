pipeline {
  agent any
  options { disableConcurrentBuilds(abortPrevious: true) }
  triggers { githubPush() }
  parameters { string(name: 'CLEANUP_DELAY_MIN', defaultValue: '120', description: 'Minutes to wait before cleanup') }
  environment {
    DH_USER = 'faranraja'
    TAG = "${BUILD_NUMBER}"
  }
  stages {
    stage('Code Fetch') { steps {
      checkout scm
      sh 'echo "Repo: $GIT_URL"; echo "Branch: $GIT_BRANCH"; git log -1 --oneline; git status; echo "Checkout OK"'
    } }
    stage('Build') {
      agent { docker { image 'python:3.12-slim'; reuseNode true } }
      steps { sh 'for s in frontend products orders; do python -m venv .venv/$s; .venv/$s/bin/pip install --no-cache-dir -q -r $s/requirements.txt pytest; .venv/$s/bin/python -m py_compile $s/app.py; done' }
    }
    stage('Unit Test') {
      agent { docker { image 'python:3.12-slim'; reuseNode true } }
      steps { sh 'rm -rf reports; mkdir reports; for s in frontend products orders; do (cd $s && ../.venv/$s/bin/python -m pytest --junitxml=../reports/$s.xml); done' }
      post { always { junit 'reports/*.xml' } }
    }
    stage('Docker Images') { steps {
      sh 'for s in frontend products orders; do docker build -t $DH_USER/ministore-$s:$TAG $s; done'
      withCredentials([usernamePassword(credentialsId: 'dockerhub', usernameVariable: 'U', passwordVariable: 'P')]) {
        sh 'echo "$P" | docker login -u "$U" --password-stdin; for s in frontend products orders; do docker push $DH_USER/ministore-$s:$TAG; done; docker logout'
      }
    } }
    stage('Functional Test') {
      steps { sh 'mkdir -p reports; export RUN_AS=$(id -u):$(id -g); docker compose up -d --build db products orders frontend selenium; sleep 15; docker compose run --rm tests' }
      post { always {
        junit 'reports/ui.xml'
        archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        sh 'docker compose --profile test down -v'
      } }
    }
    stage('Deploy to Kubernetes') { steps {
      sh '''
        kubectl create configmap db-init --from-file=init.sql --dry-run=client -o yaml | kubectl apply -f -
        sed "s/__USER__/$DH_USER/g; s/__TAG__/$TAG/g" k8s/app.yaml | kubectl apply -f -
        kubectl apply -f k8s/hpa.yaml
        for d in db products orders frontend; do kubectl rollout status deploy/$d --timeout=240s; done
        kubectl get deploy,pods,svc,pv,pvc,hpa
        curl -f --retry 10 --retry-delay 3 --retry-all-errors http://$(minikube ip):30500/
      '''
    } }
    stage('Monitoring') { steps { sh '''
      helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
      helm repo update
      helm upgrade --install mon prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/values.yaml --wait --timeout 10m
      kubectl apply -f monitoring/servicemonitor.yaml
    ''' } }
    stage('Cleanup') { steps {
      sleep time: params.CLEANUP_DELAY_MIN.toInteger(), unit: 'MINUTES'
      sh '''
        kubectl delete -f k8s/hpa.yaml -f monitoring/servicemonitor.yaml --ignore-not-found
        sed "s/__USER__/$DH_USER/g; s/__TAG__/$TAG/g" k8s/app.yaml | kubectl delete --ignore-not-found -f -
        kubectl delete configmap db-init --ignore-not-found
        helm uninstall mon -n monitoring
        kubectl delete namespace monitoring
        docker compose --profile test down -v --rmi all
        docker images --format "{{.Repository}}:{{.Tag}}" | grep -E "ministore" | xargs -r docker rmi -f
        docker ps -a; docker images; kubectl get all,pv,pvc
      '''
    } }
  }
}
