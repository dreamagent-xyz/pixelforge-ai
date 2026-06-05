<div align="center">

# 🎨 PIXELFORGE_AI

### Enterprise-Grade Offline AI Image Enhancement Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![React 18](https://img.shields.io/badge/React-18-61DAFB.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688.svg)](https://fastapi.tiangolo.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-47A248.svg)](https://www.mongodb.com/)

**Your images never leave your server. No cloud. No telemetry. Pure local processing.**

[Features](#-features) • [Installation](#-installation) • [Screenshots](#-screenshots) • [API](#-api-documentation) • [Contributing](#-contributing)

</div>

---

## 🚀 Why PIXELFORGE_AI?

| Feature | PIXELFORGE_AI | Cloud Solutions | Other Self-Hosted |
|---------|---------------|-----------------|-------------------|
| **100% Offline** | ✅ Air-gapped | ❌ Requires internet | ⚠️ Some features need cloud |
| **No Subscription** | ✅ One-time setup | ❌ Monthly fees | ✅ |
| **Privacy** | ✅ Data never leaves server | ❌ Uploaded to cloud | ⚠️ Varies |
| **15+ Enhancements** | ✅ | ⚠️ Limited | ⚠️ Usually 3-5 |
| **Auto Hardware Detection** | ✅ CPU/GPU tiers | ❌ | ❌ |
| **Batch Processing** | ✅ Unlimited | ⚠️ Paid tiers | ⚠️ Limited |
| **Real-time Analytics** | ✅ Built-in | ⚠️ Extra cost | ❌ |
| **API Access** | ✅ Full REST API | ⚠️ Rate limited | ⚠️ Varies |

---

## ✨ Features

### 🖼️ Image Enhancement Pipelines (15+)

| Enhancement | Description | Best For |
|------------|-------------|----------|
| **Upscale 2x/4x/8x** | Multi-step LANCZOS with CLAHE post-processing | Small images, thumbnails |
| **Face Restoration** | Skin smoothing, eye enhancement, edge-preserving filters | Portraits, selfies |
| **Face Blur (Privacy)** | Gaussian/pixelate faces for GDPR compliance | Public photos |
| **Smart Denoise** | Non-local means + bilateral filtering | Noisy/grainy photos |
| **Smart Sharpen** | Edge-aware unsharp mask | Soft/blurry images |
| **Auto White Balance** | LAB + Gray World algorithm | Color cast correction |
| **Color Correction** | Brightness, contrast, saturation, vibrance | General enhancement |
| **Old Photo Restoration** | Scratch removal, inpainting, contrast boost | Vintage photos |
| **HDR Effect** | CLAHE + local contrast + saturation boost | Flat/dull images |
| **Black & White** | Professional grayscale conversion | Artistic effect |
| **Sepia** | Warm vintage tone mapping | Nostalgic look |
| **Cartoon** | Edge detection + bilateral smoothing | Fun/artistic |
| **Pencil Sketch** | Dodge blend algorithm | Artistic rendering |

### 🔧 System Features

- **🎯 Auto-Tier Detection**: Automatically detects LOW/MID/HIGH hardware capabilities
- **📊 Real-time Analytics**: Jobs per day, enhancement distribution, error tracking
- **🖥️ System Monitoring**: CPU, RAM, Disk, GPU metrics with live charts
- **👥 Multi-User Support**: Token-based authentication, API keys
- **📦 Batch Processing**: Queue unlimited images with priority management
- **🔄 Background Workers**: Async processing with configurable worker count
- **📝 Full Audit Trail**: Every action logged with timestamps
- **⚠️ Smart Alerts**: Disk full, high CPU, processing failures

---

## 📸 Screenshots

### Landing Page
*Landing page with feature highlights and sign-in options*

### Dashboard Overview
*Dashboard showing 15 images processed, 23 total jobs, 91.3% success rate*

### Image Enhancer
*Image enhancer with drag-drop upload and enhancement options*

### System Status
*System status: CPU 16%, RAM 13%, Disk 80%, Health 100*

### Analytics
*Analytics with job charts, enhancement distribution pie chart*

### Processing History
*Processing history showing all completed jobs with quality scores*

### Admin Panel
*Admin panel with token management, storage stats, configuration*

---

## 💻 Hardware Requirements

### Tier Detection

| Tier | CPU | RAM | GPU | Worker Count |
|------|-----|-----|-----|--------------|
| **LOW** | 1-2 cores | < 4GB | None | 2 |
| **MID** | 4-8 cores | 4-16GB | None/Basic | 3 |
| **HIGH** | 8+ cores | 16GB+ | NVIDIA 6GB+ | 4+ |

### Recommended VPS Specs

```
Minimum (CPU-only):
  - Ubuntu 20.04/22.04 LTS
  - 4 vCPU, 8GB RAM
  - 100GB SSD

Recommended:
  - Ubuntu 22.04 LTS
  - 8 vCPU, 32GB RAM
  - 500GB SSD
  - NVIDIA GPU (optional)
```

---

## 🛠️ Installation

### Ubuntu/Debian (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/vikrant-project/pixelforge-ai.git
cd pixelforge-ai

# 2. Run the installer
chmod +x scripts/install.sh
./scripts/install.sh

# 3. Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env with your settings

# 4. Start services
cd backend && source venv/bin/activate
pip install -r requirements.txt
pm2 start "uvicorn app.main:app --host 127.0.0.1 --port 8888" --name pixelforge-backend

# 5. Build and serve frontend
cd ../frontend
yarn install
yarn build
# Configure nginx to serve the build
```

### Windows Installation

```powershell
# 1. Install prerequisites
# - Python 3.9+ from python.org
# - Node.js 18+ from nodejs.org
# - MongoDB Community Server

# 2. Clone and setup backend
git clone https://github.com/vikrant-project/pixelforge-ai.git
cd pixelforge-ai\backend
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt

# 3. Setup frontend
cd ..\frontend
npm install
npm run build

# 4. Start services
# Terminal 1 (Backend):
cd backend
uvicorn app.main:app --host 0.0.0.0 --port 8888

# Terminal 2 (Frontend dev server or use nginx):
cd frontend
npm run dev
```

### Kali Linux

```bash
# Same as Ubuntu, but ensure dependencies:
sudo apt update
sudo apt install -y python3-pip python3-venv nodejs npm mongodb-org

# Then follow Ubuntu instructions
```

### Docker (Coming Soon)

```bash
docker-compose up -d
```

---

## 🔐 Authentication

PIXELFORGE_AI uses **token-based authentication** for maximum security:

1. **First-time setup**: Visit `/setup` to generate your admin token
2. **Login**: Use the token at `/login`
3. **API Access**: Include token in `Authorization: Bearer <token>` header

**Default admin token** (change immediately):
```
Set in backend/.env: ADMIN_TOKEN=your-secure-token-here
```

---

## 📡 API Documentation

### Authentication
```bash
POST /api/v1/auth/login
Content-Type: application/json
{"token": "your-admin-token"}
```

### Image Upload
```bash
POST /api/v1/images/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
file: <image-file>
```

### Process Image
```bash
POST /api/v1/jobs
Authorization: Bearer <token>
Content-Type: application/json
{
  "image_id": "abc123",
  "enhancement_type": "upscale_2x",
  "settings": {"scale": 2}
}
```

### Available Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/login` | Authenticate with token |
| POST | `/api/v1/auth/validate` | Validate current token |
| GET | `/api/v1/images` | List all images |
| POST | `/api/v1/images/upload` | Upload new image |
| GET | `/api/v1/images/:id` | Get image details |
| DELETE | `/api/v1/images/:id` | Delete image |
| POST | `/api/v1/jobs` | Create enhancement job |
| GET | `/api/v1/jobs` | List all jobs |
| GET | `/api/v1/jobs/:id` | Get job status |
| POST | `/api/v1/batch` | Create batch job |
| GET | `/api/v1/admin/status` | System status |
| GET | `/api/v1/analytics/overview` | Analytics data |

---

## 📁 Project Structure

```
pixelforge-ai/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI entry point
│   │   ├── config.py            # Configuration
│   │   ├── database.py          # MongoDB connection
│   │   ├── routes/              # API endpoints
│   │   │   ├── auth.py
│   │   │   ├── images.py
│   │   │   ├── jobs.py
│   │   │   ├── admin.py
│   │   │   ├── status.py
│   │   │   ├── analytics.py
│   │   │   └── webhooks.py
│   │   ├── services/            # Business logic
│   │   │   ├── ai_models.py     # 15+ enhancement pipelines
│   │   │   ├── gpu_manager.py   # Hardware detection
│   │   │   ├── queue_manager.py # Async job processing
│   │   │   ├── storage_manager.py
│   │   │   ├── auth_service.py
│   │   │   └── analytics_service.py
│   │   └── utils/
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Landing.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Enhancer.jsx
│   │   │   ├── Batch.jsx
│   │   │   ├── History.jsx
│   │   │   ├── Analytics.jsx
│   │   │   ├── Status.jsx
│   │   │   └── Admin.jsx
│   │   ├── components/
│   │   └── lib/
│   ├── package.json
│   └── vite.config.js
├── docs/
│   └── screenshots/
├── scripts/
│   └── install.sh
└── README.md
```

---

## 🔧 Configuration

### Backend Environment Variables

```env
# backend/.env
MONGO_URL=mongodb://127.0.0.1:27017
DB_NAME=pixelforge_db
ADMIN_TOKEN=your-secure-admin-token
DATA_DIR=/path/to/data
MODELS_DIR=/path/to/models
MAX_UPLOAD_MB=100
TIMEOUT_SECONDS=300
CLEANUP_DAYS=30
GPU_MODE=auto
TIER_OVERRIDE=auto
```

### Frontend Environment Variables

```env
# frontend/.env
VITE_API_URL=http://localhost:8888
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m Add some AmazingFeature`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [OpenCV](https://opencv.org/) - Computer vision library
- [Pillow](https://pillow.readthedocs.io/) - Image processing
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://reactjs.org/) - Frontend framework
- [Tailwind CSS](https://tailwindcss.com/) - Styling
- [Recharts](https://recharts.org/) - Charts library

---

<div align="center">

**Made with ❤️ for privacy-conscious image processing**

[⬆ Back to Top](#-pixelforge_ai)

</div>
