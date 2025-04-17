# 🚀 Curify.BackgroundJobs

This project contains Azure Function App code for background video translation jobs, including queue-based triggers for long-running tasks such as processing and updating localized video segments.

---

## 📦 Project Structure

```
Curify.BackgroundJobs/
├── host.json
├── requirements.txt
├── TranslateQueueFunc/
│   ├── __init__.py
│   └── function.json
├── .vscode/
│   └── settings.json (optional)
├── .funcignore
└── local.settings.json (for dev)
```

---

## 🛠️ Prerequisites

Before you begin, make sure the following are installed:

- [Python 3.9 or 3.10](https://www.python.org/downloads/)
- [Azure Functions Core Tools v4](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local)
- [Azure CLI](https://learn.microsoft.com/en-us/cli/azure/install-azure-cli)
- [Visual Studio Code](https://code.visualstudio.com/) with:
  - Azure Functions extension
  - Python extension

---

## 🧪 Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-org>/Curify.BackgroundJobs.git
cd Curify.BackgroundJobs
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # or .\venv\Scripts\activate on Windows
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

Make sure `azure-functions` is included in your `requirements.txt`.

---

### 4. Configure local environment variables

Create a file named `local.settings.json` in the root:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "<your_connection_string>",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

You can get `AzureWebJobsStorage` from your Azure Function App in the portal.

---

### 5. Start Function App Locally

```bash
func start
```

You should see output like:

```
Functions:
        TranslateQueueFunc: queueTrigger -> translatequeue
```

To test locally, add a message to the `translatequeue` in your storage emulator or Azure queue.

---

## 🚀 Deploy to Azure

### 1. Login to Azure

```bash
az login
```

### 2. Deploy using VS Code

- Open the project in VS Code.
- Click on the **Azure logo** in the sidebar.
- Find your Function App under **Functions** > Right-click > **Deploy to Function App**.
- Choose your app and confirm when prompted.

### OR use Azure CLI:

```bash
func azure functionapp publish <YourFunctionAppName>
```

---

## ✅ Tips

- Use `.funcignore` to skip deploying virtual environments or build artifacts.
- You can test with real blob and queue messages by linking this with your app’s production queues.
- For large dependencies like Whisper/ffmpeg, consider containerization or build locally into `.python_packages`.

---

## 🧹 Cleaning Up

To reset your environment:

```bash
rm -rf .python_packages venv __pycache__
```

To redeploy:

```bash
func azure functionapp publish <YourFunctionAppName>
```

---

## 🙌 Contributing

We welcome improvements! Submit PRs or open issues.

---

## 📄 License

MIT License © Curify Team