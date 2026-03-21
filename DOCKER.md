# Docker Quick Start Guide

## Prerequisites

- Docker Desktop (Windows/Mac) or Docker Engine + Docker Compose (Linux)
- Verify installation:
  ```bash
  docker --version
  docker compose version
  ```

## Configuration

1. Copy environment file:
   ```bash
   cp .docker.env .env
   ```

2. Edit `.env` and add your YouTube API key:
   ```
   YOUTUBE_API_KEY=your_actual_api_key_here
   ```

## Commands

### Build Image
```bash
docker compose build
```

### Run Analysis (with API key)
```bash
# Using .env file
docker compose --env-file .env up --build

# Or pass environment variable directly
docker compose up --build -e YOUTUBE_API_KEY=your_key
```

### Run in Detached Mode
```bash
docker compose up -d
docker compose logs -f  # Follow logs
```

### View Outputs
```bash
# Dashboard HTML
./data/output/dashboard.html

# Processed data
./data/processed/
```

### Development Mode (JupyterLab)
```bash
docker compose --profile dev up -d

# Access at: http://localhost:8888/?token=ml-pj-token
```

### Serve Dashboard (HTTP Server)
```bash
docker compose --profile serve up -d

# Access at: http://localhost:8080
```

### Cleanup
```bash
# Stop containers
docker compose down

# Remove volumes (deletes data)
docker compose down -v

# Remove images
docker compose down --rmi all
```

## Troubleshooting

### Permission Issues (Linux)
```bash
# Add user to docker group
sudo usermod -aG docker $USER
# Logout and login again
```

### Port Already in Use
Edit `docker-compose.yml` and change port mappings:
```yaml
ports:
  - "8889:8888"  # Change host port
```

### Rebuild Without Cache
```bash
docker compose build --no-cache
```

### View Container Logs
```bash
docker compose logs -f youtube-analysis
docker compose logs -f jupyter
```

### Execute Commands in Container
```bash
docker compose exec youtube-analysis bash
docker compose exec youtube-analysis uv run python main.py
```

## Architecture

```
┌─────────────────────────────────────────────────────┐
│  Host Machine                                       │
│  ./data/               ← Mounted volume             │
│  .env                  ← API configuration          │
└─────────────────────────────────────────────────────┘
           │
           │ Docker Compose
           ▼
┌─────────────────────────────────────────────────────┐
│  Docker Network (ml-network)                        │
│  ┌──────────────────┐  ┌──────────────────┐        │
│  │ youtube-analysis │  │     jupyter      │        │
│  │   (Python 3.14)  │  │   (JupyterLab)   │        │
│  │   - uv sync      │  │   - Port 8888    │        │
│  │   - main.py      │  │   - notebooks/   │        │
│  └──────────────────┘  └──────────────────┘        │
│           │                      │                  │
│           └──────────┬───────────┘                  │
│                      ▼                              │
│  ┌───────────────────────────────────────┐         │
│  │        dashboard-server               │         │
│  │        (nginx on port 80)             │         │
│  └───────────────────────────────────────┘         │
└─────────────────────────────────────────────────────┘
```

## Security Notes

1. **Never commit `.env`** - Contains API keys
2. **Non-root user** - Container runs as `appuser`
3. **Read-only mount** - `.env` mounted as read-only (`:ro`)
4. **API Key Quotas** - Monitor usage at Google Cloud Console

## Performance Tips

1. **Use Docker volumes** for persistent data (already configured)
2. **Build cache** - Dependencies cached in image layers
3. **Multi-stage builds** - Consider for production to reduce image size
