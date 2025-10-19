# Gesture Based Mouse — Virtual Environment

This project contains a Python virtual environment setup.

## Virtual environment (.venv)

A virtual environment has been created at `.venv` in the project root.

### Activate (PowerShell)

To activate the virtual environment in PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

If you get an execution policy error, run PowerShell as Administrator and allow the script, e.g.:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Activate (Command Prompt)

```cmd
\.venv\Scripts\activate.bat
```

### Install dependencies

Dependencies are listed in `requirements.txt`.

To install them after activating the venv (or by pointing to the venv's pip directly):

```powershell
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Note: `requirements.txt` in this repository is currently empty.
