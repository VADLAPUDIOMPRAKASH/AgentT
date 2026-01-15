# Contributing to AgentT

Thank you for your interest in contributing to AgentT!

## Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/agent-t.git
   cd agent-t
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install in development mode**
   ```bash
   pip install -e ".[dev]"
   playwright install
   ```

4. **Set up Ollama**
   ```bash
   ollama serve
   ollama pull phi3:mini
   ```

## Project Structure

```
src/agent_t/
├── cli/              # Command-line interface
├── core/             # Core orchestration logic
├── llm/              # LLM integration (Ollama)
├── browser/          # Browser automation (Playwright)
├── parsers/          # Test case parsing
├── generators/       # Code generation
├── config/           # Configuration management
└── utils/            # Utility functions
```

## Making Changes

1. **Create a new branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**
   - Follow PEP 8 style guidelines
   - Add docstrings to functions and classes
   - Update tests if needed

3. **Format your code**
   ```bash
   black src/
   ```

4. **Run tests**
   ```bash
   pytest
   ```

5. **Commit your changes**
   ```bash
   git commit -m "Add feature: your feature description"
   ```

6. **Push and create a pull request**
   ```bash
   git push origin feature/your-feature-name
   ```

## Adding New Features

### Adding a new LLM provider

1. Create a new client in `src/agent_t/llm/`
2. Implement the same interface as `OllamaClient`
3. Update configuration to support the new provider

### Adding a new browser action

1. Add the action type to `utils/helpers.py` `ActionType` enum
2. Implement the action handler in `browser/executor.py`
3. Update the code generator in `generators/code_generator.py`

### Adding a new code generator

1. Create a new generator class in `src/agent_t/generators/`
2. Implement the `generate_from_actions` method
3. Update the core agent to support the new generator

## Code Style

- Use Black for code formatting
- Follow PEP 8 guidelines
- Write descriptive docstrings
- Keep functions focused and small
- Use type hints where appropriate

## Testing

- Write tests for new features
- Ensure all tests pass before submitting PR
- Aim for good test coverage

## Documentation

- Update README.md if adding new features
- Add docstrings to new functions/classes
- Update examples if needed

## Questions?

Feel free to open an issue for any questions or discussions!
