===============================================================================
        TASKBOARD - LEARN PYTHON, GIT, DOCKER, JENKINS, GITLAB CI/CD AND AWS
                     by building and deploying ONE real web app
===============================================================================

Skills on your list:  Python, Jenkins, GitLab CI/CD, AWS, Docker, Git.
This project teaches all six with practice. You will:
  1. build a small web app in Python (FastAPI)            -> Python
  2. save every change with Git and push to GitHub/GitLab  -> Git
  3. package the app into a Docker image                   -> Docker
  4. rent a Linux server on AWS (EC2)                      -> AWS
  5. make Jenkins test + deploy it on every push           -> Jenkins, CI/CD
  6. do the same with GitLab's built-in pipelines          -> GitLab CI/CD

Read one PART at a time. Type every command yourself (don't copy-paste blindly),
look at the output, and only then go on. That is how it sticks.

Everything in this folder already works: 5 automatic tests pass, the Docker
image builds and runs, and data survives container restarts (checked on 26-Nov-2026).

-------------------------------------------------------------------------------
CONTENTS
-------------------------------------------------------------------------------
 PART 1   What we build (the big picture)
 PART 2   Words you must know (DevOps dictionary)
 PART 3   Folder structure - every file explained
 PART 4   The code, explained (FastAPI app, database, web page, tests)
 LAB 1    Python + FastAPI: run the app on your PC
 LAB 2    Testing with pytest
 LAB 3    Git: save your work, branches, push to GitHub / GitLab
 LAB 4    Docker: image, container, volume, Compose
 PART 5   CI/CD explained (what happens when you push)
 LAB 5    AWS: create a server (EC2), connect with SSH
 LAB 5B   FREE TIER QUICK DEPLOY (live for a few minutes, then delete)
 LAB 6    Jenkins: CI/CD that deploys to AWS
 LAB 7    GitLab CI/CD: the same pipeline the GitLab way
 LAB 8    The full loop: change code -> push -> live in 2 minutes
 PART 6   Rollback: undo a bad deploy
 PART 7   Troubleshooting
 PART 8   Interview questions (with short answers)
 PART 9   Command cheat sheet
 PART 10  Cost and cleanup (do not get an AWS bill!)


===============================================================================
PART 1 - WHAT WE BUILD (THE BIG PICTURE)
===============================================================================

TaskBoard = a to-do list website. Add a task, tick it done, delete it.
Small on purpose: the APP is simple so you can focus on DevOps.

   YOU (developer)                                         USERS
       |                                                     ^
       | git push                                            | http://SERVER-IP
       v                                                     |
  +-----------+   webhook /    +---------------------+       |
  |  GitHub   |   polling      |  CI/CD tool          |      |
  |  or       | -------------> |  Jenkins  OR  GitLab | -----+
  |  GitLab   |                |  1. checkout code    |  deploy
  +-----------+                |  2. run tests        |
                               |  3. build Docker img |
                               |  4. deploy           |
                               |  5. smoke test       |
                               +----------+-----------+
                                          |
                                          v
                     +---------------- AWS EC2 server (Ubuntu) ------------+
                     |  Docker                                             |
                     |   [container "web": FastAPI app on port 8000]       |
                     |        |  published on port 80 of the server        |
                     |        '-> volume "taskboard-data" (SQLite file)    |
                     |  (Jenkins also lives here, on port 8080)            |
                     +-----------------------------------------------------+

Inside the app:
   Browser --HTTP--> FastAPI (app/main.py) --> db.py --> SQLite file (tasks.db)
     ^                    |
     '--- index.html <----'   (the page calls /api/tasks with JavaScript fetch)


===============================================================================
PART 2 - WORDS YOU MUST KNOW (DEVOPS DICTIONARY)
===============================================================================

PYTHON SIDE
 virtual environment (venv)  A private folder of Python libraries for ONE project
                             (.venv/). Projects don't fight over versions.
 pip                         Installs Python libraries: pip install -r requirements.txt
 requirements.txt            The list of libraries (with exact versions) the app needs.
 FastAPI                     A Python framework for building web APIs, fast and simple.
 Uvicorn                     The server program that runs a FastAPI app.
 API / endpoint              A URL the program answers, e.g. GET /api/tasks
 REST                        Style of API: URL = thing, HTTP method = action
                             (GET read, POST create, PATCH change, DELETE remove).
 JSON                        The data format: {"title": "Learn Docker"}
 status code                 200 OK, 201 created, 204 deleted, 404 not found,
                             422 bad input, 500 server error.
 pytest                      Runs automatic tests.

GIT SIDE
 Git                         Version control: saves snapshots (commits) of your code.
 repository (repo)           A project folder tracked by Git.
 commit                      One saved snapshot with a message ("add delete button").
 branch                      A separate line of work (main, feature/login).
 merge                       Bring one branch's changes into another.
 remote / origin             The copy of your repo on GitHub/GitLab.
 push / pull                 Send commits to the remote / get commits from it.
 pull request (PR) /         A request to merge a branch, where others review it
 merge request (MR)          (GitHub calls it PR, GitLab calls it MR).

DOCKER SIDE
 Docker                      Packs an app + everything it needs into one box that runs
                             the same everywhere ("works on my machine" solved).
 Dockerfile                  The recipe to build the box.
 image                       The built box (read-only), e.g. taskboard:7
 container                   A RUNNING copy of an image.
 tag                         Image version label: taskboard:local, taskboard:7, :a1b2c3d
 registry                    A store for images: Docker Hub, GitLab Container Registry, AWS ECR.
 port mapping  -p 80:8000    Outside port 80 -> port 8000 inside the container.
 volume                      Storage that lives OUTSIDE the container, so data survives
                             when the container is replaced.
 Docker Compose              A YAML file that describes how to run containers;
                             one command starts everything.
 layer / cache               Each Dockerfile line is a layer; unchanged layers are reused.

CI/CD SIDE
 CI  (Continuous Integration)   On every push: build + run tests automatically.
 CD  (Continuous Delivery /     After CI passes: deploy automatically.
      Deployment)
 pipeline                    The list of automatic steps: test -> build -> deploy.
 stage / job                 One step (or group of steps) of a pipeline.
 Jenkins                     A CI/CD server you install yourself. Pipeline file: Jenkinsfile.
 GitLab CI/CD                CI/CD built into GitLab. Pipeline file: .gitlab-ci.yml.
 runner / agent              The machine that executes pipeline jobs.
 artifact                    A file a pipeline produces (here: the Docker image).
 smoke test                  A quick "is it alive?" check right after deploying.
 webhook                     GitHub/GitLab calls Jenkins the moment you push.
 secret / credential         Passwords and keys stored in Jenkins/GitLab, never in Git.

AWS SIDE
 AWS                         Amazon Web Services: rent computers and services by the hour.
 region                      A data-centre location, e.g. ap-south-1 = Mumbai.
 EC2                         A virtual server you rent ("instance").
 AMI                         The operating system image for EC2 (we use Ubuntu 24.04).
 instance type               Server size: t3.micro (1 GB, free tier), t3.small (2 GB).
 key pair (.pem)             The private key file you use to log in with SSH.
 security group              The server's firewall: which ports are open, to whom.
 Elastic IP                  A fixed public IP address (otherwise it changes on restart).
 IAM                         Users, roles and permissions. Never use the root account daily.
 SSH                         Secure remote login to the server's terminal (port 22).
 ECR                         AWS's Docker image registry (optional, explained in LAB 7).


===============================================================================
PART 3 - FOLDER STRUCTURE (EVERY FILE EXPLAINED)
===============================================================================

10-taskboard-devops/
|-- README.txt ............ this guide
|-- app/                    THE PYTHON WEB APP
|   |-- __init__.py ....... makes "app" a Python package (so "app.main" works)
|   |-- main.py ........... FastAPI: all URLs (routes) of the app
|   |-- db.py ............. all database code (SQLite)
|   '-- static/index.html . the web page (HTML + a little JavaScript)
|-- tests/test_api.py ..... 5 automatic tests (pytest)
|-- requirements.txt ...... libraries the app needs to RUN (fastapi, uvicorn)
|-- requirements-dev.txt .. + libraries to TEST (pytest, httpx)
|-- pytest.ini ............ pytest settings (where tests are)
|-- Dockerfile ............ recipe for the Docker image
|-- .dockerignore ......... files NOT copied into the image
|-- docker-compose.yml .... how to run the container (port, volume, restart)
|-- Jenkinsfile ........... the Jenkins pipeline (CI/CD)
|-- .gitlab-ci.yml ........ the GitLab pipeline (CI/CD)
|-- deploy/ec2-setup.sh ... one-time setup of the AWS server (Docker + Jenkins)
|-- .gitignore ............ files Git must not save (.venv, data, keys)
'-- .gitattributes ........ keep Linux line endings for server files


===============================================================================
PART 4 - THE CODE, EXPLAINED
===============================================================================

4.1 app/main.py (the web app)
  app = FastAPI(...)                 creates the web application
  @app.get("/api/health")            "when someone does GET /api/health, run this"
  def health(): return {...}         FastAPI turns the dict into JSON automatically
  class TaskIn(BaseModel):           Pydantic model = what valid input looks like:
      title: str = Field(min_length=1, max_length=200)
                                     an empty or 500-character title -> automatic 422
  @app.post("/api/tasks", status_code=201)
  def create_task(body: TaskIn):     FastAPI reads the JSON body, checks it with TaskIn
  raise HTTPException(404, "...")    send an error to the client
  lifespan -> db.init_db()           runs once at startup: create the table
  APP_VERSION                        read from an environment variable that the
                                     pipeline sets to the Git commit -> you SEE which
                                     version is live (top of the page and /api/health)

4.2 app/db.py (the database)
  - SQLite = a database in ONE file. Perfect for learning and small apps.
  - db_path(): the file location comes from the APP_DB environment variable
    (Docker sets it to /data/tasks.db, which is inside the volume).
  - connect(): opens the file, gives it to you, saves (commit) and closes it.
  - SQL used:
      CREATE TABLE tasks (id, title, done, created_at)
      INSERT INTO tasks (title) VALUES (?)
      SELECT * FROM tasks ORDER BY done, id DESC
      UPDATE tasks SET done = ? WHERE id = ?
      DELETE FROM tasks WHERE id = ?
    The "?" placeholders are filled in by SQLite safely -> no SQL injection.

4.3 app/static/index.html (the frontend)
  - One HTML page. JavaScript fetch() calls the API:
      fetch("/api/tasks")                       -> list
      fetch("/api/tasks", {method:"POST", ...}) -> add
  - After every change it reloads the list.

4.4 tests/test_api.py (the tests)
  - fixture "client": each test gets a NEW empty database in a temp folder and a
    TestClient that calls the app without starting a real server.
  - A test = arrange -> act -> assert:
        r = client.post("/api/tasks", json={"title": "Learn Docker"})   # act
        assert r.status_code == 201                                       # assert
  - These are what CI runs. Red test = no deploy.


===============================================================================
LAB 1 - PYTHON + FASTAPI: RUN THE APP ON YOUR PC
===============================================================================
Needs: Python 3.10+ (you have 3.10.11). Windows PowerShell:

  cd C:\Users\Ankus\OneDrive\Desktop\AI-Anks\AI\10-taskboard-devops
  python -m venv .venv                     # 1. private library folder (already done once)
  .venv\Scripts\Activate.ps1               # 2. use it (prompt now starts with (.venv))
  pip install -r requirements-dev.txt      # 3. install FastAPI, Uvicorn, pytest...
  uvicorn app.main:app --reload            # 4. start the server

  Open:  http://127.0.0.1:8000           the website - add a few tasks
         http://127.0.0.1:8000/docs      interactive API docs: click "Try it out"
         http://127.0.0.1:8000/api/health

  "app.main:app" means: file app/main.py, variable named app.
  "--reload" restarts the server when you save a file (development only).
  Stop: Ctrl + C.

  If Activate.ps1 is blocked:  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

PRACTICE
  a) Add a new route in main.py:
        @app.get("/api/stats")
        def stats():
            tasks = db.list_tasks()
            return {"total": len(tasks), "done": sum(t["done"] for t in tasks)}
     Save, open http://127.0.0.1:8000/api/stats
  b) Try bad input in /docs: POST /api/tasks with {"title": ""} -> see the 422 error.


===============================================================================
LAB 2 - TESTING WITH PYTEST
===============================================================================
  python -m pytest -q                 # run all tests  -> "5 passed"
  python -m pytest -q -k health       # only tests with "health" in the name
  python -m pytest -v                 # show every test name

PRACTICE
  a) Write a test for your /api/stats route in tests/test_api.py:
        def test_stats(client):
            client.post("/api/tasks", json={"title": "a"})
            assert client.get("/api/stats").json() == {"total": 1, "done": 0}
  b) Break something on purpose (e.g. change status_code=201 to 200 in main.py),
     run pytest, read the red error, fix it. This is exactly what CI protects you from.


===============================================================================
LAB 3 - GIT: SAVE YOUR WORK, BRANCHES, PUSH
===============================================================================
3.1 First time on this PC
  git config --global user.name  "Ankush Babar"
  git config --global user.email "your-email@example.com"

3.2 Start the repository
  cd C:\Users\Ankus\OneDrive\Desktop\AI-Anks\AI\10-taskboard-devops
  git init                          # create the repo (hidden .git folder)
  git status                        # what changed? (red = not staged)
  git add .                         # stage all changes (.gitignore files are skipped)
  git commit -m "TaskBoard first version"
  git log --oneline                 # history

3.3 Daily workflow
  git status                        # see changes
  git diff                          # see exact line changes
  git add app/main.py               # stage one file (or "git add .")
  git commit -m "add /api/stats"    # save a snapshot with a clear message

3.4 Branches (how teams work)
  git switch -c feature/stats       # new branch + switch to it
  ...edit, git add, git commit...
  git switch main                   # back to main
  git merge feature/stats           # bring the feature into main
  git branch -d feature/stats       # delete the finished branch
  In a team you push the branch and open a Pull/Merge Request instead of merging yourself.

3.5 Push to GitHub (for the Jenkins path)
  1. github.com -> New repository -> name "taskboard" -> Private -> Create (EMPTY, no README).
  2. git branch -M main
     git remote add origin https://github.com/YOUR-USER/taskboard.git
     git push -u origin main
  (GitHub asks you to log in; use a Personal Access Token as the password:
   GitHub -> Settings -> Developer settings -> Personal access tokens.)

3.6 Push to GitLab (for the GitLab CI/CD path)
  1. gitlab.com -> New project -> Create blank project -> "taskboard" -> Private ->
     UNTICK "Initialize repository with a README" -> Create.
  2. git remote add gitlab https://gitlab.com/YOUR-USER/taskboard.git
     git push -u gitlab main
  (A repo can have several remotes: "origin" = GitHub, "gitlab" = GitLab.)

3.7 Undo commands (learn these!)
  git restore app/main.py           # throw away unsaved changes to a file
  git restore --staged app/main.py  # un-stage (keep the changes)
  git revert <commit-id>            # new commit that UNDOES an old one (safe, shared history)
  git stash / git stash pop         # put changes aside for a moment / bring them back


===============================================================================
LAB 4 - DOCKER: IMAGE, CONTAINER, VOLUME, COMPOSE
===============================================================================
Needs: Docker Desktop running (whale icon in the taskbar).

4.1 The Dockerfile, line by line (open the file and follow along)
  FROM python:3.12-slim          start from Linux + Python 3.12
  ENV ... APP_DB=/data/tasks.db  settings; the database goes in /data
  WORKDIR /app                   work inside /app
  COPY requirements.txt .        copy ONLY the requirements first...
  RUN pip install ...            ...so this slow step is CACHED when only code changes
  COPY app ./app                 now copy the code
  RUN useradd ... / USER appuser don't run as root (security)
  ARG/ENV APP_VERSION            the version label from the pipeline
  EXPOSE 8000 / HEALTHCHECK      document the port; Docker checks /api/health
  CMD ["uvicorn", ...]           the command that starts the app

4.2 Plain Docker commands
  docker build -t taskboard:local .                 # build the image ("." = this folder)
  docker images                                     # list images
  docker run -d --name tb -p 8000:8000 taskboard:local
                                                    # -d background, -p outside:inside port
  open http://localhost:8000
  docker ps                                         # running containers
  docker logs -f tb                                 # live logs (Ctrl+C to stop watching)
  docker exec -it tb sh                             # a shell INSIDE the container (type exit)
  docker stop tb ; docker rm tb                     # stop and delete the container

  Notice: without a volume, deleting the container DELETES your tasks. Next step fixes that.

4.3 Volumes (data that survives)
  docker volume create tbdata
  docker run -d --name tb -p 8000:8000 -v tbdata:/data taskboard:local
  add tasks -> docker rm -f tb -> run the same command again -> tasks are still there!

4.4 Docker Compose (what the server uses)
  docker compose up -d --build      # build + start      -> http://localhost:8080
  docker compose ps                 # status (look for "healthy")
  docker compose logs -f            # logs
  docker compose restart            # restart (data kept)
  docker compose down               # stop + remove containers (volume kept)
  docker compose down -v            # ALSO delete the volume (all data gone!)

  Read docker-compose.yml: image, build args, ports "8080:8000", volume, restart policy.
  ${IMAGE:-taskboard:local} means "use the IMAGE variable, or taskboard:local if not set".

4.5 Clean up disk space
  docker system df                  # how much space Docker uses
  docker image prune -f             # delete unused images


===============================================================================
PART 5 - CI/CD EXPLAINED (WHAT HAPPENS WHEN YOU PUSH)
===============================================================================
Without CI/CD (manual, error-prone):
  write code -> forget tests -> copy files to server by hand -> restart -> hope.

With CI/CD (automatic, every time the same):
  git push
     |
     v
  [1 Checkout]   the robot downloads exactly the commit you pushed
     |
  [2 Test]       pytest. FAIL -> stop here, you get a red build, nothing deployed
     |
  [3 Build]      docker build -> image tagged with the build number / commit
     |
  [4 Deploy]     replace the running container with the new image (volume kept)
     |
  [5 Smoke test] call /api/health until it answers; FAIL -> red build
     |
  live in ~1-3 minutes, and /api/health shows the new version

Same idea in both tools:
                     Jenkins                         GitLab CI/CD
  pipeline file      Jenkinsfile (Groovy)            .gitlab-ci.yml (YAML)
  who runs it        your Jenkins server (on EC2)    GitLab's shared runners (cloud)
  where secrets go   Manage Jenkins -> Credentials   Settings -> CI/CD -> Variables
  how it starts      Poll SCM or GitHub webhook      automatically on every push
  where image goes   stays on the EC2 server         GitLab Container Registry, then
                                                     the server pulls it


===============================================================================
LAB 5 - AWS: CREATE A SERVER (EC2), CONNECT WITH SSH
===============================================================================
5.1 Account safety (do first)
  - Sign up at aws.amazon.com (card needed). Turn on MFA for the root user.
  - Billing -> Budgets -> create a Rs 200 / $3 monthly budget alert (email).
  - Pick region "Asia Pacific (Mumbai) ap-south-1" (top-right).

5.2 Launch the server
  EC2 -> Instances -> Launch instance
   Name ............ taskboard
   AMI ............. Ubuntu Server 24.04 LTS
   Instance type ... t3.small (Jenkins needs ~2 GB).  t3.micro = free tier, OK for the
                     GitLab path only (no Jenkins on the server).
   Key pair ........ Create new -> taskboard-key -> .pem -> download, keep it SAFE
   Network settings -> Edit -> Security group rules:
       SSH   TCP 22    Source: My IP
       HTTP  TCP 80    Source: Anywhere (0.0.0.0/0)
       Custom TCP 8080 Source: My IP          (Jenkins web page - never open to everyone)
   Storage ......... 20 GB gp3
   -> Launch instance

5.3 Fixed IP
  EC2 -> Elastic IPs -> Allocate -> Actions -> Associate -> choose the taskboard instance.
  (An Elastic IP is free while attached to a RUNNING instance.)

5.4 Connect with SSH (Windows PowerShell)
  Move the key:  C:\Users\Ankus\.ssh\taskboard-key.pem
  ssh -i C:\Users\Ankus\.ssh\taskboard-key.pem ubuntu@YOUR-ELASTIC-IP
  First time: type "yes".  You are now in the server's terminal (Linux).
  If Windows complains the key file is "too open":
    icacls C:\Users\Ankus\.ssh\taskboard-key.pem /inheritance:r /grant:r "$($env:USERNAME):(R)"

5.5 Linux commands you will use on the server
  pwd / ls -la / cd folder        where am I / list / move
  cat file / nano file            show / edit a file (nano: Ctrl+O save, Ctrl+X exit)
  sudo command                    run as administrator
  sudo systemctl status jenkins   is a service running?
  df -h / free -h / top           disk / memory / processes
  exit                            leave the SSH session


===============================================================================
LAB 5B - FREE TIER QUICK DEPLOY (app live for a few minutes, then delete everything)
===============================================================================
For learning on the AWS free tier. Total time ~15 minutes, cost ~Rs 0.
Free-tier servers (t3.micro / t4g.micro, 1 GB RAM) run the APP fine, but are too small
for Jenkins - so here we deploy with plain Docker. (Practise Jenkins in LAB 6 only on a
t3.small, or skip it; practise GitLab CI/CD (LAB 7) - its runners are free and in the cloud.)

 0. Push your code to GitHub first (LAB 3.5), as a PUBLIC repo for this test
    (or use a token in the clone URL).

 1. Launch the server: EC2 -> Launch instance
      Name taskboard-test | Ubuntu Server 24.04 LTS | instance type with the
      "Free tier eligible" label (t3.micro or t2.micro) | key pair taskboard-key |
      security group: SSH 22 = My IP, HTTP 80 = Anywhere | storage 8-20 GB (<= 30 GB free)
      Do NOT allocate an Elastic IP for a quick test - use the instance's Public IPv4.

 2. Connect (PowerShell):
      ssh -i C:\Users\Ankus\.ssh\taskboard-key.pem ubuntu@PUBLIC-IP

 3. Install Docker (one command, ~2 minutes):
      curl -fsSL https://get.docker.com | sudo sh

 4. Get the code and start it on port 80:
      git clone https://github.com/YOUR-USER/taskboard.git
      cd taskboard
      sudo PORT=80 APP_VERSION=aws-test docker compose up -d --build
      sudo docker compose ps          (wait until it says "healthy")
      curl localhost/api/health       -> {"status":"ok","version":"aws-test"}

 5. Open http://PUBLIC-IP in your browser -> TaskBoard is LIVE on AWS. Add a task.
    (Show a friend on their phone - it's on the internet.)

 6. Practise a "deploy": edit a file on your PC, commit, push, then on the server:
      git pull
      sudo PORT=80 APP_VERSION=aws-test2 docker compose up -d --build
    Refresh the page: version changed, your tasks are still there (volume).
    This is exactly what Jenkins/GitLab automate.

 7. DELETE EVERYTHING when done (important!):
      exit
      EC2 -> Instances -> select taskboard-test -> Instance state -> TERMINATE
      (Terminate, not Stop: it also deletes the disk.)
      Check: EC2 -> Elastic IPs is empty, Volumes is empty.

 Free-tier notes:
  - Free tier rules changed for accounts created after mid-2025 (credits instead of
    12 months free). Check Billing -> Free Tier / Credits in the console for YOUR account.
  - Only pick instance types marked "Free tier eligible".
  - Keep the budget alert from LAB 5.1 - it emails you before anything costs money.


===============================================================================
LAB 6 - JENKINS: CI/CD THAT DEPLOYS TO AWS
===============================================================================
6.1 Install Docker + Jenkins on the server (one time, ~5 minutes)
  ssh -i ...pem ubuntu@YOUR-ELASTIC-IP
  git clone https://github.com/YOUR-USER/taskboard.git
  sudo bash taskboard/deploy/ec2-setup.sh
  exit      (then ssh in again, so the docker group applies)
  (Private repo? clone with  https://YOUR-USER:YOUR-TOKEN@github.com/YOUR-USER/taskboard.git)

6.2 First Jenkins login
  Browser: http://YOUR-ELASTIC-IP:8080
  Password: sudo cat /var/lib/jenkins/secrets/initialAdminPassword   (on the server)
  -> Install suggested plugins -> create your admin user -> Save and Finish.

6.3 Create the pipeline job
  Jenkins -> New Item -> name "taskboard" -> Pipeline -> OK
   General ......... (nothing)
   Build Triggers .. tick "Poll SCM", Schedule:  H/2 * * * *   (check GitHub every ~2 min)
   Pipeline ........ Definition: Pipeline script from SCM
                     SCM: Git
                     Repository URL: https://github.com/YOUR-USER/taskboard.git
                     Credentials: (private repo) Add -> Username with password ->
                                  your GitHub user + Personal Access Token
                     Branch: */main
                     Script Path: Jenkinsfile
  -> Save -> "Build Now".
  Watch: click the build number -> Console Output (or the stage view).
  Green = open http://YOUR-ELASTIC-IP  -> TaskBoard is live, version = your commit id.

6.4 The Jenkinsfile, explained (open it next to this)
  pipeline { agent any ... }      run on any Jenkins machine (here the EC2 itself)
  options { timestamps(), disableConcurrentBuilds(), timeout(...) }
                                  readable logs, one deploy at a time, kill if stuck
  environment { IMAGE = "taskboard:${env.BUILD_NUMBER}" }
                                  build #7 -> image taskboard:7 (easy rollback later)
  stage('Checkout')   checkout scm      get the commit
  stage('Test')       docker run python:3.12-slim ... pytest
                                  tests run in a throwaway container -> nothing to install
  stage('Build image') docker build --build-arg APP_VERSION=<commit> -t taskboard:7 .
  stage('Deploy')     docker compose up -d --no-build
                                  Compose sees IMAGE=taskboard:7 and PORT=80 and replaces
                                  the container; the volume (database) is kept
  stage('Smoke test') curl /api/health up to 20 times; fail -> print logs, red build
  post { always { docker image prune -f } }   clean old images

6.5 Instant builds with a GitHub webhook (optional, better than polling)
  GitHub repo -> Settings -> Webhooks -> Add webhook
     Payload URL: http://YOUR-ELASTIC-IP:8080/github-webhook/
     Content type: application/json -> Add
  Jenkins job -> Configure -> Build Triggers -> tick "GitHub hook trigger for GITScm polling".
  NOTE: GitHub must reach port 8080, so the security group needs 8080 open to GitHub's
  addresses (or everyone). Polling is simpler and safer for learning.

6.6 Useful Jenkins things to explore
  - Blue Ocean / Pipeline Graph View plugin: nicer pipeline pictures.
  - Manage Jenkins -> Credentials: store passwords; use them in a Jenkinsfile with
        withCredentials([string(credentialsId: 'my-secret', variable: 'TOKEN')]) { sh '...' }
  - Build with Parameters: add  parameters { string(name: 'PORT', defaultValue: '80') }


===============================================================================
LAB 7 - GITLAB CI/CD: THE SAME PIPELINE THE GITLAB WAY
===============================================================================
Use EITHER Jenkins (LAB 6) OR GitLab (LAB 7) on one server - both deploy to port 80.
For GitLab you can set up the server with:  sudo bash deploy/ec2-setup.sh --no-jenkins

7.1 How GitLab CI/CD works
  - Any repo with a file named .gitlab-ci.yml gets a pipeline automatically.
  - Jobs run on GitLab's free SHARED RUNNERS (temporary Linux machines in the cloud).
    (New accounts may need to verify with a phone/card to use shared runners.)
  - Built images are stored in the project's free Container Registry
    (Deploy -> Container Registry).

7.2 One-time setup in GitLab (Settings -> CI/CD -> Variables -> Add variable)
  EC2_HOST         your Elastic IP                                   (Protected)
  SSH_PRIVATE_KEY  open taskboard-key.pem in Notepad, paste ALL of it (Protected)
  DEPLOY_USER /    create at Settings -> Repository -> Deploy tokens:
  DEPLOY_TOKEN       name "ec2", scope read_registry -> Create -> copy username + token
                                                                     (Masked + Protected)
  "Protected" = only available on protected branches (main). "Masked" = hidden in logs.

7.3 The .gitlab-ci.yml, explained (open it next to this)
  stages: [test, build, deploy]   the order; jobs in a stage run in parallel
  variables: IMAGE = registry.gitlab.com/you/taskboard:<short commit>
  test:   image python:3.12-slim -> pip install -> pytest           (every branch)
  build:  image docker:27 + service docker:27-dind ("Docker in Docker")
          docker login to GitLab registry (CI_REGISTRY_* variables are automatic)
          docker build + docker push                                (only main)
  deploy: image alpine; load your SSH key; ssh ubuntu@EC2:
            docker login (deploy token) -> docker pull IMAGE ->
            replace the "taskboard" container -> prune old images
          then curl http://EC2/api/health until it answers          (only main)
  rules: - if: $CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH   -> run only on main
  environment: production        GitLab shows it under Operate -> Environments,
                                 with a history of deploys

7.4 Run it
  git push gitlab main
  GitLab -> Build -> Pipelines: watch test -> build -> deploy turn green.
  Open http://YOUR-ELASTIC-IP  -> the version at the top = your commit id.

7.5 Variation to learn AWS ECR (optional, more AWS practice)
  Instead of GitLab's registry, push to AWS ECR:
   - ECR -> Create repository "taskboard"
   - IAM -> create a user/role allowed to push to ECR; store its keys as GitLab variables
   - in build: aws ecr get-login-password | docker login --username AWS --password-stdin <acct>.dkr.ecr.ap-south-1.amazonaws.com
   - give the EC2 instance an IAM ROLE with ECR read access, so it can pull with no password.
  This is how most companies do it (roles instead of passwords).


===============================================================================
LAB 8 - THE FULL LOOP: CHANGE CODE -> PUSH -> LIVE
===============================================================================
  1. Edit app/static/index.html: change <h1>TaskBoard</h1> to <h1>My TaskBoard</h1>
  2. python -m pytest -q                    (still green? if you changed text the
                                             home-page test checks, fix the test too)
  3. git add . ; git commit -m "rename title"
  4. git push            (GitHub -> Jenkins)   or   git push gitlab main   (GitLab)
  5. Watch the pipeline go green.
  6. Refresh http://YOUR-ELASTIC-IP -> new title, new version number at the top.

  Now try a FAILING change: make a test fail and push. The pipeline stops at Test,
  the site keeps running the OLD version. That is CI/CD protecting production.


===============================================================================
PART 6 - ROLLBACK: UNDO A BAD DEPLOY
===============================================================================
  Best way (Git):   git revert <bad-commit-id> ; git push   -> pipeline deploys the old code
  Fast way, Jenkins server (images are tagged with build numbers):
     ssh to the server, then in the Jenkins workspace:
       cd /var/lib/jenkins/workspace/taskboard
       docker images taskboard                  # see taskboard:5, :6, :7 ...
       IMAGE=taskboard:6 PORT=80 docker compose up -d --no-build
     (prune removes UNUSED images, so keep in mind older tags may be gone)
  Fast way, GitLab: re-run the "deploy" job of an older green pipeline
     (Build -> Pipelines -> old pipeline -> deploy -> Retry), or
     Operate -> Environments -> production -> Re-deploy an older deployment.


===============================================================================
PART 7 - TROUBLESHOOTING
===============================================================================
 "No module named app"          run commands from the 10-taskboard-devops folder
 Activate.ps1 blocked           Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
 docker: "cannot find ... dockerDesktopLinuxEngine"
                                Docker Desktop is not running: start it, wait for the whale
 port is already allocated      something uses that port: docker ps ; change PORT or stop it
 Website not opening on EC2     security group port 80 open? container running?
                                (ssh in: docker ps ; docker compose logs)
 Jenkins: "permission denied ... docker.sock"
                                sudo usermod -aG docker jenkins ; sudo systemctl restart jenkins
 Jenkins page not loading       port 8080 open for My IP? (your IP changes - update the rule)
 Jenkins slow / killed          t3.micro is too small - use t3.small (swap helps a little)
 GitLab job "pending" forever   shared runners not enabled / account not verified
 GitLab deploy: Permission denied (publickey)
                                SSH_PRIVATE_KEY must contain the WHOLE .pem incl. BEGIN/END lines
 Pipeline fails at Test         read the red pytest output; run python -m pytest -q locally


===============================================================================
PART 8 - INTERVIEW QUESTIONS (WITH SHORT ANSWERS)
===============================================================================
 Q: Difference between an image and a container?
 A: Image = read-only template (the recipe result). Container = a running instance of it.
 Q: Why copy requirements.txt before the code in a Dockerfile?
 A: Layer caching: dependencies are reinstalled only when requirements change.
 Q: How does data survive a container replace?
 A: A volume mounted at /data stores the database outside the container.
 Q: CI vs CD?
 A: CI = build + test every change automatically. CD = automatically release/deploy
    what passed CI (Delivery = ready to deploy, Deployment = actually deployed).
 Q: What happens if tests fail in your pipeline?
 A: The pipeline stops; build/deploy stages never run; production keeps the old version.
 Q: Jenkins vs GitLab CI?
 A: Jenkins: self-hosted, plugin-based, Jenkinsfile (Groovy). GitLab CI: built into
    GitLab, YAML, shared runners, built-in registry and environments.
 Q: How do you keep secrets out of Git?
 A: Jenkins Credentials / GitLab CI variables (masked, protected); .gitignore; never in code.
 Q: What is a security group?
 A: The EC2 firewall: inbound rules per port and source IP. We open 22 and 8080 only to
    my IP, 80 to everyone.
 Q: Why an Elastic IP?
 A: A normal public IP changes when the instance stops; the Elastic IP stays fixed.
 Q: How would you roll back?
 A: git revert and push, or redeploy a previous image tag (images are tagged per build).
 Q: git merge vs git rebase?
 A: Merge joins histories with a merge commit; rebase replays your commits on top of
    another branch for a straight line. Don't rebase commits others already pulled.
 Q: What is a smoke test?
 A: A quick health check right after deploying (here GET /api/health).
 Q: How would you scale this app?
 A: Move SQLite to a managed database (RDS), run several containers behind a load
    balancer (ALB), use ECS/EKS, store images in ECR, add monitoring (CloudWatch).


===============================================================================
PART 9 - COMMAND CHEAT SHEET
===============================================================================
 PYTHON   python -m venv .venv ; .venv\Scripts\Activate.ps1
          pip install -r requirements-dev.txt
          uvicorn app.main:app --reload ;  python -m pytest -q
 GIT      git status | git add . | git commit -m "msg" | git log --oneline
          git switch -c feature/x | git merge feature/x | git push | git pull
          git revert <id> | git stash | git remote -v
 DOCKER   docker build -t taskboard:local .
          docker run -d -p 8000:8000 --name tb taskboard:local
          docker ps | docker logs -f tb | docker exec -it tb sh | docker rm -f tb
          docker compose up -d --build | ps | logs -f | down | down -v
          docker images | docker image prune -f | docker system df
 AWS/SSH  ssh -i key.pem ubuntu@IP | exit
          sudo systemctl status jenkins | sudo systemctl restart jenkins
          sudo cat /var/lib/jenkins/secrets/initialAdminPassword
 JENKINS  http://IP:8080 -> job -> Build Now -> Console Output
 GITLAB   git push gitlab main -> Build -> Pipelines


===============================================================================
PART 10 - COST AND CLEANUP (DO NOT GET AN AWS BILL!)
===============================================================================
 - t3.small costs roughly $0.02 per hour (~Rs 1,500/month if left running 24x7).
   t3.micro is free for 12 months on new accounts (750 hours/month) but too small for Jenkins.
 - STOP the instance when not practising: EC2 -> Instances -> Instance state -> Stop.
   (Stopped = no compute charge; the 20 GB disk still costs a little.)
 - An Elastic IP attached to a STOPPED instance is charged hourly -> release it if you
   stop for days: Elastic IPs -> Release.
 - Finished learning? Terminate the instance, release the Elastic IP, delete the key pair
   and any ECR images.
 - Keep the budget alert from LAB 5.1 on.

Good luck! When LAB 8 works with both Jenkins and GitLab, you can honestly write on your
resume: "Built CI/CD pipelines (Jenkins, GitLab CI) deploying a Dockerized FastAPI app to AWS EC2."
