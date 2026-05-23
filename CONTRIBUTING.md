# Contributing to Image Style Transfer

Thank you for your interest in improving this project! We welcome all contributions, bug reports, and suggestions.

## Setup Instructions

To set up a local development environment:

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/mlibriz/image-style-transfer.git
   cd image-style-transfer
   ```

2. **Create a Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **macOS/Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Package & Dev Dependencies**:
   ```bash
   pip install -e .[dev]
   ```

---

## Running Tests

We use `pytest` for unit testing. To run the tests, execute:
```bash
pytest
```

---

## Code Guidelines
- Follow standard Python styling (PEP 8).
- Use type annotations for any new functions.
- Run tests before submitting a Pull Request.

## Submitting Pull Requests
1. Fork the repository.
2. Create a new branch (`git checkout -b feature/my-new-feature`).
3. Commit your changes.
4. Push to your branch (`git push origin feature/my-new-feature`).
5. Open a Pull Request on GitHub.
