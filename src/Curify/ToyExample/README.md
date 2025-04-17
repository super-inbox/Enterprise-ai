# Curify.BackgroundJobs – Local Azure Function Development & Testing

This function app handles background video translation processing, using **Azure Queue Storage** and **Blob Storage**. This guide walks you through setting it up and testing it **locally** with **Azurite**, **Azure Storage Explorer**, and **Visual Studio Code**.

---

## 🧩 Prerequisites

1. **Python 3.9+** with `pip`
2. **Azure Functions Core Tools**  
   [Install Guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-run-local)
3. **Node.js** (for Azurite)
4. **VS Code** with:
   - Azure Functions extension
   - Azurite extension
5. **Azure Storage Explorer**  
   [Download here](https://azure.microsoft.com/en-us/products/storage/storage-explorer)

---

## ⚙️ Setup Instructions

### ✅ 1. Clone the Repository

```bash
git clone https://github.com/your-org/Curify.BackgroundJobs.git
cd Curify.BackgroundJobs
```

---

### ✅ 2. Install Python Dependencies

```bash
python3 -m venv env
source env/bin/activate  # or .\env\Scripts\activate on Windows
pip install -r requirements.txt
```

---

### ✅ 3. Start Azurite (Local Storage Emulator)

Option 1 – via VS Code:
- Open the Azurite panel.
- Click **Start Blob**, **Queue**, and **Table** services.

Option 2 – via terminal:
```bash
npx azurite
```

---

### ✅ 4. Create Local Settings File

Create a file called `local.settings.json` in the root:

```json
{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "FUNCTIONS_WORKER_RUNTIME": "python"
  }
}
```

---

### ✅ 5. Start the Function App Locally

```bash
func start
```

You should see:

```
Found the following functions:
    TranslateQueueFunc: queueTrigger
```

---

## 🚀 Testing Locally with Azure Storage Explorer

### ✅ 1. Open Azure Storage Explorer

- In the left sidebar, go to:
  `(Local and Attached)` → `Storage Accounts` → `(Emulator - Default Ports)` → `Queues`

### ✅ 2. Create the Queue

- Right-click on **Queues** → **Create Queue** → Name it:
  ```
  translatequeue
  ```

### ✅ 3. Add a Test Message

Right-click on `translatequeue` → **Add Message** → Paste:

```json
{
  "SourceId": "src001",
  "TargetLanguage": "fr",
  "IsVoiceConvert": true,
  "FamilyId": "familyX",
  "SourceFilePath": "demo.mp4",
  "TargetId": "tgt001",
  "FileName": "demo.mp4"
}
```

Click OK.

You should now see logs in your terminal that the function was triggered and processed the message.

---

## 📁 Folder Structure

```
Curify.BackgroundJobs/
│
├── TranslateQueueFunc/
│   └── __init__.py               # The Azure Function code
│
├── blob_utils/                   # Helpers to interact with blob storage
├── core/                         # Translation logic
├── entities/                     # DB connection and models
│
├── requirements.txt
├── host.json
├── local.settings.json
```

---

## ✅ Tips

- Make sure your **queue name in code** matches the name in Storage Explorer.
- Logs show up in terminal where `func start` is running.
- You can deploy this to Azure later using:
  ```bash
  func azure functionapp publish <function-app-name>
  ```

---

## 💬 Need Help?

Ping the team on Discord or create an issue in the repo.