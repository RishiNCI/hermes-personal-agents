# DevOps & SRE Roadmap — 24 weeks (adapt to the owner's level after onboarding)
Each week: Days 1–5 = lessons + labs · Day 6 = mini-project · Day 7 = review + weekly assessment (Sun) / mock interview (Sat).
Target pace: ~1.5 h on work days, ~3 h on days off.

## Phase 1 — Foundations (W1–W4)
W1 Linux core: D1 filesystem hierarchy & navigation · D2 users, groups, permissions, sudo · D3 processes, signals, top/htop, systemd services · D4 package management, logs (journalctl, /var/log) · D5 disks, mounts, df/du, SSH keys & hardening · D6 project: harden a server + create a systemd service
W2 Bash & text processing: D1 shell basics, pipes, redirection · D2 grep/sed/awk/cut/sort/uniq · D3 bash scripting: variables, conditionals, loops, exit codes · D4 functions, error handling (set -euo pipefail), cron · D5 log-parsing scripts · D6 project: backup + log-rotation script with alerts
W3 Networking: D1 OSI/TCP-IP, IP, subnets, CIDR · D2 DNS deep dive (dig, records, resolution) · D3 HTTP/HTTPS, TLS, certificates · D4 ports, sockets, firewalls (ss, ufw/iptables), load balancers · D5 troubleshooting toolkit (curl, ping, traceroute, tcpdump, mtr) · D6 project: debug a broken network scenario
W4 Git & Python for ops: D1 git internals, branching, merge vs rebase · D2 PR workflow, conflicts, tags, GitHub · D3 Python basics for automation · D4 Python: requests, JSON/YAML, subprocess, boto3 intro · D5 writing CLI tools · D6 project: Python health-check tool in a Git repo

## Phase 2 — Containers, web & CI/CD (W5–W9)
W5 Docker fundamentals: D1 containers vs VMs, images, layers · D2 Dockerfile best practices · D3 volumes & bind mounts · D4 networking (bridge, host, DNS) · D5 debugging containers (logs, exec, inspect) · D6 project: containerise a Python web app
W6 Docker advanced: D1 multi-stage builds, image size · D2 Docker Compose multi-service apps · D3 container security (non-root, scanning with trivy) · D4 registries (Docker Hub, GHCR, ECR) · D5 resource limits, healthchecks · D6 project: app + DB + cache with Compose
W7 Web servers & proxies: D1 Nginx config basics · D2 reverse proxy & load balancing · D3 TLS with Let's Encrypt · D4 caching, rate limiting, headers · D5 troubleshooting 502/504 · D6 project: Nginx in front of 2 app containers
W8 CI/CD with GitHub Actions: D1 CI/CD concepts & pipeline stages · D2 workflows, jobs, runners · D3 tests, linting, artifacts, caching · D4 secrets, environments, approvals · D5 build & push images · D6 project: full pipeline for the W5 app
W9 Deployments & GitOps: D1 deployment strategies (rolling, blue/green, canary) · D2 Jenkins basics · D3 artifact versioning & rollbacks · D4 GitOps concepts · D5 ArgoCD overview · D6 project: automated deploy + rollback

## Phase 3 — Cloud & Infrastructure as Code (W10–W14)
W10 AWS core: D1 global infra, IAM users/roles/policies · D2 EC2, AMIs, key pairs · D3 VPC, subnets, route tables, NAT, IGW · D4 security groups vs NACLs · D5 AWS CLI & cost control · D6 project: 2-tier network design (diagram + CLI)
W11 AWS services: D1 S3 (policies, lifecycle, versioning) · D2 ELB/ALB & Auto Scaling · D3 RDS & backups · D4 Route 53 & CloudFront · D5 CloudWatch metrics, logs, alarms · D6 project: HA web app architecture
W12 Terraform basics: D1 IaC concepts, providers, resources · D2 state & plan/apply lifecycle · D3 variables, outputs, locals · D4 data sources, dependencies · D5 local Docker provider lab · D6 project: Terraform-managed containers
W13 Terraform advanced: D1 modules · D2 remote state & locking · D3 workspaces & environments · D4 importing, drift, state surgery · D5 best practices, tflint, checkov · D6 project: reusable module set (AWS design)
W14 Ansible: D1 inventory, ad-hoc commands · D2 playbooks · D3 roles, variables, templates · D4 idempotency, handlers, vault · D5 Ansible vs Terraform · D6 project: configure a server end-to-end

## Phase 4 — Kubernetes (W15–W19)
W15 K8s fundamentals: D1 architecture (control plane, kubelet, etcd) · D2 kind cluster, kubectl essentials · D3 Pods & lifecycle · D4 Deployments, ReplicaSets, rollouts · D5 Services (ClusterIP, NodePort, LB) · D6 project: deploy the W5 app
W16 Config & storage: D1 ConfigMaps & Secrets · D2 namespaces, labels, selectors · D3 requests/limits, QoS · D4 PV, PVC, StorageClasses · D5 StatefulSets, Jobs, CronJobs · D6 project: app + database on K8s
W17 Networking & packaging: D1 Ingress & ingress controllers · D2 cluster DNS & NetworkPolicies · D3 Helm charts · D4 writing your own chart · D5 Kustomize · D6 project: Helm-packaged app with Ingress
W18 Operations: D1 probes (liveness/readiness/startup) · D2 HPA & autoscaling · D3 RBAC & ServiceAccounts · D4 scheduling (taints, affinity) · D5 troubleshooting (CrashLoopBackOff, ImagePullBackOff, Pending) · D6 project: break-and-fix marathon
W19 Production K8s: D1 EKS architecture · D2 GitOps with ArgoCD on kind · D3 security (pod security, image policies) · D4 upgrades & backups (etcd, Velero) · D5 CKA-style practice · D6 project: GitOps-managed cluster

## Phase 5 — Observability & SRE (W20–W23)
W20 Monitoring: D1 metrics, the four golden signals, USE/RED · D2 Prometheus architecture & exporters · D3 PromQL · D4 Grafana dashboards · D5 Alertmanager & alert design · D6 project: monitor the K8s app
W21 Logs & traces: D1 structured logging · D2 Loki / ELK · D3 distributed tracing & OpenTelemetry · D4 correlating metrics-logs-traces · D5 dashboards for on-call · D6 project: full observability stack
W22 SRE principles: D1 SLIs, SLOs, SLAs · D2 error budgets & policies · D3 toil & automation · D4 on-call & incident response (roles, comms) · D5 blameless postmortems · D6 project: SLOs + error-budget dashboard + a written postmortem
W23 Reliability engineering: D1 capacity planning · D2 performance testing (k6) · D3 chaos engineering · D4 backups, DR, RTO/RPO · D5 HA patterns & failure modes · D6 project: chaos test + DR runbook

## Phase 6 — Job ready (W24+)
W24: D1–D3 capstone (Terraform + CI/CD + K8s + monitoring + SLOs, documented on GitHub) · D4 resume & LinkedIn for DevOps/SRE · D5 system-design practice · D6 full mock interview loop · D7 job-search plan
Ongoing: weekly mock interviews, cert prep (AWS SAA / CKA / Terraform Associate) as chosen in onboarding.
