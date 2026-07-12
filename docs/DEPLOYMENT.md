# Deployment Guide

This guide covers deploying MultiAgentAI to production environments.

## Pre-Deployment Checklist

- [ ] All API keys configured
- [ ] Environment variables set for production
- [ ] CORS origins configured correctly
- [ ] File upload limits appropriate
- [ ] Rate limiting configured
- [ ] Logging configured
- [ ] Health checks working
- [ ] Database backups configured (if using persistent DB)

## Docker Deployment

### Local Docker Testing

```bash
# Build images
docker-compose build

# Run services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
    ports:
      - "8000:8000"
    environment:
      - ENVIRONMENT=production
      - DEBUG=false
      - LOG_LEVEL=INFO
    env_file:
      - ./backend/.env.production
    volumes:
      - backend_data:/app/data
    restart: always
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=production
      - NEXT_PUBLIC_API_URL=https://api.yourdomain.com
    depends_on:
      - backend
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - backend
      - frontend
    restart: always

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    restart: always
    command: redis-server --appendonly yes

volumes:
  backend_data:
  redis_data:
```

Run with:
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## AWS Deployment

### Option 1: AWS ECS (Elastic Container Service)

#### Prerequisites
- AWS CLI installed and configured
- Docker images pushed to ECR

#### Steps

1. **Create ECR Repositories**

```bash
aws ecr create-repository --repository-name ai-agent-backend
aws ecr create-repository --repository-name ai-agent-frontend
```

2. **Build and Push Images**

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag backend
cd backend
docker build -t ai-agent-backend .
docker tag ai-agent-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-backend:latest

# Build and tag frontend
cd ../frontend
docker build -t ai-agent-frontend .
docker tag ai-agent-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-frontend:latest
```

3. **Create ECS Task Definition**

Create `task-definition.json`:

```json
{
  "family": "ai-agent",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "ENVIRONMENT",
          "value": "production"
        }
      ],
      "secrets": [
        {
          "name": "OPENAI_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:account-id:secret:openai-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ai-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "backend"
        }
      }
    }
  ]
}
```

4. **Create ECS Service**

```bash
aws ecs create-service \
  --cluster ai-agent-cluster \
  --service-name ai-agent-service \
  --task-definition ai-agent \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}"
```

### Option 2: AWS App Runner

Simpler alternative to ECS:

```bash
# Create App Runner service
aws apprunner create-service \
  --service-name ai-agent-backend \
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-agent-backend:latest",
      "ImageRepositoryType": "ECR"
    },
    "AutoDeploymentsEnabled": true
  }' \
  --instance-configuration '{
    "Cpu": "1 vCPU",
    "Memory": "2 GB"
  }'
```

### Option 3: AWS Lambda + API Gateway

For serverless deployment (requires code modifications):

1. Use Mangum adapter for FastAPI
2. Deploy frontend to S3 + CloudFront
3. Use API Gateway for backend

## Google Cloud Platform Deployment

### Cloud Run (Recommended)

1. **Build and Push to GCR**

```bash
# Configure Docker for GCR
gcloud auth configure-docker

# Build and push backend
cd backend
docker build -t gcr.io/PROJECT_ID/ai-agent-backend .
docker push gcr.io/PROJECT_ID/ai-agent-backend

# Build and push frontend
cd ../frontend
docker build -t gcr.io/PROJECT_ID/ai-agent-frontend .
docker push gcr.io/PROJECT_ID/ai-agent-frontend
```

2. **Deploy to Cloud Run**

```bash
# Deploy backend
gcloud run deploy ai-agent-backend \
  --image gcr.io/PROJECT_ID/ai-agent-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars ENVIRONMENT=production \
  --set-secrets OPENAI_API_KEY=openai-key:latest

# Deploy frontend
gcloud run deploy ai-agent-frontend \
  --image gcr.io/PROJECT_ID/ai-agent-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars NEXT_PUBLIC_API_URL=https://ai-agent-backend-xxx.run.app
```

## Azure Deployment

### Azure Container Instances

```bash
# Create resource group
az group create --name ai-agent-rg --location eastus

# Create container group
az container create \
  --resource-group ai-agent-rg \
  --name ai-agent-backend \
  --image <registry>.azurecr.io/ai-agent-backend:latest \
  --cpu 1 \
  --memory 2 \
  --ports 8000 \
  --environment-variables ENVIRONMENT=production \
  --secure-environment-variables OPENAI_API_KEY=<key>
```

## Vercel Deployment (Frontend Only)

Perfect for frontend with separate backend:

1. **Install Vercel CLI**

```bash
npm install -g vercel
```

2. **Deploy**

```bash
cd frontend
vercel --prod
```

3. **Configure Environment**

In Vercel dashboard, add:
- `NEXT_PUBLIC_API_URL`: Your backend URL

## Render Deployment

Simple platform for both frontend and backend:

1. **Create `render.yaml`**

```yaml
services:
  - type: web
    name: ai-agent-backend
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app.main:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: ENVIRONMENT
        value: production
      - key: OPENAI_API_KEY
        sync: false

  - type: web
    name: ai-agent-frontend
    env: node
    buildCommand: npm install && npm run build
    startCommand: npm start
    envVars:
      - key: NEXT_PUBLIC_API_URL
        value: https://ai-agent-backend.onrender.com
```

2. **Deploy**

Connect your GitHub repo to Render and it will auto-deploy.

## Environment Configuration

### Production Environment Variables

**Backend (.env.production)**:

```env
# Application
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com

# LLM Keys (use secrets manager in production)
OPENAI_API_KEY=${OPENAI_API_KEY}
ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
GOOGLE_API_KEY=${GOOGLE_API_KEY}

# Database
CHROMA_PERSIST_DIRECTORY=/app/data/chroma

# Redis (if using)
REDIS_HOST=redis
REDIS_PORT=6379

# Rate Limiting
RATE_LIMIT_PER_MINUTE=30

# Monitoring
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}
```

**Frontend (.env.production)**:

```env
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NODE_ENV=production
```

## SSL/TLS Configuration

### Using Let's Encrypt with Nginx

1. **Install Certbot**

```bash
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx
```

2. **Obtain Certificate**

```bash
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

3. **Auto-renewal**

```bash
sudo certbot renew --dry-run
```

### Nginx Configuration

Create `nginx.conf`:

```nginx
upstream backend {
    server backend:8000;
}

upstream frontend {
    server frontend:3000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/nginx/ssl/fullchain.pem;
    ssl_certificate_key /etc/nginx/ssl/privkey.pem;

    # Frontend
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Backend API
    location /api {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Monitoring & Logging

### Application Monitoring

1. **Health Checks**

Set up monitoring for:
- `/api/health` endpoint
- Response time
- Error rates

2. **Logging**

Use centralized logging:
- **AWS**: CloudWatch Logs
- **GCP**: Cloud Logging
- **Azure**: Application Insights
- **Self-hosted**: ELK Stack (Elasticsearch, Logstash, Kibana)

3. **Metrics**

Track:
- Request count
- Response time
- LLM token usage
- Error rates
- Vector DB query time

### Example: CloudWatch Alarms

```bash
aws cloudwatch put-metric-alarm \
  --alarm-name ai-agent-high-error-rate \
  --alarm-description "Alert when error rate is high" \
  --metric-name ErrorRate \
  --namespace AIAgent \
  --statistic Average \
  --period 300 \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancer**: Use ALB (AWS), Cloud Load Balancing (GCP), or Azure Load Balancer
2. **Auto-scaling**: Configure based on CPU/memory usage
3. **Session Storage**: Use Redis for shared session storage
4. **Vector DB**: Consider managed service (Pinecone, Weaviate Cloud)

### Vertical Scaling

Increase resources:
- CPU: 2-4 vCPUs for backend
- Memory: 4-8 GB for backend
- Storage: SSD for vector database

### Caching Strategy

1. **LLM Response Cache**: Cache common queries
2. **Embedding Cache**: Cache document embeddings
3. **CDN**: Use CloudFront/Cloudflare for frontend assets

## Backup & Disaster Recovery

### Data Backup

1. **Vector Database**
```bash
# Backup ChromaDB
tar -czf chroma-backup-$(date +%Y%m%d).tar.gz data/chroma/

# Upload to S3
aws s3 cp chroma-backup-*.tar.gz s3://your-backup-bucket/
```

2. **Uploaded Documents**
```bash
# Backup uploads
tar -czf uploads-backup-$(date +%Y%m%d).tar.gz data/uploads/
```

3. **Automated Backups**

Create a cron job:
```bash
0 2 * * * /path/to/backup-script.sh
```

### Disaster Recovery Plan

1. **Regular backups**: Daily automated backups
2. **Multi-region**: Deploy to multiple regions
3. **Database replication**: Use managed services with replication
4. **Documentation**: Keep deployment docs updated

## Security Best Practices

1. **API Keys**: Use secrets manager (AWS Secrets Manager, GCP Secret Manager)
2. **Network**: Use VPC, security groups, firewall rules
3. **HTTPS**: Always use SSL/TLS in production
4. **Rate Limiting**: Implement rate limiting
5. **Input Validation**: Already handled by Pydantic
6. **CORS**: Restrict to specific origins
7. **Updates**: Keep dependencies updated

## Cost Optimization

### LLM Costs

1. **Caching**: Cache common responses
2. **Model Selection**: Use cheaper models when appropriate
3. **Token Limits**: Set reasonable max_tokens
4. **Streaming**: Use streaming for better UX without extra cost

### Infrastructure Costs

1. **Auto-scaling**: Scale down during low traffic
2. **Spot Instances**: Use spot/preemptible instances
3. **Reserved Instances**: For predictable workloads
4. **CDN**: Reduce bandwidth costs

## Troubleshooting Production Issues

### Common Issues

1. **High Latency**
   - Check LLM API response times
   - Optimize vector search
   - Add caching
   - Scale horizontally

2. **Memory Issues**
   - Increase container memory
   - Optimize ChromaDB settings
   - Clear old sessions

3. **API Rate Limits**
   - Implement exponential backoff
   - Use multiple API keys
   - Add request queuing

### Debugging

1. **Logs**: Check application logs
2. **Metrics**: Monitor CloudWatch/Stackdriver
3. **Tracing**: Use LangSmith for LLM tracing
4. **Health Checks**: Monitor health endpoints

## Post-Deployment Checklist

- [ ] All services running
- [ ] Health checks passing
- [ ] SSL certificate valid
- [ ] Monitoring configured
- [ ] Alerts set up
- [ ] Backups configured
- [ ] Documentation updated
- [ ] Load testing completed
- [ ] Security scan passed
- [ ] Cost monitoring enabled

## Maintenance

### Regular Tasks

- **Weekly**: Review logs and metrics
- **Monthly**: Update dependencies
- **Quarterly**: Security audit
- **Annually**: Architecture review

### Updates

```bash
# Update backend dependencies
cd backend
pip install --upgrade -r requirements.txt

# Update frontend dependencies
cd frontend
npm update

# Rebuild and redeploy
docker-compose build
docker-compose up -d
```

## Support & Resources

- **AWS**: https://aws.amazon.com/documentation/
- **GCP**: https://cloud.google.com/docs
- **Azure**: https://docs.microsoft.com/azure/
- **Docker**: https://docs.docker.com/
- **Kubernetes**: https://kubernetes.io/docs/

---

**Remember**: Always test in a staging environment before deploying to production!
