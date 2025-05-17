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
├── UpdateTranslationQueueFunc/
│   ├── __init__.py
│   └── function.json
├── orchestrators/
│   ├── __init__.py
│   ├── video_translation_orchestrator.py
│   └── update_translation_orchestrator.py
├── utils/
│   ├── __init__.py
│   ├── blob_utils.py
│   ├── callback_utils.py
│   ├── core_ai_utils.py
│   ├── db_utils.py
│   └── temp_utils.py
├── .vscode/
│   └── settings.json (optional)
├── .funcignore
├── local.settings.json (for dev)
├── config.json
├── NotoSansSC-Regular.ttf
└── function_app.py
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
- [FFmpeg](https://ffmpeg.org/download.html)
- [Demucs](https://github.com/facebookresearch/demucs) CLI tool (`pip install demucs`)

---

## 🧪 Local Setup & Testing

### Step 1: Install System Prerequisites

```bash
# Azure Functions Core Tools (choose one):
npm install -g azure-functions-core-tools@4 --unsafe-perm true
# OR (macOS):
brew tap azure/functions && brew install azure-functions-core-tools@4

# FFmpeg (macOS):
brew install ffmpeg

# Demucs CLI:
pip install demucs
```

### Step 2: Prepare Your Python Environment

```bash
cd Curify.BackgroundJobs
python3.10 -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### Step 3: Configure Local Environment

Ensure the following files exist in the root:
- `local.settings.json` with valid `AzureWebJobsStorage`, `OPENAI_API_KEY`, and `HF_API_KEY`.
- `config.json` with function-specific configuration.
- `NotoSansSC-Regular.ttf`
- `test/sample_video.mp4` for local test.


### Step 4: Run the Function Locally

```bash
func host start
```
Your `translateQueueFunc` will now be listening for messages.
# 📨 Step 5: Trigger the Function with Test Data via a Message Queue

Since your `translateQueueFunc` is a queue-triggered function, you **do not** call it with `curl`. Instead, you **add a message to the Azure Storage Queue** it's configured to monitor.


## Option 1: Using an Azure Storage Account (Cloud-based Queue)

This adds a message to a **cloud-based Azure Storage queue**. Your local function app should already be configured to connect to this queue using the `AzureWebJobsStorage` value in `local.settings.json`.

### 1. Prepare the Message Content

This is the payload your function expects:

```json
{
  "video_path": "/absolute/path/to/sample_video.mp4",
  "target_language": "zh",
  "process_mode": 3,
  "subtitles_enabled": true
}
```

### 2. Send the Message via Azure CLI

Replace `<YOUR_QUEUE_NAME>` and `<YOUR_STORAGE_CONNECTION_STRING>` accordingly:

```bash
az storage message put   --queue-name <YOUR_QUEUE_NAME>   --content '{"video_path": "/absolute/path/to/sample_video.mp4", "target_language": "zh", "process_mode": 3, "subtitles_enabled": true}'   --connection-string "<YOUR_STORAGE_CONNECTION_STRING>"
```

Once submitted, your `func host start` terminal should log the trigger activity.

## Option 2: Using Azurite (Local Storage Emulator)

Azurite lets you simulate Azure Storage queues **locally**, perfect for offline or cost-free testing.

### 1. Install and Run Azurite

Install with npm:

```bash
npm install -g azurite
```

Start Azurite (in another terminal):

```bash
# Windows
azurite --queue --location C:\azurite

# macOS/Linux
azurite --queue --location /tmp/azurite
```

Azurite will expose queue endpoints on `http://127.0.0.1:10001`.

### 2. Configure Azure Function to Use Azurite

In `local.settings.json`, set:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "OPENAI_API_KEY": "YOUR_OPENAI_API_KEY"
  }
}
```

### 3. Prepare the Message Content

Same structure as before:

```json
{
  "video_path": "/absolute/path/to/sample_video.mp4",
  "target_language": "zh",
  "process_mode": 3,
  "subtitles_enabled": true
}
```

### 4. Send the Message to Azurite Queue

```bash
az storage message put   --queue-name <YOUR_QUEUE_NAME_FROM_FUNCTION_JSON>   --content '{"video_path": "/absolute/path/to/sample_video.mp4", "target_language": "zh", "process_mode": 3, "subtitles_enabled": true}'   --connection-string "DefaultEndpointsProtocol=http;AccountName=devstoreaccount1;AccountKey=Eby8vdM02xNOVAyApiAb0D9eT/2/4/Umt/jchGSx/rtqhlzfgELc/Rb+C/Qta8N/o0/EtNfu13CMufXn/4AOA==;QueueEndpoint=http://127.0.0.1:10001/devstoreaccount1;"
```

✅ Once submitted, your local function host will pick it up and trigger the function.

---

## ☁️ Azure Configuration & Deployment

### ✅ 1. Enable Managed Identity

Enable **System-assigned managed identity** for your Function App:

- Go to **Azure Portal** → **Function App** → **Identity**
- Under **System assigned**, toggle **Status** to **On**, then **Save**


### 📦 2. Prepare Storage Queues

Ensure these queues exist in your `videotranslatelatest` storage account:

- `translatequeue`
- `updatetranslatequeue`

To create them via CLI:

```bash
az storage queue create --name translatequeue --account-name <your-storage-account>
az storage queue create --name updatetranslatequeue --account-name <your-storage-account>
```


### 🔐 3. Grant Storage Permissions

Grant your Function App's identity access to the storage account:

- Go to **Storage Account** → **Access control (IAM)**
- Click **Add > Add role assignment**
- Assign the following roles to your Function App’s **managed identity**:
  - **Storage Queue Data Contributor**
  - *(Optional)* **Storage Blob Data Contributor**


### 🚀 4. Deploy the Function App

#### Option A: Deploy with VS Code

1. Open your project in **Visual Studio Code**
2. Click the **Azure icon** in the sidebar
3. Locate your Function App under **Functions**
4. Right-click the app and select **Deploy to Function App**
5. Confirm when prompted

#### Option B: Deploy via Azure CLI

```bash
az login
func azure functionapp publish <YOUR_FUNCTION_APP_NAME> --python --build local
```
#### Option C: Deploy via Azure CLI using Docker
Ensure Docker Desktop (or Docker Engine) is installed and running on your local machine.


```bash
az login
func azure functionapp publish <YOUR_FUNCTION_APP_NAME> --build-native-deps --python --publish-local-settings

```

---

## ✅ Best Practices

- Keep `local.settings.json` and secrets out of Git.
- Consider using Azure Key Vault for sensitive keys in production.
- Use `.funcignore` to exclude unnecessary files.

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
