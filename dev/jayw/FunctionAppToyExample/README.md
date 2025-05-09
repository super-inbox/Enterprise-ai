# Curify.BackgroundJobs – Toy Example (Azure Function App)

This is a minimal Azure Function App using Python that listens to a queue called `translatequeue` and processes incoming video translation jobs.

---

## ✅ Prerequisites

### 1. Install Required Tools

- **Python 3.9+** (Recommended: use a virtual environment)
- **Azure Functions Core Tools**
  ```bash
  npm install -g azure-functions-core-tools@4 --unsafe-perm true
  ```

- **Azurite (local Azure storage emulator)**
  ```bash
  npm install -g azurite
  ```

- **Azure Storage Explorer**  
  [Download here](https://azure.microsoft.com/en-us/products/storage/storage-explorer)

---

## 📁 Project Structure (Minimal)

```
ToyExample/
├── host.json
├── requirements.txt
├── TranslateQueueFunc/
│   ├── __init__.py          # Main function logic
│   └── function.json        # Queue trigger definition
```

---

## 🛠 Setup & Run Locally

### 1. Clone the Repo and Set Up a Virtual Environment
```bash
git clone <your-repo-url>
cd ToyExample
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

### 2. Start Azurite (in silent/background mode)

```bash
azurite --silent --location ./azurite --debug ./azurite/debug.log &
```

> This creates queues, blobs, and tables at `./azurite`. You can change this location if needed.

---

### 3. Start the Function App

```bash
func start
```

You should see output like:

```
Functions:

    TranslateQueueFunc: queueTrigger
```

---

## 💬 Testing Locally with Storage Explorer

### 1. Open **Azure Storage Explorer**
- Connect to **"Local Emulator"**
- Navigate to **Queues**
- Right-click → **Create Queue** → Name it `translatequeue`

### 2. Add a Test Message
Example JSON:
```json
{
  "SourceId": "video123",
  "FamilyId": "family456",
  "TargetId": "video789",
  "FileName": "demo.mp4",
  "SourceFilePath": "source/demo.mp4",
  "SourceLanguage": "en",
  "TargetLanguage": "fr",
  "IsVoiceConvert": false
}
```

### 3. Check Logs in Terminal
If your function is wired correctly, it will auto-trigger and log the message contents.

---

## 🧪 Troubleshooting

- **Queue not found?** Make sure `translatequeue` exists in your Azurite setup.
- **Function not triggered?** Confirm that the queue name in `function.json` matches the actual queue.
- **Storage connection error?** Ensure you're using the emulator connection string:
  ```
  UseDevelopmentStorage=true
  ```

---

## 🔗 Useful Commands

```bash
# Rebuild virtual environment
rm -rf .venv
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Clean Azurite local storage
rm -rf ./azurite
```

---

## 🧠 References

- [Azure Functions Python Developer Guide](https://learn.microsoft.com/en-us/azure/azure-functions/functions-reference-python)
- [Azurite Docs](https://learn.microsoft.com/en-us/azure/storage/common/storage-use-azurite)
- [Storage Explorer](https://azure.microsoft.com/en-us/products/storage/storage-explorer)