# Contributing to Deepfake Detection System

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing to this project.

## 📋 Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

---

## 🤝 Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please:

- Use welcoming and inclusive language
- Be respectful of differing opinions and experiences
- Accept constructive criticism gracefully
- Focus on the best interests of the community
- Show empathy towards other community members

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Git
- GitHub account
- Basic knowledge of ML/DL concepts

### Fork & Clone

```bash
# 1. Fork the repository on GitHub
#    Visit https://github.com/yourusername/deepfake-detection/fork

# 2. Clone your fork
git clone https://github.com/YOUR_USERNAME/deepfake-detection.git
cd deepfake-detection

# 3. Add upstream remote
git remote add upstream https://github.com/yourusername/deepfake-detection.git

# 4. Verify remotes
git remote -v
# Should show:
# origin    https://github.com/YOUR_USERNAME/deepfake-detection.git (fetch)
# origin    https://github.com/YOUR_USERNAME/deepfake-detection.git (push)
# upstream  https://github.com/yourusername/deepfake-detection.git (fetch)
# upstream  https://github.com/yourusername/deepfake-detection.git (push)
```

---

## 💻 Development Setup

### 1. Create Virtual Environment

```bash
# Using conda (recommended)
conda create -n deepfake-dev python=3.10
conda activate deepfake-dev

# Or using venv
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Install project with dev dependencies
pip install -e ".[dev]"

# Or install requirements manually
pip install -r requirements.txt
pip install pytest pytest-cov black flake8 isort mypy
```

### 3. Pre-commit Hooks (Optional but Recommended)

```bash
pip install pre-commit
pre-commit install
```

---

## ✏️ Making Changes

### 1. Create Feature Branch

```bash
# Update main branch
git fetch upstream
git checkout main
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
# or
git checkout -b bugfix/issue-description
# or
git checkout -b docs/documentation-update
```

### Branch Naming Convention

- **Features**: `feature/short-description`
- **Bug Fixes**: `bugfix/issue-id-description`
- **Documentation**: `docs/what-you-are-documenting`
- **Refactoring**: `refactor/component-name`
- **Performance**: `perf/optimization-description`

### 2. Make Your Changes

Keep changes focused and atomic. Each commit should represent one logical change.

---

## 📐 Coding Standards

### Python Style Guide

We follow **PEP 8** with these tools:

```bash
# Format code with Black
black src/ app/ tests/

# Sort imports with isort
isort src/ app/ tests/

# Check code quality
flake8 src/ app/ tests/

# Type checking
mypy src/ app/ tests/
```

### Code Style Examples

#### Functions & Classes

```python
# Good ✅
def detect_deepfake(video_path: str, return_heatmap: bool = False) -> Dict[str, Any]:
    """
    Detect deepfake in video.
    
    Args:
        video_path: Path to video file
        return_heatmap: Whether to return Grad-CAM heatmap
        
    Returns:
        Dictionary with prediction, confidence, and optional heatmap
    """
    pass


class DeepfakeDetector:
    """Main detector class for deepfake identification."""
    
    def __init__(self, model_path: str, device: str = "cuda"):
        """Initialize detector with model checkpoint."""
        pass
```

#### Type Hints

```python
# Use type hints for clarity
from typing import Dict, List, Tuple, Optional, Any

def preprocess_video(
    video_path: str,
    target_size: Tuple[int, int] = (224, 224),
    num_frames: int = 30
) -> List[np.ndarray]:
    """Extract and preprocess frames from video."""
    pass
```

#### Docstrings

Use Google-style docstrings:

```python
def train_model(
    config_path: str,
    num_epochs: int = 50,
    checkpoint_dir: Optional[str] = None
) -> Tuple[float, float]:
    """
    Train CNN+LSTM deepfake detector.
    
    Args:
        config_path: Path to training configuration file
        num_epochs: Number of training epochs
        checkpoint_dir: Directory to save model checkpoints
        
    Returns:
        Tuple of (final_accuracy, final_loss)
        
    Raises:
        FileNotFoundError: If config file doesn't exist
        ValueError: If config is invalid
        
    Examples:
        >>> accuracy, loss = train_model('configs/training.yaml', num_epochs=50)
        >>> print(f"Final accuracy: {accuracy:.2%}")
    """
    pass
```

---

## 🧪 Testing

### Write Tests

Create test files in the `tests/` directory following naming: `test_*.py`

```python
# tests/test_models.py
import pytest
from src.models import DeepfakeDetector

class TestDeepfakeDetector:
    
    @pytest.fixture
    def detector(self):
        """Fixture for detector instance."""
        return DeepfakeDetector(model_path='checkpoints/test_model.pth')
    
    def test_initialization(self, detector):
        """Test detector initialization."""
        assert detector is not None
        assert detector.model is not None
    
    def test_predict_shape(self, detector):
        """Test prediction output shape."""
        dummy_input = torch.randn(1, 3, 224, 224)
        output = detector(dummy_input)
        assert output.shape == (1, 2)  # [batch_size, num_classes]
```

### Run Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_models.py

# Run specific test
pytest tests/test_models.py::TestDeepfakeDetector::test_initialization -v

# Run with verbose output
pytest -v

# Stop on first failure
pytest -x
```

### Coverage Report

```bash
pytest --cov=src --cov-report=html tests/
# Open htmlcov/index.html
```

---

## 💬 Commit Guidelines

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: A new feature
- `fix`: A bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, missing semicolons, etc.)
- `refactor`: Code refactoring without feature changes
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Build process, dependencies, tooling

### Examples

```bash
git commit -m "feat(model): add ensemble CNN+LSTM architecture

- Implemented hybrid architecture combining EfficientNet and LSTM
- Achieves 94.2% accuracy on FaceForensics++
- Added Grad-CAM explainability layer"

git commit -m "fix(preprocessing): handle corrupted video frames

- Added frame validation before processing
- Skip frames with detection failures
- Fixes #123"

git commit -m "docs(readme): update installation instructions"

git commit -m "test(models): add CNN+LSTM unit tests"
```

---

## 🔄 Pull Request Process

### Before Submitting PR

1. **Sync with Upstream**
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run Tests**
   ```bash
   pytest --cov=src tests/
   ```

3. **Code Quality Checks**
   ```bash
   black src/ app/ tests/
   isort src/ app/ tests/
   flake8 src/ app/ tests/
   mypy src/ app/ tests/
   ```

4. **Update Documentation**
   - Update README if needed
   - Add docstrings
   - Update CHANGELOG (if exists)

### Submitting PR

1. Push to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```

2. Go to GitHub and create Pull Request

3. **PR Title Format**
   ```
   [Type] Brief description
   
   Examples:
   [Feature] Add ensemble model support
   [Fix] Handle corrupted video frames
   [Docs] Update deployment guide
   ```

4. **PR Description Template**
   ```markdown
   ## Description
   Brief description of changes
   
   ## Type of Change
   - [ ] Bug fix
   - [ ] New feature
   - [ ] Breaking change
   - [ ] Documentation update
   
   ## Related Issues
   Closes #123
   
   ## Changes
   - Bullet point 1
   - Bullet point 2
   
   ## Testing
   - [x] Added unit tests
   - [x] Tested locally
   - [x] All tests pass
   
   ## Checklist
   - [x] Code follows style guidelines
   - [x] Documentation updated
   - [x] No new warnings generated
   - [x] Tests added/updated
   ```

### Review Process

- Maintainers will review your PR
- Address feedback constructively
- Push updates to the same branch (no need to create new PR)
- Once approved, it will be merged!

---

## 🐛 Reporting Bugs

### Before Reporting

- Check existing issues (open and closed)
- Try to reproduce with latest code
- Gather system information

### Bug Report Template

```markdown
## Description
Clear description of the bug

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- Python version: 3.10
- PyTorch version: 2.0.0
- OS: Ubuntu 22.04
- GPU: NVIDIA RTX 3090

## Error Logs
```
Paste error traceback here
```

## Screenshots
If applicable
```

---

## 💡 Suggesting Features

### Feature Request Template

```markdown
## Feature Description
Clear description of the feature

## Motivation
Why is this feature needed?

## Proposed Solution
How should it work?

## Alternative Solutions
Other approaches considered

## Additional Context
Any other relevant information
```

---

## 📚 Resources

- [GitHub Flow Guide](https://guides.github.com/introduction/flow/)
- [PEP 8 Style Guide](https://www.python.org/dev/peps/pep-0008/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Semantic Versioning](https://semver.org/)

---

## ❓ Questions?

- Check existing GitHub Issues
- Open a Discussion on GitHub
- Email: aasiya@example.com
- Create an Issue with tag `[question]`

---

## 🙏 Thank You!

Your contributions make this project better. We appreciate your effort!

---

**Happy Contributing! 🚀**
