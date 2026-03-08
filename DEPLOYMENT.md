# Deployment Guide

Comprehensive deployment guide for the Generic RAG Web Application covering local development, production deployment, GPU configuration, scaling, monitoring, and troubleshooting.

## Table of Contents

1. [Local Development](#local-development)
2. [Production Deployment](#production-deployment)
3. [GPU Configuration](#gpu-configuration)
4. [CPU vs GPU Configuration](#cpu-vs-gpu-configuration)
5. [Scaling](#scaling)
6. [Monitoring](#monitoring)
7. [Backup and Recovery](#backup-and-recovery)
8. [Troubleshooting](#troubleshooting)
9. [Best Practices](#best-practices)

## Local Development

### Prerequisites

- Docker 24.0+
- Docker Compose 2.20+
- 16 GB RAM minimum
- 50 GB disk space

### Steps

1. Clone repository and configure:
   ```bash
   git clone <repo-url>
   cd ai-generic-web-rag
   cp .env.example .env
   ```

2. Start services:
   ```bash
   docker-compose up -d
   ```

3. Verify services are running:
   ```bash
   make health
   ```

4. Access application at http://localhost:3000

## Production Deployment

### Security Hardening

1. **Change default passwords**:
   ```bash
   # Generate secure password
   openssl rand -base64 32
   
   # Update .env
   POSTGRES_PASSWORD=<secure-password>
   JWT_SECRET=<secure-secret>
   ```

2. **Configure TLS/SSL**:
   - Use reverse proxy (nginx/traefik) with Let's Encrypt
   - Terminate SSL at proxy level
   - Configure internal network encryption

3. **Enable authentication**:
   - Implement JWT authentication in API
   - Configure user management
   - Set appropriate rate limits

4. **Network isolation**:
   - Use Docker networks for service isolation
   - Expose only necessary ports
   - Configure firewall rules

### Environment Configuration

Production `.env` example:

```bash
# Database
POSTGRES_PASSWORD=<secure-password>
POSTGRES_PORT=5432

# Models
EMBEDDING_MODEL=BAAI/bge-m3
LLM_MODEL=mistralai/Mistral-7B-Instruct-v0.2
DEVICE=cuda
GPU_COUNT=1

# API
JWT_SECRET=<secure-secret>
RATE_LIMIT_ANONYMOUS=50
RATE_LIMIT_AUTHENTICATED=500

# Performance
MAX_PROMPT_TOKENS=4096
TOP_K=5
SIMILARITY_THRESHOLD=0.7
```

### Resource Requirements

**Minimum (CPU-only)**:
- 16 GB RAM
- 4 CPU cores
- 50 GB SSD

**Recommended (GPU)**:
- 32 GB RAM
- 8 CPU cores
- 100 GB SSD
- NVIDIA GPU with 16+ GB VRAM

**High Performance**:
- 64 GB RAM
- 16+ CPU cores
- 500 GB SSD
- NVIDIA GPU with 24+ GB VRAM

## GPU Configuration

### NVIDIA GPU Setup

#### Prerequisites

- NVIDIA GPU with compute capability 7.0+ (RTX 20xx series or newer)
- NVIDIA drivers version 535+ installed
- CUDA 12.0+ compatible GPU
- Minimum 16GB VRAM (24GB+ recommended for production)

#### Step 1: Install NVIDIA Drivers

**Ubuntu/Debian**:
```bash
# Check current driver
nvidia-smi

# Install latest driver (if needed)
sudo apt-get update
sudo apt-get install -y nvidia-driver-535

# Reboot
sudo reboot

# Verify installation
nvidia-smi
```

**Expected output**:
```
+-----------------------------------------------------------------------------+
| NVIDIA-SMI 535.xx.xx    Driver Version: 535.xx.xx    CUDA Version: 12.2   |
|-------------------------------+----------------------+----------------------+
| GPU  Name        Persistence-M| Bus-Id        Disp.A | Volatile Uncorr. ECC |
| Fan  Temp  Perf  Pwr:Usage/Cap|         Memory-Usage | GPU-Util  Compute M. |
|===============================+======================+======================|
|   0  NVIDIA RTX 4090     Off  | 00000000:01:00.0 Off |                  Off |
| 30%   45C    P8    25W / 450W |      0MiB / 24564MiB |      0%      Default |
+-------------------------------+----------------------+----------------------+
```

#### Step 2: Install NVIDIA Container Toolkit

The NVIDIA Container Toolkit allows Docker containers to access GPU resources.

**Ubuntu/Debian**:
```bash
# Add NVIDIA package repository
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# Install toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Configure Docker
sudo nvidia-ctk runtime configure --runtime=docker

# Restart Docker
sudo systemctl restart docker
```

#### Step 3: Verify GPU Access in Docker

Test that Docker can access the GPU:

```bash
docker run --rm --gpus all nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi
```

You should see the same `nvidia-smi` output as on the host system.

#### Step 4: Configure Application for GPU

Update `.env` file:

```bash
# Device Configuration
DEVICE=cuda                    # Enable GPU acceleration
GPU_COUNT=1                    # Number of GPUs to use

# Model Configuration (GPU-optimized)
EMBEDDING_MODEL=BAAI/bge-m3
LLM_MODEL=mistralai/Mistral-7B-Instruct-v0.2
EMBEDDING_BATCH_SIZE=64        # Larger batch size for GPU
```

#### Step 5: Start Services with GPU

```bash
# Stop existing services
docker-compose down

# Start with GPU support
docker-compose up -d

# Verify GPU usage
docker stats

# Check GPU utilization
watch -n 1 nvidia-smi
```

### Multi-GPU Configuration

For systems with multiple GPUs:

**Option 1: Use all GPUs**:
```yaml
# docker-compose.override.yml
version: '3.8'

services:
  embedding-service:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]

  llm-service:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
```

**Option 2: Assign specific GPUs**:
```yaml
# docker-compose.override.yml
version: '3.8'

services:
  embedding-service:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              device_ids: ['0']  # Use GPU 0
              capabilities: [gpu]

  llm-service:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              device_ids: ['1']  # Use GPU 1
              capabilities: [gpu]
```

Update `.env`:
```bash
GPU_COUNT=2
```

### GPU Performance Optimization

**1. Enable TensorFloat-32 (TF32)**:
```bash
# .env
CUDA_TF32=1
```

**2. Optimize CUDA settings**:
```bash
# .env
CUDA_LAUNCH_BLOCKING=0
CUDA_CACHE_MAXSIZE=2147483648
```

**3. Use mixed precision**:
```bash
# .env
USE_FP16=true  # Half precision for faster inference
```

**4. Increase batch sizes**:
```bash
# .env
EMBEDDING_BATCH_SIZE=128
LLM_BATCH_SIZE=8
```

### GPU Monitoring

Monitor GPU usage in real-time:

```bash
# Watch GPU utilization
watch -n 1 nvidia-smi

# Detailed GPU stats
nvidia-smi dmon -s pucvmet

# GPU memory usage
nvidia-smi --query-gpu=memory.used,memory.total --format=csv

# Container GPU usage
docker stats
```

### GPU Troubleshooting

**GPU not detected in container**:
```bash
# Check NVIDIA Container Toolkit
nvidia-ctk --version

# Verify Docker runtime
docker info | grep -i runtime

# Test GPU access
docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi
```

**Out of memory errors**:
```bash
# Reduce batch sizes
EMBEDDING_BATCH_SIZE=16
LLM_BATCH_SIZE=1

# Use model quantization
LLM_MODEL=TheBloke/Mistral-7B-Instruct-v0.2-GPTQ

# Clear GPU cache
docker-compose restart embedding-service llm-service
```

**Driver version mismatch**:
```bash
# Update NVIDIA drivers
sudo apt-get update
sudo apt-get install --only-upgrade nvidia-driver-535

# Reboot
sudo reboot
```

## CPU vs GPU Configuration

### Performance Comparison

| Metric | CPU (16 cores) | GPU (RTX 4090) | Speedup |
|--------|----------------|----------------|---------|
| Embedding Generation | 10-50 chunks/s | 100-500 chunks/s | 10-50x |
| LLM Inference (512 tokens) | 20-30s | 2-5s | 6-10x |
| End-to-end Query | 25-35s | 3-7s | 7-10x |
| Concurrent Users | 10-20 | 100+ | 5-10x |
| Memory Usage | 8-16 GB | 16-24 GB VRAM | - |
| Power Consumption | 100-150W | 300-450W | - |

### When to Use CPU

**Advantages**:
- Lower cost (no GPU required)
- Lower power consumption
- Easier deployment (no special drivers)
- Good for development and testing
- Sufficient for low-traffic applications (<10 queries/hour)

**Recommended for**:
- Development environments
- Small documentation sets (<1000 documents)
- Low query volume (<100 queries/day)
- Budget-constrained deployments
- Testing and prototyping

**CPU Configuration**:
```bash
# .env
DEVICE=cpu
EMBEDDING_MODEL=BAAI/bge-base-en-v1.5  # Smaller model
LLM_MODEL=mistralai/Mistral-7B-Instruct-v0.2
EMBEDDING_BATCH_SIZE=8
LLM_BATCH_SIZE=1
MAX_WORKERS=4
```

### When to Use GPU

**Advantages**:
- 10-50x faster inference
- Better user experience (faster responses)
- Supports higher concurrent users
- Enables real-time streaming
- Better for large documentation sets

**Recommended for**:
- Production environments
- High query volume (>100 queries/day)
- Large documentation sets (>1000 documents)
- Real-time applications
- Multiple concurrent users

**GPU Configuration**:
```bash
# .env
DEVICE=cuda
GPU_COUNT=1
EMBEDDING_MODEL=BAAI/bge-m3
LLM_MODEL=mistralai/Mistral-7B-Instruct-v0.2
EMBEDDING_BATCH_SIZE=64
LLM_BATCH_SIZE=8
USE_FP16=true
```

### Hybrid Configuration

For cost optimization, use GPU for LLM and CPU for embeddings:

```yaml
# docker-compose.override.yml
version: '3.8'

services:
  embedding-service:
    environment:
      - DEVICE=cpu
    deploy:
      resources:
        limits:
          cpus: '8'
          memory: 16G

  llm-service:
    environment:
      - DEVICE=cuda
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

### Cost Analysis

**CPU-only Deployment** (AWS c6i.4xlarge):
- Instance cost: ~$0.68/hour
- No GPU costs
- Total: ~$490/month

**GPU Deployment** (AWS g5.2xlarge with A10G):
- Instance cost: ~$1.21/hour
- GPU included
- Total: ~$870/month
- **ROI**: 10x performance for 1.8x cost

**Recommendation**: Use GPU for production if query volume > 100/day.

## Scaling

### Horizontal Scaling

1. **Database Read Replicas**:
   - Set up PostgreSQL streaming replication
   - Route read queries to replicas
   - Keep writes on primary

2. **API Service Scaling**:
   ```bash
   docker-compose up -d --scale api-backend=3
   ```

3. **Load Balancer**:
   - Use nginx or traefik for load balancing
   - Configure health checks
   - Enable session affinity for conversations

### Vertical Scaling

1. **Increase container resources**:
   ```yaml
   # docker-compose.yml
   services:
     api-backend:
       deploy:
         resources:
           limits:
             cpus: '4'
             memory: 8G
   ```

2. **Optimize database**:
   - Increase shared_buffers
   - Tune work_mem
   - Configure effective_cache_size

### Caching

1. **Add Redis for caching**:
   ```yaml
   redis:
     image: redis:7-alpine
     ports:
       - "6379:6379"
   ```

2. **Cache embeddings and responses**:
   - Cache frequently queried embeddings
   - Cache LLM responses (TTL: 1 hour)
   - Cache conversation history

## Monitoring

### Logging

1. **Centralized logging**:
   ```yaml
   # docker-compose.yml
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

2. **View logs**:
   ```bash
   docker-compose logs -f api-backend
   docker-compose logs --tail=100 ingestion-service
   ```

### Metrics

1. **Prometheus + Grafana**:
   - Expose metrics endpoints
   - Configure Prometheus scraping
   - Create Grafana dashboards

2. **Key metrics to monitor**:
   - Query latency (p50, p95, p99)
   - Throughput (queries/second)
   - Error rates
   - Database connection pool usage
   - GPU utilization
   - Memory usage

### Health Checks

```bash
# Check all services
make health

# Individual service health
curl http://localhost:8080/health
curl http://localhost:8001/health
curl http://localhost:8002/health
```

## Backup and Recovery

### Database Backup

1. **Automated backups**:
   ```bash
   # Backup script
   docker exec rag-postgres pg_dump -U rag_user rag_db > backup_$(date +%Y%m%d).sql
   ```

2. **Restore from backup**:
   ```bash
   docker exec -i rag-postgres psql -U rag_user rag_db < backup_20240101.sql
   ```

3. **Schedule backups**:
   ```bash
   # Crontab entry
   0 2 * * * /path/to/backup-script.sh
   ```

### Volume Backup

```bash
# Backup volumes
docker run --rm -v rag_postgres_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres_data_backup.tar.gz /data

# Restore volumes
docker run --rm -v rag_postgres_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/postgres_data_backup.tar.gz -C /
```

### Disaster Recovery

1. **Document configuration**:
   - Keep `.env` in secure location
   - Document custom configurations
   - Maintain deployment runbook

2. **Test recovery procedures**:
   - Regular restore testing
   - Verify data integrity
   - Measure recovery time

3. **High availability**:
   - Database replication
   - Service redundancy
   - Geographic distribution

## Troubleshooting

### Common Issues

#### 1. Services Won't Start

**Symptoms**:
- Containers exit immediately
- "Connection refused" errors
- Services stuck in "starting" state

**Diagnosis**:
```bash
# Check service status
docker-compose ps

# View logs
docker-compose logs

# Check specific service
docker-compose logs api-backend
docker-compose logs postgres
```

**Solutions**:

**Port conflicts**:
```bash
# Check what's using the port
sudo lsof -i :8080
sudo lsof -i :5432

# Change ports in .env
POSTGRES_PORT=5433
API_PORT=8081

# Restart
docker-compose down
docker-compose up -d
```

**Insufficient memory**:
```bash
# Check available memory
free -h

# Check Docker memory limit
docker info | grep -i memory

# Increase Docker memory (Docker Desktop)
# Settings > Resources > Memory > 16GB+

# Or reduce model sizes
EMBEDDING_MODEL=BAAI/bge-base-en-v1.5
LLM_MODEL=TheBloke/Mistral-7B-Instruct-v0.2-GPTQ
```

**Docker daemon not running**:
```bash
# Start Docker
sudo systemctl start docker

# Enable on boot
sudo systemctl enable docker

# Check status
sudo systemctl status docker
```

#### 2. Ingestion Not Working

**Symptoms**:
- Documents not appearing in search results
- Ingestion service logs show errors
- No chunks in database

**Diagnosis**:
```bash
# Check ingestion service
docker-compose logs ingestion-service

# Check docs directory
ls -la docs/

# Check database
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  SELECT COUNT(*) FROM documents;
  SELECT COUNT(*) FROM text_chunks;
"
```

**Solutions**:

**No markdown files**:
```bash
# Add test document
echo "# Test Document\n\nThis is a test." > docs/test.md

# Trigger manual ingestion
curl -X POST http://localhost:8080/api/ingest
```

**Permission issues**:
```bash
# Fix permissions
chmod -R 755 docs/
chown -R $USER:$USER docs/

# Restart ingestion service
docker-compose restart ingestion-service
```

**Database connection failed**:
```bash
# Check PostgreSQL
docker-compose ps postgres

# Check database health
docker-compose exec postgres pg_isready -U rag_user

# Check connection from ingestion service
docker-compose exec ingestion-service python -c "
from shared.database import init_db
init_db()
print('Connection successful')
"
```

**Embedding service unavailable**:
```bash
# Check embedding service
curl http://localhost:8001/health

# Restart if needed
docker-compose restart embedding-service

# Check logs
docker-compose logs embedding-service
```

#### 3. Slow Responses

**Symptoms**:
- Queries take >30 seconds
- Timeouts
- Poor user experience

**Diagnosis**:
```bash
# Check system resources
docker stats

# Check GPU usage (if applicable)
nvidia-smi

# Check database performance
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  SELECT * FROM pg_stat_activity WHERE state = 'active';
"

# Check metrics
curl http://localhost:8080/metrics | grep duration
```

**Solutions**:

**Enable GPU acceleration**:
```bash
# Update .env
DEVICE=cuda
GPU_COUNT=1

# Restart services
docker-compose down
docker-compose up -d

# Verify GPU usage
nvidia-smi
```

**Reduce context size**:
```bash
# Update .env
TOP_K=3                    # Reduce from 5
CHUNK_SIZE=256             # Reduce from 512
MAX_PROMPT_TOKENS=2048     # Reduce from 4096

# Restart
docker-compose restart api-backend
```

**Use quantized models**:
```bash
# Update .env
LLM_MODEL=TheBloke/Mistral-7B-Instruct-v0.2-GPTQ
EMBEDDING_MODEL=BAAI/bge-base-en-v1.5

# Rebuild and restart
docker-compose build llm-service embedding-service
docker-compose up -d
```

**Optimize database**:
```bash
# Vacuum and analyze
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  VACUUM ANALYZE text_chunks;
  VACUUM ANALYZE documents;
"

# Rebuild vector index
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  REINDEX INDEX idx_text_chunks_embedding;
"
```

**Add more resources**:
```yaml
# docker-compose.override.yml
services:
  llm-service:
    deploy:
      resources:
        limits:
          cpus: '8'
          memory: 16G
  
  api-backend:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 8G
```

#### 4. GPU Not Detected

**Symptoms**:
- Services fall back to CPU
- `nvidia-smi` not found in container
- CUDA errors in logs

**Diagnosis**:
```bash
# Check host GPU
nvidia-smi

# Check Docker GPU access
docker run --rm --gpus all nvidia/cuda:12.0-base nvidia-smi

# Check container GPU
docker-compose exec llm-service nvidia-smi

# Check NVIDIA Container Toolkit
nvidia-ctk --version
```

**Solutions**:

**Install/reinstall NVIDIA Container Toolkit**:
```bash
# Remove old installation
sudo apt-get purge nvidia-container-toolkit

# Install latest version
distribution=$(. /etc/os-release;echo $ID$VERSION_ID)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/$distribution/libnvidia-container.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Configure Docker
sudo nvidia-ctk runtime configure --runtime=docker

# Restart Docker
sudo systemctl restart docker
```

**Update NVIDIA drivers**:
```bash
# Check current version
nvidia-smi

# Update drivers
sudo apt-get update
sudo apt-get install --only-upgrade nvidia-driver-535

# Reboot
sudo reboot
```

**Verify docker-compose configuration**:
```yaml
# docker-compose.yml
services:
  llm-service:
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
```

#### 5. Database Issues

**Connection refused**:
```bash
# Check PostgreSQL status
docker-compose ps postgres

# Check logs
docker-compose logs postgres

# Restart PostgreSQL
docker-compose restart postgres

# Wait for health check
docker-compose exec postgres pg_isready -U rag_user
```

**Out of disk space**:
```bash
# Check disk usage
df -h

# Check Docker disk usage
docker system df

# Clean up Docker
docker system prune -a --volumes

# Clean up old logs
docker-compose logs --tail=0 > /dev/null
```

**Slow queries**:
```bash
# Check database size
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  SELECT pg_size_pretty(pg_database_size('rag_db'));
  SELECT pg_size_pretty(pg_total_relation_size('text_chunks'));
"

# Check slow queries
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  SELECT query, mean_exec_time, calls 
  FROM pg_stat_statements 
  ORDER BY mean_exec_time DESC 
  LIMIT 10;
"

# Vacuum and analyze
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  VACUUM ANALYZE;
"

# Update statistics
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  ANALYZE text_chunks;
"
```

**Connection pool exhausted**:
```bash
# Check active connections
docker-compose exec postgres psql -U rag_user -d rag_db -c "
  SELECT count(*) FROM pg_stat_activity;
"

# Increase max connections
# Edit database/postgresql.conf
max_connections = 200

# Restart PostgreSQL
docker-compose restart postgres
```

#### 6. Memory Errors

**OOM (Out of Memory) errors**:

**Symptoms**:
- Containers killed by OOM killer
- "Killed" in logs
- Services restart repeatedly

**Solutions**:

**Reduce model sizes**:
```bash
# Use smaller models
EMBEDDING_MODEL=BAAI/bge-base-en-v1.5  # 438 MB vs 2.27 GB
LLM_MODEL=TheBloke/Mistral-7B-Instruct-v0.2-GPTQ  # 4.7 GB vs 14.5 GB

# Rebuild
docker-compose build
docker-compose up -d
```

**Increase swap space**:
```bash
# Create 8GB swap file
sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Make permanent
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

**Limit container memory**:
```yaml
# docker-compose.override.yml
services:
  llm-service:
    deploy:
      resources:
        limits:
          memory: 8G
        reservations:
          memory: 4G
  
  embedding-service:
    deploy:
      resources:
        limits:
          memory: 4G
        reservations:
          memory: 2G
```

**Reduce batch sizes**:
```bash
# .env
EMBEDDING_BATCH_SIZE=8     # Reduce from 32
LLM_BATCH_SIZE=1           # Reduce from 4
```

#### 7. API Errors

**429 Too Many Requests**:
```bash
# Increase rate limits
RATE_LIMIT_ANONYMOUS=200
RATE_LIMIT_AUTHENTICATED=2000

# Restart API
docker-compose restart api-backend
```

**400 Bad Request - Security Error**:
- Query rejected by LLM Guard
- Rephrase query to avoid:
  - Prompt injection attempts
  - Toxic or harmful content
  - Personally identifiable information

**503 Service Unavailable**:
```bash
# Check service status
docker-compose ps

# Wait for services to start (1-2 minutes)
sleep 120

# Check health
curl http://localhost:8080/health

# Restart if needed
docker-compose restart api-backend
```

### Diagnostic Commands

**System health check**:
```bash
# Run health check script
./scripts/health-check.sh

# Or manually check each service
curl http://localhost:8080/health
curl http://localhost:8001/health
curl http://localhost:8002/health
```

**Collect logs**:
```bash
# All services
docker-compose logs > logs.txt

# Specific timeframe
docker-compose logs --since 1h > logs.txt

# Follow logs
docker-compose logs -f
```

**Check system resources**:
```bash
# Docker stats
docker stats

# System resources
htop

# Disk usage
df -h
du -sh /var/lib/docker

# Memory usage
free -h
```

**Database diagnostics**:
```bash
# Connect to database
docker-compose exec postgres psql -U rag_user -d rag_db

# Check table sizes
SELECT 
  schemaname,
  tablename,
  pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

# Check index usage
SELECT 
  schemaname,
  tablename,
  indexname,
  idx_scan,
  idx_tup_read,
  idx_tup_fetch
FROM pg_stat_user_indexes
ORDER BY idx_scan DESC;

# Check active queries
SELECT pid, usename, state, query, query_start
FROM pg_stat_activity
WHERE state != 'idle'
ORDER BY query_start;
```

### Getting Help

1. **Check logs** for all services:
   ```bash
   docker-compose logs > logs.txt
   ```

2. **Check system resources**:
   ```bash
   docker stats
   free -h
   df -h
   ```

3. **Verify configuration**:
   ```bash
   cat .env
   docker-compose config
   ```

4. **Run health checks**:
   ```bash
   ./scripts/health-check.sh
   ```

5. **Review documentation**:
   - [README.md](README.md) - Setup and usage
   - [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - Architecture details
   - [docs/API.md](docs/API.md) - API documentation

6. **Get support**:
   - GitHub Issues: [repository-url]/issues
   - Documentation: [repository-url]/docs
   - Email: support@example.com

## Best Practices

### Security

1. **Change default passwords**:
   ```bash
   openssl rand -base64 32
   ```

2. **Enable TLS in production**:
   ```bash
   ./scripts/generate-certs.sh
   ENABLE_TLS=true
   ```

3. **Use environment-specific configs**:
   - `.env.development`
   - `.env.production`

4. **Restrict network access**:
   - Use firewall rules
   - Expose only necessary ports
   - Use VPN for admin access

5. **Regular updates**:
   ```bash
   docker-compose pull
   docker-compose up -d
   ```

### Performance

1. **Enable GPU acceleration** for production
2. **Use caching** (Redis) for frequently accessed data
3. **Optimize database** with regular VACUUM and ANALYZE
4. **Monitor metrics** with Prometheus and Grafana
5. **Scale horizontally** for high traffic

### Reliability

1. **Implement health checks** in load balancer
2. **Set up monitoring** and alerting
3. **Regular backups** (automated daily)
4. **Test disaster recovery** procedures
5. **Use read replicas** for database scaling

### Maintenance

1. **Regular updates**:
   - Update base images monthly
   - Update dependencies quarterly
   - Update NVIDIA drivers as needed

2. **Database maintenance**:
   ```bash
   # Weekly
   VACUUM ANALYZE;
   
   # Monthly
   REINDEX DATABASE rag_db;
   ```

3. **Log rotation**:
   ```yaml
   # docker-compose.yml
   logging:
     driver: "json-file"
     options:
       max-size: "10m"
       max-file: "3"
   ```

4. **Cleanup**:
   ```bash
   # Monthly
   docker system prune -a
   ```

### Monitoring

1. **Set up Prometheus** for metrics collection
2. **Create Grafana dashboards** for visualization
3. **Configure alerts** for critical issues
4. **Monitor key metrics**:
   - Query latency
   - Error rates
   - Resource usage
   - Database performance

### Documentation

1. **Document your configuration**
2. **Maintain runbooks** for common tasks
3. **Keep deployment notes** updated
4. **Document custom modifications**

## Conclusion

This deployment guide covers the essential aspects of deploying and maintaining the Generic RAG Web Application. For additional help:

- **README.md**: Quick start and basic usage
- **docs/ARCHITECTURE.md**: System architecture
- **docs/API.md**: API reference
- **SECURITY_IMPLEMENTATION.md**: Security details

For issues or questions, please open a GitHub issue or contact support.
