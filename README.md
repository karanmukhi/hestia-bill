# Hestia

Home energy tariff modelling and comparison library. Simulates consumption and generation profiles for households with distributed energy resources (solar, storage) and compares costs across energy tariffs.

## Installation

### Prerequisites

- Python 3.11+
- Git

### Steps

```bash
git clone <repo-url>
cd hestia
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e .
```

For development (includes pytest):

```bash
pip install -e ".[dev]"
```

### Verify

```python
import hestia
```

## Running Tests

```bash
pytest
```
