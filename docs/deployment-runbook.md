# Deployment Runbook

## Production Deployment Checklist

This runbook documents the steps required to deploy the Fried Chicken Manager application to production.

## Pre-Deployment

- [ ] All CI checks passing on the release branch
- [ ] Database migration scripts reviewed and tested on staging
- [ ] Environment variables updated in production secrets manager
- [ ] Rollback plan documented and tested

## Deployment Steps

### 1. Database Migration

```bash
# Connect to production database
psql -h prod-db.internal -U app_user -d fried_chicken_db

# Run migration
\i migrations/latest.sql

# Verify migration
SELECT version FROM schema_migrations ORDER BY version DESC LIMIT 5;
```

### 2. Application Deployment

```bash
# Pull latest image
docker pull registry.internal/fried-chicken-manager:latest

# Rolling update
docker service update --image registry.internal/fried-chicken-manager:latest app_service

# Verify deployment
docker service ps app_service
```

### 3. Health Check

```bash
# Check application health endpoint
curl -f https://api.friedchicken.internal/health

# Expected response:
# {"status": "ok", "version": "x.y.z", "db": "connected"}
```

## Post-Deployment

- [ ] Monitor error rates in Grafana for 15 minutes
- [ ] Verify key user flows in production
- [ ] Update deployment log in Confluence
- [ ] Notify stakeholders via Slack #deployments

## Rollback Procedure

```bash
# Rollback to previous version
docker service update --rollback app_service

# Verify rollback
docker service ps app_service
curl -f https://api.friedchicken.internal/health
```
