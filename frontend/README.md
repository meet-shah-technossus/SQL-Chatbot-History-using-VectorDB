# React Frontend - Intent Detection UI

## Overview
Modern React application with TypeScript and Vite for intent validation.

## Features

✨ **Real-time Health Monitoring**
- Shows status of .NET API and Python ML service
- Displays vector store statistics

🎨 **Modern UI**
- Gradient glassmorphism design
- Dark theme optimized
- Fully responsive

🧪 **Interactive Testing**
- Live question validation
- Example questions (click to try)
- Color-coded results (valid/invalid/ambiguous)

📊 **Detailed Results**
- Intent classification
- Confidence level
- Reasoning explanation
- Retrieved semantic sources

## Running

```bash
cd frontend
npm run dev
```

Opens on: **http://localhost:3000**

## Building for Production

```bash
npm run build
```

Output in `dist/` folder.

## Project Structure

```
frontend/
├── src/
│   ├── App.tsx          # Main component
│   ├── App.css          # Styling
│   ├── api.ts           # API client (Axios)
│   ├── types.ts         # TypeScript interfaces
│   └── main.tsx         # Entry point
├── index.html
├── vite.config.ts       # Vite configuration
└── package.json
```

## API Integration

Configured to communicate with .NET API:
- Base URL: `http://localhost:5000`
- Endpoints: `/api/health`, `/api/validate`, `/api/stats`

## Environment Variables

Create `.env` (optional):
```
VITE_API_URL=http://localhost:5000
```

## Technologies

- React 18.2
- TypeScript 5.2
- Vite 5.0
- Axios 1.6
