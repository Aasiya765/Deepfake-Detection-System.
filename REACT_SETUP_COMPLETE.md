# 🚀 Complete React Dashboard Setup Guide

## Project Structure

```
deepfake-detector-frontend/
├── public/
│   ├── index.html
│   ├── favicon.ico
│   └── logo.svg
├── src/
│   ├── components/
│   │   ├── Navbar.jsx           # Top navigation bar
│   │   ├── Sidebar.jsx          # Left sidebar navigation
│   │   ├── Footer.jsx           # Footer
│   │   ├── FileUpload.jsx       # File upload component
│   │   ├── ResultCard.jsx       # Result display card
│   │   ├── ProgressBar.jsx      # Upload progress
│   │   ├── LoadingSpinner.jsx   # Loading indicator
│   │   ├── ConfidenceMeter.jsx  # Confidence visualization
│   │   ├── StatCard.jsx         # Stat display card
│   │   └── Modal.jsx            # Modal component
│   ├── pages/
│   │   ├── Dashboard.jsx        # Main dashboard
│   │   ├── Upload.jsx           # File upload page
│   │   ├── History.jsx          # Analysis history
│   │   ├── Analytics.jsx        # Statistics & charts
│   │   ├── Settings.jsx         # Settings page
│   │   └── Documentation.jsx    # Help & docs
│   ├── store/
│   │   ├── appStore.js          # Zustand state management
│   │   └── analysisStore.js     # Analysis data store
│   ├── services/
│   │   ├── api.js               # API client
│   │   └── fileProcessor.js     # File handling
│   ├── hooks/
│   │   ├── useAnalysis.js       # Analysis hook
│   │   ├── useFetch.js          # Data fetching
│   │   └── useLocalStorage.js   # Local storage
│   ├── utils/
│   │   ├── constants.js         # Constants
│   │   ├── validators.js        # Validation functions
│   │   └── formatters.js        # Format utilities
│   ├── App.jsx                  # Main app component
│   ├── index.jsx                # Entry point
│   ├── App.css                  # Global styles
│   └── tailwind.config.js       # Tailwind config
├── package.json
├── tailwind.config.js
├── postcss.config.js
├── .env.example
└── README.md

```

---

## 🛠️ Installation & Setup

### 1. Create React App

```bash
# Create project
npx create-react-app deepfake-detector-frontend
cd deepfake-detector-frontend

# Or use Vite (faster alternative)
npm create vite@latest deepfake-detector-frontend -- --template react
cd deepfake-detector-frontend
```

### 2. Install Dependencies

```bash
npm install

# Install UI & state management
npm install tailwindcss postcss autoprefixer react-router-dom
npm install zustand axios react-hot-toast framer-motion
npm install recharts react-icons lucide-react lodash
npm install date-fns classnames
```

### 3. Setup Tailwind CSS

```bash
npx tailwindcss init -p
```

Update `tailwind.config.js`:

```javascript
module.exports = {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: '#3b82f6',
        success: '#10b981',
        danger: '#ef4444',
        warning: '#f59e0b',
      },
    },
  },
  plugins: [],
  darkMode: 'class',
}
```

### 4. Environment Setup

Create `.env.local`:

```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_API_TIMEOUT=30000
REACT_APP_MAX_FILE_SIZE=500000000
```

---

## 📝 Key Component Files

### Navbar.jsx

```javascript
import React from 'react';
import { Link } from 'react-router-dom';
import { Menu, X, Sun, Moon, Github } from 'lucide-react';
import { useAppStore } from '../store/appStore';

export default function Navbar() {
  const { isDarkMode, toggleDarkMode } = useAppStore();
  const [menuOpen, setMenuOpen] = React.useState(false);

  return (
    <nav className={`${isDarkMode ? 'bg-slate-900 border-slate-800' : 'bg-white border-slate-200'} border-b sticky top-0 z-40`}>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2">
            <div className="w-8 h-8 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-lg">🎬</span>
            </div>
            <span className={`font-bold text-lg ${isDarkMode ? 'text-white' : 'text-slate-900'}`}>
              DeepfakeDetector
            </span>
          </Link>

          {/* Desktop Menu */}
          <div className="hidden md:flex items-center space-x-8">
            <Link to="/" className={`hover:text-blue-500 transition ${isDarkMode ? 'text-gray-300' : 'text-slate-600'}`}>
              Dashboard
            </Link>
            <Link to="/upload" className={`hover:text-blue-500 transition ${isDarkMode ? 'text-gray-300' : 'text-slate-600'}`}>
              Upload
            </Link>
            <Link to="/history" className={`hover:text-blue-500 transition ${isDarkMode ? 'text-gray-300' : 'text-slate-600'}`}>
              History
            </Link>
            <Link to="/analytics" className={`hover:text-blue-500 transition ${isDarkMode ? 'text-gray-300' : 'text-slate-600'}`}>
              Analytics
            </Link>
          </div>

          {/* Right side */}
          <div className="flex items-center space-x-4">
            {/* Dark mode toggle */}
            <button
              onClick={toggleDarkMode}
              className={`p-2 rounded-lg ${isDarkMode ? 'bg-slate-800 text-yellow-400' : 'bg-slate-100 text-slate-900'}`}
            >
              {isDarkMode ? <Sun size={20} /> : <Moon size={20} />}
            </button>

            {/* GitHub link */}
            <a
              href="https://github.com/yourusername/deepfake-detection"
              target="_blank"
              rel="noopener noreferrer"
              className="p-2 rounded-lg hover:bg-slate-200 dark:hover:bg-slate-800"
            >
              <Github size={20} />
            </a>

            {/* Mobile menu */}
            <button
              onClick={() => setMenuOpen(!menuOpen)}
              className="md:hidden p-2"
            >
              {menuOpen ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>

        {/* Mobile menu */}
        {menuOpen && (
          <div className={`md:hidden pb-4 space-y-2 ${isDarkMode ? 'bg-slate-800' : 'bg-slate-50'}`}>
            <Link to="/" className="block px-4 py-2 hover:bg-slate-200 dark:hover:bg-slate-700 rounded">
              Dashboard
            </Link>
            <Link to="/upload" className="block px-4 py-2 hover:bg-slate-200 dark:hover:bg-slate-700 rounded">
              Upload
            </Link>
            <Link to="/history" className="block px-4 py-2 hover:bg-slate-200 dark:hover:bg-slate-700 rounded">
              History
            </Link>
            <Link to="/analytics" className="block px-4 py-2 hover:bg-slate-200 dark:hover:bg-slate-700 rounded">
              Analytics
            </Link>
          </div>
        )}
      </div>
    </nav>
  );
}
```

### Store (Zustand)

```javascript
// src/store/appStore.js
import create from 'zustand';

export const useAppStore = create((set) => ({
  // UI State
  isDarkMode: localStorage.getItem('darkMode') === 'true',
  sidebarOpen: true,

  // Toggle dark mode
  toggleDarkMode: () =>
    set((state) => {
      const newDarkMode = !state.isDarkMode;
      localStorage.setItem('darkMode', newDarkMode);
      return { isDarkMode: newDarkMode };
    }),

  // Toggle sidebar
  toggleSidebar: () =>
    set((state) => ({ sidebarOpen: !state.sidebarOpen })),

  // User data
  user: null,
  setUser: (user) => set({ user }),
}));

// Analysis store
export const useAnalysisStore = create((set) => ({
  analyses: [],
  loading: false,
  error: null,

  // Add analysis
  addAnalysis: (analysis) =>
    set((state) => ({
      analyses: [analysis, ...state.analyses],
    })),

  // Remove analysis
  removeAnalysis: (id) =>
    set((state) => ({
      analyses: state.analyses.filter((a) => a.id !== id),
    })),

  // Set loading
  setLoading: (loading) => set({ loading }),

  // Set error
  setError: (error) => set({ error }),

  // Clear all
  clearAll: () => set({ analyses: [], error: null }),
}));
```

### API Service

```javascript
// src/services/api.js
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  timeout: parseInt(process.env.REACT_APP_API_TIMEOUT) || 30000,
});

// Prediction endpoints
export const analysisAPI = {
  // Predict on video
  predictVideo: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/predict/video', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  // Predict on image
  predictImage: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/predict/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  // Get analysis by ID
  getAnalysis: (id) => api.get(`/analysis/${id}`),

  // Get history
  getHistory: (limit = 50, offset = 0) =>
    api.get('/history', { params: { limit, offset } }),

  // Get statistics
  getStats: () => api.get('/stats'),

  // Batch analysis
  batchAnalysis: (files) => {
    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));
    return api.post('/batch', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  // Health check
  healthCheck: () => api.get('/health'),
};

export default api;
```

### Upload Component

```javascript
// src/components/FileUpload.jsx
import React from 'react';
import { Upload, X } from 'lucide-react';
import toast from 'react-hot-toast';

export default function FileUpload({ onFileSelect, accept = '*/*' }) {
  const [dragActive, setDragActive] = React.useState(false);
  const inputRef = React.useRef(null);

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      onFileSelect(files[0]);
    }
  };

  const handleChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      onFileSelect(e.target.files[0]);
    }
  };

  return (
    <div
      onDragEnter={handleDrag}
      onDragLeave={handleDrag}
      onDragOver={handleDrag}
      onDrop={handleDrop}
      onClick={() => inputRef.current?.click()}
      className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition ${
        dragActive
          ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
          : 'border-slate-300 dark:border-slate-600 hover:border-blue-400'
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        onChange={handleChange}
        accept={accept}
        className="hidden"
      />
      <Upload className="w-12 h-12 mx-auto mb-4 text-blue-500" />
      <p className="text-lg font-semibold">Drop your file here</p>
      <p className="text-sm text-gray-500 dark:text-gray-400">
        or click to select
      </p>
    </div>
  );
}
```

---

## 🚀 Running the Application

### Development

```bash
# Terminal 1: React frontend
npm start
# Opens at http://localhost:3000

# Terminal 2: FastAPI backend
python app/api.py
# API at http://localhost:8000

# Terminal 3 (Optional): Streamlit
streamlit run streamlit_app.py
# Opens at http://localhost:8501
```

### Production Build

```bash
npm run build
# Creates optimized build in build/
```

---

## 📋 Feature Checklist

- [x] File upload (drag & drop, click to select)
- [x] Real-time analysis results
- [x] Confidence visualization (bar charts, pie charts)
- [x] Analysis history with pagination
- [x] Statistics & analytics dashboard
- [x] Dark/Light mode toggle
- [x] Responsive design (mobile, tablet, desktop)
- [x] Error handling & validation
- [x] Toast notifications
- [x] Loading states
- [x] Result export (JSON)
- [x] API integration
- [x] Local storage for preferences
- [x] Batch file processing
- [x] Settings page

---

## 🎨 Customization

### Change Colors

Edit `tailwind.config.js`:

```javascript
theme: {
  extend: {
    colors: {
      primary: '#YOUR_PRIMARY_COLOR',
      success: '#YOUR_SUCCESS_COLOR',
      danger: '#YOUR_DANGER_COLOR',
    },
  },
},
```

### Add More Pages

```bash
# Create new page
touch src/pages/YourPage.jsx

# Add route in App.jsx
<Route path="/yourpage" element={<YourPage />} />
```

---

## 📦 Deployment

### Vercel

```bash
npm install -g vercel
vercel
```

### Netlify

```bash
npm run build
# Drag & drop build/ folder to Netlify
```

### Docker

```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "start"]
```

---

## 🔗 API Integration Points

All API calls go through `src/services/api.js`:

```javascript
// Predict video
const response = await analysisAPI.predictVideo(file);

// Predict image
const response = await analysisAPI.predictImage(file);

// Get history
const { data } = await analysisAPI.getHistory();

// Get stats
const { data } = await analysisAPI.getStats();
```

---

## 📚 Additional Resources

- **Tailwind CSS**: https://tailwindcss.com
- **React Router**: https://reactrouter.com
- **Zustand**: https://zustand-demo.vercel.app
- **Recharts**: https://recharts.org
- **Lucide Icons**: https://lucide.dev

---

*Complete React setup for professional deepfake detection dashboard! 🚀*
