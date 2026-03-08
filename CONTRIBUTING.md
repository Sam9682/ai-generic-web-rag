# Contributing Guide

Thank you for your interest in contributing to the Generic RAG Web Application!

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone <your-fork-url>`
3. Create a feature branch: `git checkout -b feature/your-feature`
4. Make your changes
5. Test your changes
6. Submit a pull request

## Development Setup

### Prerequisites

- Docker 24.0+
- Docker Compose 2.20+
- Python 3.11+ (for local development)
- Node.js 20+ (for web UI development)

### Local Development

1. Copy environment file:
   ```bash
   cp .env.example .env
   ```

2. Start services:
   ```bash
   docker-compose up -d
   ```

3. For development with hot reload:
   ```bash
   cp docker-compose.override.yml.example docker-compose.override.yml
   docker-compose up -d
   ```

## Project Structure

```
.
├── docker-compose.yml          # Service orchestration
├── database/
│   └── init.sql               # Database schema
├── services/
│   ├── shared/                # Common utilities
│   │   ├── models.py         # Data models
│   │   ├── config.py         # Configuration
│   │   └── database.py       # Database utilities
│   ├── embedding/             # Embedding service
│   ├── llm/                   # LLM service
│   ├── ingestion/             # Document ingestion
│   ├── api/                   # API gateway
│   └── web/                   # Web UI
├── docs/                      # Documentation files
└── scripts/                   # Utility scripts
```

## Coding Standards

### Python

- Follow PEP 8 style guide
- Use type hints
- Write docstrings for all functions/classes
- Maximum line length: 100 characters

Example:
```python
def process_query(query: str, top_k: int = 5) -> QueryResponse:
    """
    Process user query through RAG pipeline.
    
    Args:
        query: User's question
        top_k: Number of relevant chunks to retrieve
        
    Returns:
        QueryResponse with answer and sources
    """
    pass
```

### TypeScript/React

- Use TypeScript for type safety
- Follow React best practices
- Use functional components with hooks
- Write meaningful component names

Example:
```typescript
interface MessageProps {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
}

const Message: React.FC<MessageProps> = ({ role, content, timestamp }) => {
  return (
    <div className={`message ${role}`}>
      {content}
    </div>
  );
};
```

## Testing

### Unit Tests

Write unit tests for all new functionality:

```python
# test_preprocessor.py
def test_chunk_text():
    content = "This is a test document."
    chunks = chunk_text(content, chunk_size=10, overlap=2)
    assert len(chunks) > 0
    assert all(len(chunk) > 0 for chunk in chunks)
```

### Integration Tests

Test end-to-end workflows:

```python
def test_ingestion_pipeline():
    # Create test document
    doc_path = Path("test.md")
    doc_path.write_text("# Test\nContent")
    
    # Trigger ingestion
    job = ingest_document(doc_path)
    
    # Verify results
    assert job.status == 'completed'
    assert job.chunks_created > 0
```

## Pull Request Process

1. **Update documentation**: Ensure README and other docs reflect your changes

2. **Add tests**: Include unit and integration tests for new features

3. **Run tests**: Verify all tests pass
   ```bash
   pytest services/
   ```

4. **Check code style**:
   ```bash
   black services/
   flake8 services/
   ```

5. **Update CHANGELOG**: Add entry describing your changes

6. **Create PR**: 
   - Use descriptive title
   - Reference related issues
   - Describe changes and motivation
   - Include screenshots for UI changes

## Commit Messages

Follow conventional commits format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

Examples:
```
feat(api): add conversation history endpoint

fix(ingestion): handle empty markdown files

docs(readme): update installation instructions
```

## Code Review

All submissions require review. We use GitHub pull requests for this purpose.

Reviewers will check:
- Code quality and style
- Test coverage
- Documentation updates
- Performance implications
- Security considerations

## Feature Requests

To request a feature:

1. Check existing issues for duplicates
2. Create new issue with "Feature Request" template
3. Describe the feature and use case
4. Discuss implementation approach

## Bug Reports

To report a bug:

1. Check existing issues for duplicates
2. Create new issue with "Bug Report" template
3. Include:
   - Steps to reproduce
   - Expected behavior
   - Actual behavior
   - Environment details
   - Logs/screenshots

## Development Guidelines

### Adding a New Service

1. Create service directory: `services/new-service/`
2. Add Dockerfile and requirements.txt
3. Implement service logic
4. Add to docker-compose.yml
5. Update documentation
6. Add tests

### Modifying Database Schema

1. Update `database/init.sql`
2. Create migration script if needed
3. Test with fresh database
4. Document schema changes
5. Update data models in `services/shared/models.py`

### Adding New Dependencies

1. Add to appropriate requirements.txt
2. Document why dependency is needed
3. Check for security vulnerabilities
4. Verify license compatibility
5. Update Dockerfile if needed

## Performance Considerations

- Profile code for bottlenecks
- Optimize database queries
- Use caching where appropriate
- Consider memory usage
- Test with realistic data volumes

## Security Considerations

- Validate all user inputs
- Use parameterized queries
- Avoid exposing sensitive information
- Follow principle of least privilege
- Keep dependencies updated

## Documentation

Update documentation for:
- New features
- API changes
- Configuration options
- Deployment procedures
- Troubleshooting steps

## Questions?

- Open an issue for questions
- Join our community chat
- Check existing documentation
- Review closed issues/PRs

## License

By contributing, you agree that your contributions will be licensed under the same license as the project.
