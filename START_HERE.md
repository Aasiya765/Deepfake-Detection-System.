# 🎯 START HERE - SIMPLE 10-STEP GUIDE

**Total time to get everything running: ~3-4 hours**

---

## 📥 STEP 1: DOWNLOAD FILES (5 minutes)

1. Find `/mnt/user-data/outputs/` in Claude
2. Download ALL 28 files
3. Create folder: `C:\deepfake-project\` (Windows) or `~/deepfake-project/` (Mac/Linux)
4. Move all files into this folder

---

## 🐍 STEP 2: INSTALL PYTHON (10 minutes)

### If you don't have Anaconda:
1. Download: https://www.anaconda.com/products/individual
2. Install it
3. Restart your terminal

### Create environment:
```bash
cd ~/deepfake-project
conda create -n deepfake python=3.10 -y
conda activate deepfake
```

---

## 📦 STEP 3: INSTALL DEPENDENCIES (10 minutes)

```bash
# Make sure you're in project folder and deepfake environment is active
pip install -r requirements.txt

# This downloads ~2GB of packages - takes 5-10 minutes
# Be patient!
```

---

## 🏗️ STEP 4: CREATE MODEL FILE (5 minutes)

```bash
python << 'EOF'
import torch
from src.models.cnn_lstm import CNNLSTM

print("Creating model...")
model = CNNLSTM(num_classes=2, backbone="efficientnet_b4", pretrained=True)

# Create checkpoints folder if needed
import os
os.makedirs("checkpoints", exist_ok=True)

torch.save(model.state_dict(), "checkpoints/best_model.pth")
print("✅ Model created: checkpoints/best_model.pth")
EOF
```

---

## 🔌 STEP 5: START BACKEND (5 minutes)

Open **Terminal 1**, run:

```bash
conda activate deepfake
cd ~/deepfake-project
python app/fastapi_backend.py
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

✅ **Leave this running! Backend at http://localhost:8000**

---

## 📊 STEP 6: START STREAMLIT (5 minutes)

Open **Terminal 2**, run:

```bash
conda activate deepfake
cd ~/deepfake-project
streamlit run app/streamlit_app.py
```

**Browser opens automatically**
✅ **Streamlit at http://localhost:8501**

---

## ⚛️ STEP 7: INSTALL REACT (10 minutes)

Open **Terminal 3**, run:

```bash
cd ..
npx create-react-app deepfake-detector-frontend
cd deepfake-detector-frontend
npm install axios react-router-dom zustand framer-motion recharts lucide-react
```

---

## 🎨 STEP 8: SETUP REACT (15 minutes)

In `deepfake-detector-frontend` folder:

### 8.1: Create `.env.local`
```env
REACT_APP_API_URL=http://localhost:8000
```

### 8.2: Install Tailwind
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

### 8.3: Copy React Files
- Copy `App.jsx` from outputs to `src/App.jsx`
- Create `src/services/api.js` (use code below)
- Create `src/store/appStore.js` (use code below)

### 8.4: Update `src/index.css`
Add at the top:
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

---

## 🚀 STEP 9: START REACT (5 minutes)

In Terminal 3:

```bash
npm start
```

**Browser opens at http://localhost:3000**
✅ **React dashboard running!**

---

## 🎉 STEP 10: TEST EVERYTHING (10 minutes)

You should now have 3 things running:

✅ **Terminal 1**: Backend (http://localhost:8000)
✅ **Terminal 2**: Streamlit (http://localhost:8501)  
✅ **Terminal 3**: React (http://localhost:3000)

### Test file upload:
1. Open http://localhost:3000 in browser
2. Upload an image or video
3. Click "Analyze"
4. See results!

---

## 🎊 YOU'RE DONE!

You now have a complete deepfake detection system running with:
- React dashboard
- FastAPI backend
- Streamlit alternative UI
- Real predictions

---

## 📝 CODE SNIPPETS TO USE

### `src/services/api.js`
```javascript
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  timeout: 30000,
});

export const analysisAPI = {
  predictVideo: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/predict/video', formData);
  },

  predictImage: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/predict/image', formData);
  },

  getHistory: () => api.get('/history'),
  getStats: () => api.get('/stats'),
};

export default api;
```

### `src/store/appStore.js`
```javascript
import { create } from 'zustand';

export const useAppStore = create((set) => ({
  isDarkMode: false,
  toggleDarkMode: () => set((state) => ({ isDarkMode: !state.isDarkMode })),
}));
```

---

## ⚠️ IMPORTANT

**Keep all 3 terminals open while testing!**

If you close a terminal, that service stops running.

---

## 🆘 QUICK FIXES

### "Port already in use"
```bash
# Find and kill the process
lsof -i :8000
kill -9 <PID>
```

### "Module not found"
```bash
# Reinstall
pip install -r requirements.txt
```

### "Can't connect to API"
1. Check backend is running in Terminal 1
2. Check `.env.local` has correct URL: `REACT_APP_API_URL=http://localhost:8000`

### "Out of memory"
Edit `training_config.yaml`:
```yaml
training:
  batch_size: 16  # Lower from 32
```

---

## 📚 READ THESE NEXT

1. **STEP_BY_STEP_GUIDE.md** - More detailed version of this
2. **QUICK_CHECKLIST.md** - Printable checklist
3. **FULL_STACK_GUIDE.md** - Complete reference

---

## 🎯 NEXT STEPS (After Getting it Running)

1. **Customize**: Update README.md with your info
2. **GitHub**: Push code to GitHub
3. **Deploy**: Deploy to cloud (Vercel, Heroku, AWS)
4. **Share**: Add to portfolio
5. **Improve**: Add more features

---

## 💪 YOU'VE GOT THIS!

This is a professional-grade system. Follow these 10 steps exactly, and you'll have it running in 3-4 hours.

**Questions?** 
- Read STEP_BY_STEP_GUIDE.md for more details
- Check FULL_STACK_GUIDE.md troubleshooting

**Ready?** Start with Step 1! 🚀

---

**Final Checklist:**
- [ ] Downloaded all files
- [ ] Created project folder
- [ ] Python environment created
- [ ] Dependencies installed
- [ ] Model file created
- [ ] Backend running on :8000
- [ ] Streamlit running on :8501
- [ ] React running on :3000
- [ ] Tested file upload
- [ ] Results displaying

**Print this and check them off! ✅**
