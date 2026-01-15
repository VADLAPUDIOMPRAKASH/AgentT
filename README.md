# AI Test Automation Agent (AgentT)

An intelligent agent that converts manual test cases into executable Playwright automation code using AI (Ollama LLM).

## ✨ Features

- 🤖 **AI-Powered**: Uses Ollama LLM to interpret natural language test cases
- 🌐 **Multi-Browser**: Supports Chromium, Firefox, and WebKit
- 🎯 **Smart Execution**: Executes test cases in real browsers and records actions
- 💻 **Code Generation**: Automatically generates clean, executable Playwright Python code
- 📸 **Screenshots**: Captures screenshots during test execution
- 🎨 **Rich CLI**: Beautiful command-line interface with progress indicators
- 📦 **Professional Structure**: Scalable package organization following Python best practices

## 📁 Project Structure

```
AgentT/
├── src/agent_t/          # Main package
│   ├── cli/              # CLI interface
│   ├── core/             # Core orchestration
│   ├── llm/              # LLM integration
│   ├── browser/          # Browser automation
│   ├── parsers/          # Test case parsing
│   ├── generators/       # Code generation
│   ├── config/           # Configuration
│   └── utils/            # Utilities
├── tests/                # Test suite
├── examples/             # Example scripts
├── output/               # Generated outputs
│   ├── generated_tests/
│   └── screenshots/
└── pyproject.toml        # Package configuration
```

## 🚀 Installation

### 1. Install the package

```bash
# Install in development mode
pip install -e .

# Or install from requirements
pip install -r requirements.txt
```

### 2. Install Playwright browsers

```bash
playwright install
```

### 3. Install and start Ollama

- Download from: https://ollama.ai
- Start Ollama:
  ```bash
  ollama serve
  ```
- Pull a model:
  ```bash
  ollama pull phi3:mini
  ```

## 💡 Usage

### Command Line Interface

**Basic usage:**
```bash
agent-t --test-case "Go to google.com, search for playwright, and click the first result"
```

**Alternative (module execution):**
```bash
python -m agent_t --test-case "Go to example.com and take a screenshot"
```

**From file:**
```bash
agent-t --test-file sample_test_case.txt
```

**Interactive mode:**
```bash
agent-t
# Then enter your test case
```

### CLI Options

- `--browser, -b` - Browser selection (chromium/firefox/webkit) - default: chromium
- `--headless, -h` - Run in headless mode
- `--test-case, -t` - Test case in natural language
- `--test-file, -f` - Path to file containing test case
- `--test-name, -n` - Name for generated test function - default: test_automated
- `--no-llm` - Disable LLM and use template-based generation

### Programmatic Usage

```python
import asyncio
from agent_t.core.agent import TestAutomationAgent

async def main():
    agent = TestAutomationAgent(browser_type="chromium", headless=False)
    
    code_file = await agent.run(
        test_case="Navigate to example.com and verify the title",
        test_name="test_example",
        use_llm=True
    )
    
    print(f"Generated code: {code_file}")

asyncio.run(main())
```

## 📝 Test Case Format

Write test cases in natural language:

**Structured format:**
```
1. Navigate to https://example.com
2. Click on "More information" link
3. Verify page title contains "Example"
4. Take a screenshot
```

**Casual format:**
```
Go to google.com, search for "playwright python", click the first result
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file (see `.env.example`):

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=phi3:mini
DEFAULT_BROWSER=chromium
HEADLESS_MODE=false
BROWSER_TIMEOUT=30000
OUTPUT_DIR=output
LOG_LEVEL=INFO
```

### Configuration Module

Edit `src/agent_t/config/settings.py` for advanced configuration.

## 📤 Output

The agent generates:

- **Generated Code**: `output/generated_tests/test_<name>.py` - Executable Playwright code
- **Screenshots**: `output/screenshots/` - Screenshots taken during execution
- **Action Logs**: `output/action_log_<timestamp>.json` - Detailed execution log

## 🧪 Testing

Run tests with pytest:

```bash
pytest
```

## 🏗️ Development

### Install development dependencies

```bash
pip install -e ".[dev]"
```

### Code formatting

```bash
black src/
```

### Run linting

```bash
flake8 src/
```

## 🔌 Extensibility

The modular architecture makes it easy to extend:

- **Add new LLM providers**: Implement in `src/agent_t/llm/`
- **Add new browsers**: Extend `src/agent_t/browser/executor.py`
- **Add new parsers**: Create in `src/agent_t/parsers/`
- **Add new generators**: Create in `src/agent_t/generators/` (e.g., Selenium, Cypress)

## 🐛 Troubleshooting

**Ollama connection failed:**
- Make sure Ollama is running: `ollama serve`
- Check the URL in `.env` or `config/settings.py`

**Browser not launching:**
- Install Playwright browsers: `playwright install`

**Import errors:**
- Reinstall package: `pip install -e .`

**Actions not executing correctly:**
- Run in non-headless mode to see what's happening
- Check the action logs in `output/` directory

## 📚 Examples

See the `examples/` directory for more usage examples:

- `examples/basic_usage.py` - Basic programmatic usage

## 🤝 Contributing

Contributions are welcome! Please see `CONTRIBUTING.md` for guidelines.

## 📄 License

MIT License

## 🙏 Acknowledgments

- Built with [Playwright](https://playwright.dev/)
- Powered by [Ollama](https://ollama.ai/)
- CLI built with [Click](https://click.palletsprojects.com/) and [Rich](https://rich.readthedocs.io/)
