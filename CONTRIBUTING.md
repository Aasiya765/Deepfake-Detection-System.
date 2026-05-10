# 🤝 Contributing to Deepfake Detection System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

---

## 📋 Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [Development Workflow](#development-workflow)
4. [Commit Guidelines](#commit-guidelines)
5. [Pull Request Process](#pull-request-process)
6. [Reporting Issues](#reporting-issues)
7. [Style Guide](#style-guide)

---

## Code of Conduct

This project adheres to the Contributor Covenant Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to your-email@example.com.

### Our Pledge

We are committed to providing a welcoming and inspiring community for all. We pledge to:

- Be respectful and inclusive
- Welcome people of all backgrounds and experience levels
- Create a harassment-free environment
- Be open to feedback and criticism

---

## Getting Started

### 1. Fork the Repository

```bash
# Click "Fork" on GitHub
git clone https://github.com/YOUR-USERNAME/deepfake-detection.git
cd deepfake-detection
git remote add upstream https://github.com/aasiya-deepfake-detection.git
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

### 3. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
```

---

## Development Workflow

### Before Making Changes

```bash
# Update your fork with latest upstream changes
git fetch upstream
git rebase upstream/main
```

### Make Your Changes

1. **Create a feature branch** with a descriptive name
2. **Make focused commits** with clear messages
3. **Test your changes** thoroughly
4. **Follow the style guide** (see below)

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_inference.py -v

# With coverage report
pytest tests/ --cov=inference --cov=models --cov-report=html
```

### Format & Lint Code

```bash
# Format with black
black inference/ models/ app/ tests/

# Check with flake8
flake8 inference/ models/ app/ tests/ --max-line-length=100

# Type checking
mypy inference/ models/
```

---

## Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Code style (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvement
- `test`: Adding or updating tests
- `ci`: CI/CD configuration
- `chore`: Maintenance

### Examples

```bash
git commit -m "feat(inference): add batch processing capability"
git commit -m "fix(model): correct LSTM output dimension handling"
git commit -m "docs(readme): update installation instructions"
git commit -m "test(detector): add face extraction unit tests"
```

### Commit Best Practices

- Make atomic commits (one logical change per commit)
- Write descriptive commit messages
- Reference issues in commit messages: `Fixes #123`
- Keep commits small and focused

---

## Pull Request Process

### Before Submitting

1. **Update your branch** with latest upstream changes
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run tests locally**
   ```bash
   pytest tests/ -v
   black --check inference/
   flake8 inference/
   ```

3. **Write/update tests** for your changes

### Submitting a PR

1. Push your branch to your fork
   ```bash
   git push origin feature/your-feature-name
   ```

2. Open a Pull Request on GitHub

3. Fill in the PR template with:
   - **Description**: What changes does this PR make?
   - **Type of change**: feat, fix, docs, etc.
   - **Related issues**: Fixes #123
   - **Testing**: How was this tested?
   - **Checklist**: Review the provided checklist

### PR Title Format

Follow the same convention as commits:
```
feat(inference): add batch processing capability
fix(model): correct LSTM output dimension
docs(readme): update installation guide
```

### PR Description Template

```markdown
## Description
Brief description of the changes

## Type of Change
- [ ] New feature
- [ ] Bug fix
- [ ] Documentation update
- [ ] Code refactoring

## Related Issues
Fixes #123

## Testing
How was this tested?

## Checklist
- [ ] Tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] No new warnings generated
```

### Review Process

- **At least one review** required before merging
- Maintainers may suggest changes
- Address feedback promptly
- Rebasing may be requested before merge
- Squashing commits may be requested

---

## Reporting Issues

### Bug Reports

Please include:

```markdown
### Description
Clear description of the bug

### To Reproduce
Steps to reproduce the behavior:
1. ...
2. ...
3. ...

### Expected Behavior
What should happen

### Actual Behavior
What actually happened

### Environment
- OS: [e.g., Ubuntu 20.04, macOS 12, Windows 11]
- Python: [e.g., 3.10.5]
- GPU: [e.g., NVIDIA RTX 3090, CPU only]
- CUDA: [if applicable]

### Additional Context
Any other relevant information
```

### Feature Requests

```markdown
### Description
Clear description of the requested feature

### Motivation
Why do you need this feature?

### Proposed Solution
How should it work?

### Alternative Solutions
Other approaches you've considered
```

---

## Style Guide

### Python Code Style

We follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) with these additions:

#### Naming Conventions

```python
# Classes: PascalCase
class DeepfakeDetector:
    pass

# Functions/methods: snake_case
def detect_video(video_path):
    pass

# Constants: UPPER_SNAKE_CASE
MAX_FRAMES = 30
NUM_CLASSES = 2

# Private methods: _leading_underscore
def _internal_method(self):
    pass
```

#### Line Length

- Maximum **100 characters** per line
- Use line breaks for long function arguments

```python
# ✅ Good
result = detector.detect_video(
    video_path="input.mp4",
    num_frames=30,
    return_frames=True
)

# ❌ Bad
result = detector.detect_video(video_path="input.mp4", num_frames=30, return_frames=True)
```

#### Imports

```python
# ✅ Good: Organized imports
import torch
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional

from models.architecture import DeepfakeDetector
from inference.detector import Detector

# ❌ Bad: Random order
from inference.detector import Detector
import numpy as np
import torch
from models.architecture import DeepfakeDetector
from pathlib import Path
```

#### Docstrings

Use Google-style docstrings:

```python
def detect_video(video_path: str, num_frames: int = 30) -> Dict:
    """
    Detect deepfakes in a video file.
    
    Args:
        video_path: Path to the video file
        num_frames: Number of frames to analyze (default: 30)
        
    Returns:
        Dictionary containing:
            - label: 'REAL' or 'FAKE'
            - confidence: Detection confidence [0, 1]
            - per_frame_scores: List of per-frame predictions
            
    Raises:
        FileNotFoundError: If video file doesn't exist
        ValueError: If no faces detected in video
        
    Example:
        >>> detector = DeepfakeDetector("model.pth")
        >>> result = detector.detect_video("sample.mp4")
        >>> print(result['label'])
        'FAKE'
    """
    pass
```

#### Type Hints

Always use type hints:

```python
# ✅ Good
def process_frames(frames: List[np.ndarray], batch_size: int = 32) -> torch.Tensor:
    pass

# ❌ Bad
def process_frames(frames, batch_size=32):
    pass
```

### Documentation Style

- Use **Markdown** for all documentation
- Include code examples with syntax highlighting
- Keep lines under 100 characters
- Use clear, concise language
- Add comments for complex logic

```python
# Good comment: explains WHY, not WHAT
# Use MTCNN instead of RetinaFace for faster inference
detector = MTCNN(device='cuda')

# Bad comment: explains obvious WHAT
# Initialize MTCNN
detector = MTCNN(device='cuda')
```

---

## Review Criteria

PRs will be evaluated on:

- **Code Quality**: Follows style guide, clear, maintainable
- **Tests**: Comprehensive test coverage
- **Documentation**: Updated docs, docstrings, examples
- **Performance**: No significant regression
- **Security**: No security vulnerabilities
- **Compatibility**: Works with supported Python versions

---

## Recognition

Contributors will be recognized in:

- CONTRIBUTORS.md file
- GitHub contributors page
- Project release notes (for major contributions)

---

## Questions?

- 📧 Email: your-email@example.com
- 💬 GitHub Discussions: [Link]
- 🐛 GitHub Issues: [Link]

---

**Thank you for contributing!** 🙏

Your contributions make this project better for everyone.
