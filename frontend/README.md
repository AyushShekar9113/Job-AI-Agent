# AI Job Application Assistant - Frontend

Modern, responsive React frontend for the AI Job Application Assistant.

## Features

- 🎨 **Modern UI** with Tailwind CSS
- 🔐 **Secure Authentication** with JWT
- 📱 **Responsive Design** for all devices
- ⚡ **Fast Performance** with Vite
- 🎯 **Job Matching** with visual match scores
- 📊 **Analytics Dashboard** with insights
- 📝 **Application Tracking** with status management

## Tech Stack

- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Icons**: Lucide React
- **Charts**: Chart.js + React-Chartjs-2

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm
- Backend API running on http://localhost:8000

### Installation

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Create environment file** (optional)
   ```bash
   # Create .env file
   VITE_API_URL=http://localhost:8000
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

5. **Open browser**
   - Navigate to http://localhost:5173

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build
- `npm run lint` - Run ESLint

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   └── common/
│   │       └── Navbar.jsx
│   ├── context/
│   │   └── AuthContext.jsx
│   ├── hooks/
│   │   └── useJobs.js
│   ├── pages/
│   │   ├── Login.jsx
│   │   ├── Register.jsx
│   │   ├── Home.jsx
│   │   ├── Jobs.jsx
│   │   ├── Applications.jsx
│   │   ├── Analytics.jsx
│   │   └── Settings.jsx
│   ├── services/
│   │   ├── api.js
│   │   └── auth.js
│   ├── App.jsx
│   ├── main.jsx
│   └── index.css
├── public/
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## Features Overview

### Authentication
- User registration and login
- JWT token management
- Protected routes
- Auto-redirect on auth failure

### Job Discovery
- AI-ranked job listings
- Match score visualization
- Job filtering and search
- Save jobs for later

### Application Management
- Track application status
- Generate AI cover letters
- View application timeline
- Application statistics

### Analytics
- Weekly insights
- Match score trends
- Top matched skills
- AI-generated recommendations

### Settings
- Resume upload (PDF/DOCX)
- Job preferences configuration
- Target roles and locations
- Salary and experience filters

## Customization

### Colors
Edit `tailwind.config.js` to customize the color scheme:

```javascript
theme: {
  extend: {
    colors: {
      primary: { ... },
      secondary: { ... }
    }
  }
}
```

### API Endpoint
Update the API URL in `src/services/api.js` or set `VITE_API_URL` environment variable.

## Production Build

1. **Build the application**
   ```bash
   npm run build
   ```

2. **Preview the build**
   ```bash
   npm run preview
   ```

3. **Deploy**
   - The `dist/` folder contains the production build
   - Deploy to Vercel, Netlify, or any static hosting service

## Troubleshooting

### API Connection Issues
- Ensure backend is running on port 8000
- Check CORS settings in backend
- Verify API URL in environment variables

### Build Errors
- Clear node_modules and reinstall: `rm -rf node_modules && npm install`
- Clear Vite cache: `rm -rf node_modules/.vite`

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## License

MIT License
