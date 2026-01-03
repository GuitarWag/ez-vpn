# EZ-VPN Cost Monitoring & Optimization

## Cost Structure

### Fixed Monthly Costs
| Component | Specification | Monthly Cost | Notes |
|-----------|--------------|--------------|-------|
| Load Balancer (e2-micro) | 730 hours | $6.11 | Always-on |
| Static External IP | 1 IP | $3.50 | Load balancer IP |
| Cloud Run (Frontend) | Minimal traffic | $0-5 | Auto-scaling |
| Cloud Run (Backend) | Minimal traffic | $0-5 | Auto-scaling |
| Firestore | <1GB storage | $0-2 | Low reads/writes |
| Secret Manager | <100 secrets | $0-1 | Pay per access |
| **Total Fixed** | | **~$15-25/month** | Base operational cost |

### Variable Costs (Per VPN Session)
| Component | Cost per 24h | Calculation |
|-----------|-------------|-------------|
| e2-micro instance | $0.152 | $0.00633/hour × 24h |
| External IP (ephemeral) | $0.012 | $0.0005/hour × 24h |
| Network egress | $0.080 | $0.008/GB × 10GB avg |
| Firestore operations | $0.0001 | ~10 writes per session |
| Secret Manager | $0.0001 | Create + delete operations |
| **Total per session** | **~$0.24** | Target: <$0.20 |

### Monthly Cost Scenarios
- **Low Usage** (10 sessions/month): Fixed $20 + Variable $2.40 = **~$22**
- **Medium Usage** (100 sessions/month): Fixed $20 + Variable $24 = **~$44**
- **High Usage** (500 sessions/month): Fixed $20 + Variable $120 = **~$140**

## Cost Optimization Strategies

### 1. Network Egress Optimization
- Use closest region to reduce latency and egress costs
- Egress pricing varies by region:
  - Within same continent: $0.01/GB
  - Cross-continent: $0.08-0.23/GB
- **Action**: Encourage users to select geographically close regions

### 2. Instance Lifecycle Management
- **Critical**: 100% cleanup success rate required
- Zombie instances = runaway costs ($4.56/instance/month)
- **Monitoring**: Alert on ANY cleanup failure
- **Redundancy**: Cloud Scheduler + manual backup script

### 3. Instance Sizing
- e2-micro sufficient for VPN workload (2 vCPUs, 1GB RAM)
- WireGuard is lightweight (~50MB RAM, low CPU)
- **Do Not**: Over-provision to e2-small ($0.0134/hour = 2x cost)

### 4. IP Address Management
- Use ephemeral IPs (free while instance running)
- Static IPs charged $0.01/hour when not attached
- **Do Not**: Reserve static IPs for VPN instances

### 5. Storage Optimization
- Firestore free tier: 1GB storage, 50K reads/day, 20K writes/day
- Stay under free tier by deleting expired records
- **Action**: Cleanup function deletes Firestore docs after instance deletion

### 6. Secret Manager Optimization
- Charged per access operation ($0.03/10K operations)
- Only access secrets during provisioning (not polling)
- Delete secrets immediately after instance deletion
- **Avoid**: Repeated secret reads during status checks

## Cost Monitoring Setup

### Billing Alerts
Configure in GCP Console → Billing → Budgets & Alerts:

1. **Alert 1: Monthly Budget $50**
   - Threshold: 80% ($40)
   - Action: Email notification
   - Purpose: Early warning for medium usage

2. **Alert 2: Monthly Budget $100**
   - Threshold: 100% ($100)
   - Action: Email + Slack notification
   - Purpose: High usage threshold

3. **Alert 3: Daily Budget $10**
   - Threshold: 100% ($10/day)
   - Action: Email + investigate immediately
   - Purpose: Detect runaway costs (attack or cleanup failure)

### Cost Attribution Labels
Apply labels to all resources for cost tracking:
```
project: ez-vpn
component: load-balancer | vpn-instance | backend | frontend
environment: dev | staging | prod
region: <gcp-region>
```

### BigQuery Billing Export
Enable billing export to BigQuery for detailed analysis:

**Query 1: Cost by Region**
```sql
SELECT
  labels.region,
  SUM(cost) as total_cost,
  COUNT(DISTINCT resource.name) as instance_count,
  AVG(cost) as avg_cost_per_instance
FROM `project.dataset.gcp_billing_export`
WHERE service.description = 'Compute Engine'
  AND labels.project = 'ez-vpn'
  AND DATE(_PARTITIONTIME) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY labels.region
ORDER BY total_cost DESC
```

**Query 2: Cost by Component**
```sql
SELECT
  labels.component,
  service.description,
  SUM(cost) as total_cost
FROM `project.dataset.gcp_billing_export`
WHERE labels.project = 'ez-vpn'
  AND DATE(_PARTITIONTIME) >= DATE_SUB(CURRENT_DATE(), INTERVAL 30 DAY)
GROUP BY labels.component, service.description
ORDER BY total_cost DESC
```

**Query 3: Zombie Instance Detection**
```sql
-- Instances running >24 hours (should not exist)
SELECT
  resource.name as instance_name,
  labels.region,
  SUM(usage.amount) as hours_running,
  SUM(cost) as total_cost
FROM `project.dataset.gcp_billing_export`
WHERE service.description = 'Compute Engine'
  AND sku.description LIKE '%Instance%'
  AND labels.project = 'ez-vpn'
  AND DATE(_PARTITIONTIME) >= DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
GROUP BY resource.name, labels.region
HAVING hours_running > 24
ORDER BY hours_running DESC
```

## Cloud Monitoring Dashboards

### Dashboard 1: Cost Overview
Widgets:
- **Total Cost (MTD)**: Current month's spend
- **Cost by Service**: Pie chart (Compute, Firestore, etc.)
- **Cost Trend**: Line chart (daily spend over 30 days)
- **Budget Consumption**: Gauge (% of $100 budget)

### Dashboard 2: Instance Economics
Widgets:
- **Active Instances**: Count of running VPN instances
- **Cost per Session**: Average cost/session (last 7 days)
- **Instance Hours**: Total compute hours used
- **Egress GB**: Total network egress

### Dashboard 3: Cleanup Efficiency
Widgets:
- **Cleanup Success Rate**: % successful cleanups
- **Zombie Instances**: Instances >24h old
- **Cleanup Latency**: Time from expiration to deletion
- **Failed Cleanups**: Alert if any

## Cost Control Mechanisms

### 1. Hard Instance Caps
Implement in backend provisioning logic:
```python
MAX_INSTANCES_GLOBAL = 100
MAX_INSTANCES_PER_REGION = 10

async def check_instance_quota():
    active_count = await firestore.count_active_instances()
    if active_count >= MAX_INSTANCES_GLOBAL:
        raise QuotaExceededError("Global instance limit reached")
```

### 2. Rate Limiting (Cost Protection)
- 5 provisioning requests/hour per IP
- Prevents abuse and cost spikes
- Implement using Cloud Armor + in-app cache

### 3. Emergency Shutdown Procedure
If cost spike detected:
```bash
# 1. Disable provisioning API
gcloud run services update ez-vpn-backend --no-allow-unauthenticated

# 2. List all VPN instances
gcloud compute instances list --filter="name:vpn-*"

# 3. Delete all instances
gcloud compute instances delete $(gcloud compute instances list --filter="name:vpn-*" --format="value(name)") --quiet

# 4. Verify cleanup
gcloud compute instances list --filter="name:vpn-*"

# 5. Check Firestore for orphaned records
# (Use console or script to delete)

# 6. Re-enable API after investigation
gcloud run services update ez-vpn-backend --allow-unauthenticated
```

### 4. Automated Cost Anomaly Detection
Cloud Function triggered daily:
```python
def detect_cost_anomaly(event, context):
    """Alert if daily cost >2x average of last 7 days"""
    today_cost = get_cost_for_date(datetime.now())
    avg_cost_7d = get_average_cost_last_7_days()
    
    if today_cost > (avg_cost_7d * 2):
        send_alert(f"Cost anomaly: ${today_cost} (avg: ${avg_cost_7d})")
```

## Cost Optimization Checklist

Before launch:
- [ ] Billing alerts configured ($50, $100 thresholds)
- [ ] BigQuery billing export enabled
- [ ] Cost monitoring dashboard created
- [ ] Instance caps implemented (100 global, 10 per region)
- [ ] Cleanup function tested (100% success rate)
- [ ] Zombie instance detection script ready
- [ ] Emergency shutdown procedure documented
- [ ] Labels applied to all resources

During operation:
- [ ] Review cost reports weekly
- [ ] Check for zombie instances daily (first 2 weeks)
- [ ] Optimize egress by analyzing region usage
- [ ] Adjust instance caps based on actual usage
- [ ] Monitor cleanup success rate (should be 100%)

## Cost Reduction Ideas (Phase 2+)

### 1. Preemptible VMs
- 60-90% cost reduction
- **Trade-off**: Can be terminated anytime (bad UX for VPN)
- **Verdict**: Not suitable for production

### 2. Committed Use Discounts
- 37% discount for 1-year commit on e2-micro
- **Trade-off**: Requires consistent load balancer usage
- **Action**: Consider after 3 months if usage is stable

### 3. Cloud CDN for Frontend
- Cache static assets globally
- Reduce Cloud Run invocations
- **Estimated savings**: $5-10/month at medium usage

### 4. Regional Egress Optimization
- Analyze which regions are most used
- Consider removing underutilized regions
- Focus on regions with lower egress costs

### 5. Firestore Multi-Tenancy
- Use single Firestore database for dev/staging/prod
- Separate by collection naming
- **Savings**: ~$5/month by avoiding multiple databases
