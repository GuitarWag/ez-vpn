# Security & Public Repository Guidelines

This document outlines what's safe to commit to GitHub and what should remain private.

## ✅ Safe to Commit (Public)

### Code & Configuration
- All application code (`backend/app/`, `frontend/src/`)
- Terraform modules (`terraform/modules/`)
- Terraform environment definitions with **placeholder values**
- Docker configurations (`Dockerfile`, `.dockerignore`)
- Example files (`*.example`)
- Documentation (`README.md`, `*.md`)
- Dependency lock files (`.terraform.lock.hcl`, `package-lock.json`)

### Updated for Public Release
- ✅ `terraform/environments/dev/variables.tf` - Changed to generic placeholders
- ✅ `.gitignore` - Added `tfplan` protection
- ✅ `terraform/environments/dev/README.md` - Setup guide created

## ❌ NEVER Commit (Private)

### Credentials & Keys
```
❌ backend/sa-key.json           # GCP service account key
❌ backend/.env                  # Environment variables with secrets
❌ *-key.json                    # Any service account keys
❌ credentials.json              # GCP credentials
```

### Terraform State & Variables
```
❌ terraform.tfvars              # Your actual project values
❌ terraform/environments/dev/terraform.tfstate     # Infrastructure state
❌ terraform/environments/dev/terraform.tfstate.*   # State backups
❌ terraform/environments/dev/.terraform/           # Provider plugins
❌ terraform/environments/dev/tfplan                # Execution plans
```

### Logs & Temporary Files
```
❌ *.log                         # Log files
❌ .DS_Store                     # macOS metadata
❌ *.swp, *.swo                  # Editor swap files
```

## 🔒 Protected by .gitignore

All sensitive files above are automatically ignored by git. Verify with:

```bash
# Check if a file is ignored
git check-ignore -v <filename>

# List all tracked files
git ls-files

# Check for accidentally tracked secrets
git status --short | grep -E "(\.env$|key\.json|tfstate)"
```

## 📋 Setup for Contributors

1. **Clone the repository**
   ```bash
   git clone https://github.com/GuitarWag/ez-vpn.git
   cd ez-vpn
   ```

2. **Create local configuration**
   ```bash
   # Backend environment
   cp backend/.env.example backend/.env
   # Edit backend/.env with your values

   # Terraform variables
   cd terraform/environments/dev
   cp variables.tf terraform.tfvars
   # Edit terraform.tfvars with your GCP project details
   ```

3. **Add GCP service account key**
   ```bash
   # Download your service account key from GCP Console
   # Save as backend/sa-key.json
   ```

## ⚠️ Before Pushing to GitHub

Run this checklist:

- [ ] No `.env` files committed (check `git status`)
- [ ] No `*-key.json` files committed
- [ ] No `terraform.tfstate` files committed
- [ ] No `terraform.tfvars` with real values committed
- [ ] `variables.tf` contains only generic placeholders
- [ ] All sensitive values moved to `.gitignore`'d files

### Verification Command
```bash
# This should return empty or only safe files
git diff --staged --name-only | grep -E "(\.env$|key\.json|tfstate|tfvars)"
```

## 🔐 Best Practices

1. **Use Environment Variables**: Never hardcode secrets in code
2. **Use GCP Secret Manager**: Store API keys and credentials securely
3. **Rotate Keys Regularly**: If a key is ever exposed, rotate immediately
4. **Principle of Least Privilege**: Service accounts should have minimal permissions
5. **Review Before Commit**: Always check `git diff` before committing

## 📞 Security Issues

If you discover sensitive data was accidentally committed:

1. **Immediately rotate all exposed credentials**
2. **Remove from git history**: Use `git filter-branch` or BFG Repo-Cleaner
3. **Force push**: `git push --force` (if you have permissions)
4. **Report**: Open a security issue on GitHub
