# TableSage Frontend

React + TypeScript + TailwindCSS frontend for TableSage.

## Installation

```bash
npm install
```

## Development

```bash
npm run dev
```

Frontend will run on: http://localhost:5173

## Build

```bash
npm run build
```

## Project Structure

```
src/
├── components/      # Reusable UI components
├── pages/          # Page components
├── services/       # API integration
├── types/          # TypeScript types
├── config.ts       # Configuration
├── App.tsx         # Main app component
└── main.tsx        # Entry point
```

## Environment Variables

Create a `.env` file:

```
VITE_API_URL=http://localhost:8000
```
