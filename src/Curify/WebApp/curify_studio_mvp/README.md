
# Curify Studio MVP

This is a simple MVP frontend for Curify Studio, showcasing the workflow for video localization.

## 📄 Pages

- **LandingPage**: Hero section with CTAs: "Book a demo", "Try it free", "Login".
- **LoginPage**: Gmail login with account info pulled from backend.
- **Dashboard**: User dashboard showing current balance, monthly free credits, and projects.
- **TranslationJobPage**: Upload videos, specify language, project name (optional), and view credit consumption.
- **TranslationDetailsPage**: Preview original/translated videos, editable translation table with timestamps.
- **PaymentPage**: Purchase credits (Stripe integration placeholder).

## 🚀 How to Run Locally

Make sure you have Node.js (v18+) and npm installed.

```bash
git clone <this-repo-url>
cd curify_studio_mvp
npm install
npm run dev
```

Then open [http://localhost:3000](http://localhost:3000) in your browser.

## ⚙️ Project Setup Guide

### 1. Initialize a new Next.js project:

```bash
npx create-next-app@latest curify_studio_mvp
cd curify_studio_mvp
```

### 2. Install Tailwind CSS

```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

### 3. Configure Tailwind

Edit `tailwind.config.js`:

```js
content: [
  "./pages/**/*.{js,ts,jsx,tsx}",
  "./components/**/*.{js,ts,jsx,tsx}",
]
```

Edit `./styles/globals.css` to include:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

### 4. Install shadcn/ui

```bash
npx shadcn-ui@latest init
```

Follow CLI instructions and customize theme if needed.

## 📦 Notes

- Login and payments require backend integration.
- Video preview and subtitle editing are mocked.
- You can add Firebase/GCP/AWS backend or Supabase for auth and DB.

## 🧪 Testing Tips

- Use sample `.mp4` files under 20MB for uploads.
- Mock stripe responses with test keys.
- Ensure CORS headers are set for cloud APIs.

---

Curify Studio © 2025
