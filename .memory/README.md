# .memory - Development Knowledge Base

This folder contains comprehensive documentation to help AI agents and developers work on EZ-VPN efficiently without trial-and-error.

---

## Purpose

The `.memory` folder serves as a **knowledge base** for the project, containing:
- Technical decisions and rationale
- Setup instructions
- Common operations and commands
- Troubleshooting guides
- Architecture patterns

**Goal**: Any developer (human or AI) can read these files and immediately understand:
- What technologies are used and why
- How the codebase is organized
- How to run the system locally
- How to interact with the database
- Where to put new code

---

## Files Overview

### 📦 TECH_STACK.md
**Complete technology stack with versions and rationale**
[FILL]

### 🏗️ FOLDER_STRUCTURE.md
**Clean Architecture project structure and organization**

Contains:
- Complete folder tree with explanations
- Layer responsibilities (Domain/Use Cases/Infrastructure/Interfaces)
- File naming conventions
- Code organization patterns
- "Where to put new code" decision guide

**Read this when**:
- Creating new modules or files
- Organizing code
- Refactoring
- Reviewing pull requests

**Key Principles**:
- Domain layer: Pure business logic (no external deps)
- Use Cases: Application logic (orchestration)
- Infrastructure: Technical implementations
- Interfaces: User-facing APIs
- NO generic folders (utils, helpers, common)
- Max 50 lines per function, 200 per file

---

### 💾 DATABASE_DISCOVERY.md
**MongoDB schema, queries, and operations**

Contains:
- Complete schema definitions
- Cosine similarity search implementation
- Common queries (insert, search, delete)
- Python examples
- Performance optimization
- Backup/restore procedures

**Read this when**:
- Working with database code
- Writing queries
- Optimizing performance
- Debugging data issues
- Setting up indexes

**Key Info**:
[FILL]

---

### 🐳 DOCKER.md
**Complete Docker setup and operations guide**

Contains:
- docker-compose.yml configuration
- All Docker commands (start, stop, logs, shell)
- Troubleshooting common issues
- Production deployment setup

**Read this when**:
- Setting up local environment
- Debugging container issues
- Checking logs
- Deploying to production

**Quick Commands**:
```bash
[FILL]
```

---

## How to Use These Files

### For AI Agents

When working on EZ-VPN:

1. **Starting new task**: Read relevant memory file first
   - Adding feature → FOLDER_STRUCTURE.md + TECH_STACK.md
   - Database work → DATABASE_DISCOVERY.md
   - Docker issues → DOCKER.md

2. **Making decisions**: Check memory files for existing patterns
   - "Where should I put this code?" → FOLDER_STRUCTURE.md
   - "Which library should I use?" → TECH_STACK.md
   - "How do I query this data?" → DATABASE_DISCOVERY.md

3. **Debugging**: Consult troubleshooting sections
   - Each file has "Common Issues & Solutions"

### For Human Developers

**First Time Setup**:
1. Read TECH_STACK.md → Install dependencies
2. Read DOCKER.md → Start MongoDB
3. Read FOLDER_STRUCTURE.md → Understand codebase
4. Read DATABASE_DISCOVERY.md → Understand data model

**Daily Development**:
- Quick reference for commands
- Copy-paste query examples
- Check architectural patterns before coding

**Code Review**:
- Verify folder structure follows FOLDER_STRUCTURE.md
- Check dependencies are in TECH_STACK.md
- Ensure database schema matches DATABASE_DISCOVERY.md

---

## Update Guidelines

**When to update memory files**:
- Adding new technology or library → TECH_STACK.md
- Changing folder structure → FOLDER_STRUCTURE.md
- Modifying database schema → DATABASE_DISCOVERY.md
- Updating Docker setup → DOCKER.md

**How to update**:
1. Make changes to code/config
2. Update corresponding memory file
3. Commit both together
4. Explain changes in commit message

**Keep files**:
- ✅ Accurate (reflect current state)
- ✅ Concise (no fluff)
- ✅ Practical (examples > theory)
- ✅ Up-to-date (update with code changes)

---

## Benefits

### For AI Agents
- **No trial-and-error**: Clear answers to common questions
- **Context awareness**: Understand project decisions
- **Consistency**: Follow established patterns
- **Efficiency**: Find info in seconds vs minutes

### For Human Developers
- **Onboarding**: New devs productive in hours, not days
- **Reference**: Quick lookup for commands and patterns
- **Standards**: Shared understanding of "how we do things"
- **Knowledge retention**: Tribal knowledge captured

---

## File Size Guidelines

Each memory file should be:
- **Comprehensive**: Cover all aspects of its topic
- **Scannable**: Use clear headings and structure
- **Practical**: Include examples and commands
- **Maintained**: Update when things change

Target: 200-500 lines per file (current files are well within this)

---

## Questions?

If you can't find what you need in these files:
1. Check the main specification: `SPECIFICATION_v0.2.md`
2. Check expert review: `EXPERT_REVIEW.md`
3. Check project README: `README.md`
4. Add your question to the relevant memory file (make it better!)

---

**Created**: 2025-12-23
**Last Updated**: 2025-12-23
**Maintained By**: Project contributors
**Purpose**: Eliminate trial-and-error, maximize development velocity
