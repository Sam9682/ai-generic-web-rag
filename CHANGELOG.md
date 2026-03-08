# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project structure and infrastructure foundation
- Docker Compose configuration with PostgreSQL + pgvector
- Database initialization scripts with schema and indexes
- Shared Python package for common utilities and models
- Microservices architecture setup:
  - Embedding service (placeholder)
  - LLM service (placeholder)
  - Ingestion service (placeholder)
  - API gateway (placeholder)
  - Web UI (placeholder)
- Environment configuration with .env.example
- Comprehensive documentation:
  - README.md with quick start guide
  - DEPLOYMENT.md with deployment instructions
  - CONTRIBUTING.md with contribution guidelines
- Utility scripts:
  - setup.sh for initial deployment
  - backup.sh for database backups
  - health-check.sh for service monitoring
- Makefile for common operations
- Sample documentation file

### Infrastructure
- PostgreSQL 16 with pgvector extension
- HNSW vector index configuration
- Database triggers for automatic timestamp updates
- Conversation expiration mechanism
- Connection pooling setup

### Configuration
- Environment variable management
- GPU acceleration support configuration
- Rate limiting configuration
- Security settings (JWT, passwords)
- Model configuration (BGE-M3, Mistral-7B)

## [0.1.0] - 2024-01-XX

### Initial Release
- Project structure established
- Infrastructure foundation complete
- Ready for feature implementation

---

## Version History

- **0.1.0**: Initial infrastructure setup
- **Unreleased**: Work in progress
