# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a VPN-as-a-Service platform that provisions temporary WireGuard VPN servers across multiple GCP regions. The service is designed to be privacy-focused (zero-log), mobile-friendly (QR code configs), and cost-efficient (24-hour auto-cleanup).

---

## ⚠️ CRITICAL: Implementation Status Tracking

**ALWAYS read and update `IMPLEMENTATION_STATUS.md` when working on this project.**

### Starting a Session

**BEFORE doing any work**, read `IMPLEMENTATION_STATUS.md` to understand:
1. Current phase and overall progress percentage
2. What's completed, in progress, and pending
3. Recent changes and decisions
4. Next priority tasks
5. Known blockers or issues

**Use Serena MCP to read the file:**
```
Read IMPLEMENTATION_STATUS.md first to understand current project state
```

### During Work

**Track your progress** as you work:
- When starting a task, note it as "🚧 In Progress"
- When completing a task, mark it "✅ Completed"
- If you create new files, add them to the "Files Created" section
- If you encounter blockers, add them to the appropriate section

### Ending a Session

**ALWAYS update `IMPLEMENTATION_STATUS.md` before finishing work:**

1. **Update Progress Percentages**
   - Calculate new phase completion percentage
   - Update overall progress

2. **Update Completed Components**
   - Move items from "In Progress" to "✅ Completed"
   - Add new files created with brief descriptions
   - Update code statistics (file count, lines of code)

3. **Update Next Steps**
   - Remove completed tasks from "Next Critical Steps"
   - Add new priority tasks discovered during work
   - Reorder priorities if needed

4. **Add Notes & Decisions**
   - Document any technical decisions made
   - Note any pending decisions that need user input
   - Add lessons learned
   - Update blockers if any

5. **Update Review Date**
   - Set "Last Updated" to current date
   - Set "Next Review" to appropriate future date

### Format Guidelines

**Progress Sections:**
```markdown
## 📊 Overall Progress
**Phase X Completion:** Y% (Component Name)

### ✅ Completed Components
- ✅ Component Name
  - Brief description
  - Files: path/to/file1.py, path/to/file2.ts

### 🚧 In Progress
- Component being worked on
  - Current status and blockers

### 📋 Remaining Tasks
- [ ] Task description
- [ ] Another task
```

**Statistics Section:**
```markdown
## 📊 Code Statistics
**Files Created:** X (update this number)
**Lines of Code:** ~X,XXX (estimate)
**Modules:** X+
**API Endpoints:** X (X complete, X partial)
```

**Next Actions Section:**
```markdown
## 🚀 Next Actions

1. **Immediate (Today/Tomorrow):**
   - Specific task with context

2. **This Week:**
   - Weekly priorities

3. **Next Week:**
   - Longer-term items
```

### Example Update Flow

```markdown
# Before starting work on WireGuard utilities:

## 🚧 In Progress
- WireGuard Utilities Module
  - Started: 2024-12-28
  - Working on: Key generation functions

# After completing WireGuard utilities:

## ✅ Completed Components

#### 7. WireGuard Utilities Module ✅
- Key pair generation (Curve25519)
- Config file generation (server and client)
- QR code generation
- Key validation utilities

**Files Created:**
- backend/app/services/wireguard.py (key gen, config gen)
- backend/app/utils/qr_code.py (QR generation)
- backend/tests/unit/test_wireguard.py (unit tests)

**Updated Statistics:**
**Files Created:** 28 (was 25)
**Lines of Code:** ~3,200 (was ~2,500)
```

### Quality Checklist Before Updating

Before marking work complete and updating status:
- ✅ All code runs without errors
- ✅ Tests pass (if tests exist)
- ✅ Files are in correct folders per FOLDER_STRUCTURE.md
- ✅ Dependencies added to requirements.txt or package.json
- ✅ No debug code or TODOs left behind
- ✅ Documentation updated if needed

### Special Cases

**If user asks to resume work:**
1. Read IMPLEMENTATION_STATUS.md first
2. Identify the "In Progress" section
3. Continue from there

**If you discover the status is outdated:**
1. Ask user to clarify current state
2. Update IMPLEMENTATION_STATUS.md with corrections
3. Proceed with accurate context

**If you're working on a multi-day task:**
1. Update progress even if not complete
2. Note what's done and what remains
3. Add any blockers discovered

---

## Technology Stack

**Frontend:**
- React 18 with Vite
- Tailwind CSS
- QR code generation (qrcode.react)
- Cloud Run deployment

**Backend:**
- Python 3.11 with FastAPI
- GCP Compute Engine API for instance provisioning
- Cloud Firestore for metadata
- Secret Manager for WireGuard keys
- Cloud Run deployment

**Infrastructure:**
- Terraform for IaC
- WireGuard VPN protocol
- Load balancer (e2-micro VM) with Caddy + CrowdSec
- Multi-region GCP deployment (11 regions)

## Architecture Principles

### Security-First Design
- **Zero-knowledge architecture**: No user identification, no VPN traffic logging
- **Client-side key generation**: Private keys never transmitted to server
- **Isolated instances**: Each VPN in separate network with minimal firewall exposure (UDP 51820 only)
- **Shielded VMs**: All instances use Secure Boot and vTPM
- **DDoS protection**: CrowdSec on load balancer, Cloud Armor on Cloud Run
- **Rate limiting**: 5 provisioning requests per hour per IP

### Cost Optimization
- **Auto-cleanup**: All VPN instances self-destruct after 24 hours
- **e2-micro instances**: Minimal compute for VPN workload
- **Target cost**: <$0.20 per VPN session
- **Resource quotas**: Hard caps to prevent runaway costs

### Reliability
- **Immutable infrastructure**: Instances never updated, only replaced
- **100% cleanup success rate**: Redundant cleanup via Cloud Scheduler + manual scripts
- **>95% provisioning success rate**: Graceful error handling and region fallback

## Supported Regions

The platform supports 11 GCP regions mapped to user-friendly country names:
- Brazil (southamerica-east1)
- USA East (us-east1), USA West (us-west1)
- Canada (northamerica-northeast1)
- UK (europe-west2), Germany (europe-west3), France (europe-west9)
- India (asia-south1), Singapore (asia-southeast1), Japan (asia-northeast1)
- Australia (australia-southeast1)

## Data Models

### Firestore: vpn_instances Collection
```javascript
{
  "instance_id": "vpn-a7f3c2d1",
  "region": "southamerica-east1",
  "country": "Brazil",
  "external_ip": "35.198.10.45",
  "server_public_key": "base64_encoded_key",
  "created_at": "2024-12-27T10:30:00Z",
  "expires_at": "2024-12-28T10:30:00Z",
  "status": "running | provisioning | failed | deleted"
}
```

### WireGuard Configuration
Server and client configs follow standard WireGuard format with:
- ChaCha20 encryption, Curve25519 key exchange
- DNS: Cloudflare 1.1.1.1
- Kill switch: AllowedIPs = 0.0.0.0/0
- PersistentKeepalive: 25 seconds

## API Endpoints

- `POST /api/vpn/provision` - Create new VPN instance (requires country + client_public_key)
- `GET /api/vpn/status/{instance_id}` - Check instance status and expiration
- `GET /api/vpn/regions` - List available regions
- `DELETE /api/vpn/{instance_id}` - Early termination (optional)

## Development Workflow

### Backend Development
Since this project is in early stages with only a sample Python file, when implementing the backend:

1. **Project structure** should follow FastAPI best practices:
   ```
   backend/
   ├── app/
   │   ├── main.py           # FastAPI app
   │   ├── api/              # API routes
   │   ├── services/         # Business logic (provisioning, cleanup)
   │   ├── models/           # Pydantic models
   │   └── config.py         # Environment configuration
   ├── tests/
   ├── Dockerfile
   └── requirements.txt
   ```

2. **Testing**: Use pytest for unit and integration tests
   - Mock GCP APIs during testing
   - Validate WireGuard config generation
   - Test rate limiting and error handling

3. **Local development**: Use GCP emulators where possible (Firestore emulator)

### Frontend Development
When implementing the React frontend:

1. **Project structure**:
   ```
   frontend/
   ├── src/
   │   ├── components/       # React components
   │   ├── hooks/            # Custom hooks
   │   ├── utils/            # QR code, key generation
   │   └── App.tsx
   ├── tests/
   ├── Dockerfile
   └── package.json
   ```

2. **Testing**: Use Vitest for component and E2E tests
   - Test QR code generation
   - Validate config file downloads
   - Test responsive design on mobile viewports

### Infrastructure Development
Terraform modules should be organized by component:

```
terraform/
├── modules/
│   ├── load-balancer/    # e2-micro with Caddy/CrowdSec
│   ├── cloud-run/        # Frontend and backend services
│   ├── vpn-instance/     # WireGuard instance template
│   ├── firestore/        # Database setup
│   └── monitoring/       # Alerts and dashboards
└── environments/
    ├── dev/
    ├── staging/
    └── prod/
```

## Key Implementation Considerations

### WireGuard Key Management
- Client generates key pair in browser (use wg-key libraries or WebCrypto API)
- Server key generated during instance provisioning (subprocess to wg genkey)
- Server keys stored in Secret Manager with naming: `vpn-{instance-id}-server-key`
- All keys destroyed with instance deletion

### Instance Provisioning Flow
1. Validate country selection and rate limits
2. Generate WireGuard server key pair
3. Store server private key in Secret Manager
4. Create Compute Engine instance with startup script
5. Wait for instance to boot and get external IP
6. Create Firestore record with metadata
7. Generate client config with server public key + IP
8. Return config as text + QR code

### Cleanup Process
- Cloud Scheduler triggers hourly
- Query Firestore for instances where `expires_at < now()`
- Delete Compute Engine instances
- Delete Secret Manager secrets
- Update Firestore status to "deleted"
- Log cleanup results for monitoring

### Security Validations
When implementing any endpoint:
- Input validation for all user-provided data
- Country must be in supported regions list
- WireGuard public keys must be valid base64 (44 chars)
- Client IPs tracked for rate limiting
- No SQL injection vectors (use Firestore queries properly)
- CORS configured for frontend domain only
- All secrets via Secret Manager, never hardcoded

## Performance Targets

- Provisioning time: <3 minutes (95th percentile)
- API response time: <500ms (excluding provisioning wait)
- Frontend load time: <2 seconds
- QR code generation: <100ms
- Cleanup success rate: 100%

## Cost Constraints

- Fixed monthly cost: ~$15-25 (load balancer + static IP)
- Per-session cost: ~$0.24 (24h instance + egress)
- Set up billing alerts at $50 and $100 thresholds
- Implement instance count quotas (100 global max)

## Testing Requirements

### Security Testing
- No XSS vulnerabilities in frontend
- No CSRF attacks possible
- Rate limiting cannot be bypassed
- Instance isolation verified (no cross-VPN traffic)
- Private keys never transmitted or logged

### Functional Testing
- QR codes work on iOS WireGuard app
- QR codes work on Android WireGuard app
- Desktop config files work on Windows/macOS/Linux
- All 11 regions provision successfully
- Cleanup executes after 24 hours
- Graceful handling of GCP quota errors

## Monitoring & Alerts

Set up Cloud Monitoring alerts for:
- Active instance count >50 (cost control)
- Provisioning failure rate >10%
- Cleanup failures (any)
- Load balancer downtime
- CrowdSec ban events (potential attack)

## Phase-Based Development

This project follows a phased approach:
1. **Phase 1** (Weeks 1-2): Foundation - Manual provisioning, load balancer, basic cleanup
2. **Phase 2** (Weeks 3-4): Backend API - Automated provisioning, multi-region support
3. **Phase 3** (Weeks 5-6): Frontend - React UI, QR codes, mobile-responsive design
4. **Phase 4** (Week 7): Security hardening, monitoring, penetration testing
5. **Phase 5** (Week 8): Polish and launch

Always consult PRD.md for detailed requirements when implementing features.

---

## Serena Memory System

This project uses Serena MCP for semantic code understanding and persistent memory. The following memories contain critical project information:

### Available Memories
- **project-architecture.md** - System architecture, components, data flow, security layers
- **api-specifications.md** - API endpoints, request/response formats, validation rules, error codes
- **development-workflow.md** - Project structure, development commands, testing strategy, CI/CD
- **security-requirements.md** - Security principles, threat model, IAM permissions, incident response
- **cost-monitoring.md** - Cost structure, optimization strategies, monitoring setup, alerts

### When to Read Memories
- **Before starting any feature**: Read relevant memory to understand context
- **project-architecture.md**: When designing new components or understanding data flow
- **api-specifications.md**: When implementing or modifying API endpoints
- **development-workflow.md**: When setting up development environment or CI/CD
- **security-requirements.md**: When implementing authentication, authorization, or data handling
- **cost-monitoring.md**: When adding resource provisioning or cleanup logic

### Using Serena Tools
Serena provides semantic code navigation. Use these tools for this project:

**Symbol Navigation** (when code exists):
- `find_symbol(name_path_pattern="ClassName/method_name")` - Find specific functions/classes
- `get_symbols_overview(relative_path="backend/app/")` - Get file structure overview
- `find_referencing_symbols(name_path="function_name")` - Find where code is used

**Search & Analysis**:
- `search_for_pattern(substring_pattern="WireGuard")` - Find code patterns
- `list_dir(relative_path=".", recursive=true)` - Explore directory structure

**Code Editing** (symbol-level precision):
- `replace_symbol_body()` - Replace entire function/class
- `insert_after_symbol()` - Add new code after existing symbol
- `rename_symbol()` - Refactor symbol names across codebase

---

## SuperClaude Skills Integration

This project has access to SuperClaude skills for enhanced development workflows. Use these skills at appropriate stages:

### Planning & Design Phase

**Use `/sc:design`** when:
- Designing API endpoints and data models
- Planning system architecture and component interfaces
- Creating technical specifications for new features
- Example: `/sc:design --think-hard "Design the WireGuard provisioning service architecture"`

**Use `/sc:brainstorm`** when:
- Exploring implementation approaches for complex features
- Discovering edge cases and requirements
- Planning security strategies or cost optimizations
- Example: `/sc:brainstorm "How should we handle VPN instance cleanup failures?"`

**Use `/sc:workflow`** when:
- Breaking down PRD features into implementation steps
- Planning multi-phase development work
- Example: `/sc:workflow "Generate implementation workflow for Phase 2 backend API"`

### Implementation Phase

**Use `/sc:implement`** when:
- Building new features from specifications
- Implementing API endpoints or frontend components
- Example: `/sc:implement --context7 "Implement POST /api/vpn/provision endpoint with FastAPI"`
- Use `--context7` flag for library documentation (FastAPI, React, WireGuard libraries)

**Use `/sc:build`** when:
- Setting up Docker builds for frontend/backend
- Configuring Cloud Build CI/CD pipelines
- Troubleshooting build failures
- Example: `/sc:build --validate "Create production Docker build for FastAPI backend"`

**Use `/sc:test`** when:
- Running pytest test suites
- Executing frontend tests with Vitest
- Analyzing test coverage
- Example: `/sc:test --focus security "Run security test suite for API endpoints"`

### Code Quality & Security Phase

**Use `/sc:analyze`** when:
- Reviewing code for security vulnerabilities
- Analyzing performance bottlenecks
- Checking code quality and best practices
- Example: `/sc:analyze --focus security --think-hard backend/app/`

**Use `/sc:improve`** when:
- Refactoring existing code for better maintainability
- Optimizing performance of slow endpoints
- Applying security best practices
- Example: `/sc:improve --focus performance "Optimize instance provisioning latency"`

**Use `/sc:cleanup`** when:
- Removing dead code or unused dependencies
- Organizing project structure
- Cleaning up test code or debug statements
- Example: `/sc:cleanup backend/app/ --validate`

**Use `/sc:troubleshoot`** when:
- Debugging provisioning failures
- Investigating cost anomalies
- Resolving deployment issues
- Example: `/sc:troubleshoot "VPN instances not being cleaned up after 24 hours"`

### Documentation & Knowledge Phase

**Use `/sc:document`** when:
- Creating API documentation (OpenAPI/Swagger)
- Writing setup guides for deployment
- Documenting security procedures
- Example: `/sc:document "Generate OpenAPI spec for VPN provisioning API"`

**Use `/sc:explain`** when:
- Understanding complex WireGuard configurations
- Learning GCP Compute Engine provisioning
- Explaining security concepts to team
- Example: `/sc:explain "How does WireGuard key exchange work?"`

**Use `/sc:index`** when:
- Generating comprehensive project documentation
- Creating knowledge base for new team members
- Example: `/sc:index --scope project`

### Git & Version Control

**Use `/sc:git`** when:
- Creating commits with intelligent messages
- Managing branches and merges
- Preparing pull requests
- Example: `/sc:git commit "Add WireGuard provisioning service"`

### Advanced Orchestration

**Use `/sc:task`** when:
- Executing multi-step complex tasks
- Coordinating parallel development efforts
- Example: `/sc:task --delegate auto "Set up complete backend development environment"`

**Use `/sc:spawn`** when:
- Orchestrating large-scale refactoring
- Managing multiple concurrent development streams
- Example: `/sc:spawn "Implement all Phase 2 backend endpoints in parallel"`

---

## MCP Tools & Flags

### Context7 Integration
Use `--context7` flag for accessing curated library documentation:
- FastAPI documentation and best practices
- React 18 and Vite patterns
- GCP SDK usage (google-cloud-compute, google-cloud-firestore)
- WireGuard configuration references

**Example**: `/sc:implement --context7 "Add rate limiting with FastAPI middleware"`

### Sequential Thinking
Use `--think`, `--think-hard`, or `--ultrathink` for complex problem-solving:
- **`--think`**: Standard analysis (~4K tokens) - Use for most features
- **`--think-hard`**: Deep analysis (~10K tokens) - Use for architecture decisions
- **`--ultrathink`**: Maximum depth (~32K tokens) - Use for security design or system-wide changes

**Example**: `/sc:design --think-hard "Design secure cleanup mechanism with 100% reliability"`

### Token Efficiency
Use `--uc` (ultra-compressed) flag when context is limited:
- Large file analysis
- Working with extensive API specifications
- Multi-file refactoring

**Example**: `/sc:analyze --uc --focus security terraform/modules/`

### Validation & Safety
Use `--validate` or `--safe-mode` for critical operations:
- Production deployments
- Security-sensitive changes
- Cost-impacting infrastructure changes

**Example**: `/sc:build --safe-mode --validate "Deploy backend to production Cloud Run"`

---

## Skill Usage Patterns for This Project

### Pattern 1: Feature Development Cycle
```bash
# 1. Design the feature
/sc:design --think-hard "Design rate limiting mechanism for provisioning API"

# 2. Implement with library docs
/sc:implement --context7 "Implement rate limiting using FastAPI and Redis"

# 3. Test thoroughly
/sc:test --focus security "Test rate limiting edge cases and bypass attempts"

# 4. Analyze for issues
/sc:analyze --focus security,performance backend/app/services/rate_limiter.py

# 5. Document
/sc:document "Generate documentation for rate limiting implementation"
```

### Pattern 2: Security Review Cycle
```bash
# 1. Deep security analysis
/sc:analyze --ultrathink --focus security backend/app/

# 2. Identify improvements
/sc:improve --focus security "Apply OWASP Top 10 best practices"

# 3. Troubleshoot findings
/sc:troubleshoot "Fix identified XSS vulnerability in error responses"

# 4. Validate fixes
/sc:test --focus security "Run security test suite after fixes"
```

### Pattern 3: Infrastructure Deployment
```bash
# 1. Design infrastructure
/sc:design --think-hard "Design Terraform module for VPN instance template"

# 2. Implement with validation
/sc:implement --validate "Create Terraform module for load balancer with Caddy/CrowdSec"

# 3. Build and validate
/sc:build --safe-mode "Apply Terraform configuration to production"

# 4. Monitor costs
/sc:troubleshoot "Investigate cost spike in Compute Engine"
```

### Pattern 4: Complex Problem Solving
```bash
# 1. Brainstorm solutions
/sc:brainstorm "What are the best approaches for ensuring 100% cleanup success rate?"

# 2. Think deeply about design
/sc:design --ultrathink "Design redundant cleanup system with Cloud Scheduler + manual scripts"

# 3. Implement solution
/sc:implement --context7 "Implement cleanup Cloud Function with exponential backoff"

# 4. Reflect on implementation
/sc:reflect "Validate cleanup implementation against reliability requirements"
```

---

## Quick Reference: When to Use Which Tool

| Task | Primary Skill | Flags | Alternative |
|------|--------------|-------|-------------|
| Design new API endpoint | `/sc:design` | `--think-hard` | `/sc:brainstorm` |
| Implement backend feature | `/sc:implement` | `--context7` | Manual implementation |
| Add React component | `/sc:implement` | `--context7` | Manual implementation |
| Write tests | `/sc:test` | `--focus security` | pytest/vitest directly |
| Security review | `/sc:analyze` | `--focus security --think-hard` | Manual review |
| Fix performance issue | `/sc:troubleshoot` | `--think` | `/sc:improve` |
| Optimize code | `/sc:improve` | `--focus performance` | `/sc:analyze` first |
| Create docs | `/sc:document` | - | Manual writing |
| Setup CI/CD | `/sc:build` | `--validate` | Manual setup |
| Complex refactoring | `/sc:task` | `--delegate auto` | `/sc:spawn` |
| Understand codebase | `/sc:explain` | - | Serena `get_symbols_overview` |
| Debug production issue | `/sc:troubleshoot` | `--think-hard` | Manual debugging |

---

## Important Reminders

1. **Always check Serena memories first** before asking architecture questions
2. **Use Context7 (`--context7`)** when working with FastAPI, React, GCP SDK, or WireGuard
3. **Use validation flags** (`--validate`, `--safe-mode`) for production changes
4. **Consult PRD.md** for feature requirements and acceptance criteria
5. **Follow security-first principles** - use `/sc:analyze --focus security` frequently
6. **Monitor costs** - use Serena memory `cost-monitoring.md` before adding resource provisioning
7. **Think before implementing** - use `/sc:design --think-hard` for complex features