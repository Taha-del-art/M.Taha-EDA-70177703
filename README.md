# Portfolio Website on AWS EC2

This is my personal portfolio website. It has 4 HTML pages and runs inside a Docker container (nginx) on an AWS EC2 Ubuntu server.

## Repository structure

- site/ : website files (HTML, CSS, image, health.txt)
- scripts/ : deploy.sh, healthcheck.sh, backup.sh
- Dockerfile, .dockerignore, .gitignore
- evidence/ : outputs of the hardening commands

## Build and run the container

```bash
docker build -t mysite:1.0 .
docker run -d --name mysite --restart unless-stopped -p 80:80 mysite:1.0
```

## Deploy on EC2

```bash
ssh -i portfolio-key.pem ubuntu@PUBLIC_IP
git clone git@github.com:Taha-del-art/M.Taha-linux-fundamentals-70177703-.git project
cd project
chmod 750 scripts/*.sh
./scripts/deploy.sh
```

## Scripts

- deploy.sh : builds the image, replaces the container, runs the health check
- healthcheck.sh : checks that /health.txt gives HTTP 200 and writes a log line
- backup.sh : makes a tar.gz backup in ~/backups and keeps the last 3
- cron : healthcheck every 5 minutes, backup every night at 02:00

## Hardening measures

1. System updates and unattended-upgrades
2. SSH: PermitRootLogin no, PasswordAuthentication no
3. UFW firewall: deny incoming, allow only 22 and 80
4. Only needed ports open, Docker publishes only port 80
5. Unnecessary services disabled
6. Login monitoring with grep, sort and uniq
7. Least privilege: key 400, scripts 750, no secrets in repo
8. Lynis audit and one applied suggestion
