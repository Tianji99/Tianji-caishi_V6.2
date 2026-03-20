# Backup TianJi CaiShi v6.1 ke GitHub

## Status Backup
- ✅ **Local Git repository** sudah diinisialisasi di `/opt/tianji-caishe-v6.1/`
- ✅ **Commit pertama** sudah dibuat dengan semua source code (101 files, 11.7K insertions)
- ✅ **Git remote** sudah ditambahkan: `origin https://github.com/Tianji99/Tianji-Caishi_V6-1.git`
- ✅ **Archive backup** sudah dibuat: `/opt/tianji-caishe-v6.1-backup-20260320_175325.tar.gz` (353KB)
- ⚠️ **GitHub push** belum bisa karena butuh autentikasi

## File yang TIDAK di-backup ke Git (aman):
- `.env` - Environment variables dengan secrets
- `venv/` - Python virtual environment
- `frontend/node_modules/` - Node.js dependencies
- `frontend/dist/` - Build production
- `install.log` - Log instalasi
- File-file sensitif lainnya sesuai `.gitignore`

## Cara Push ke GitHub:

### Opsi 1: Menggunakan Personal Access Token (Recommended)
```bash
cd /opt/tianji-caishe-v6.1

# Ubah remote URL dengan token
git remote set-url origin https://<GITHUB_TOKEN>@github.com/Tianji99/Tianji-Caishi_V6-1.git

# Atau push dengan token di command line
git push https://<GITHUB_TOKEN>@github.com/Tianji99/Tianji-Caishi_V6-1.git main
```

### Opsi 2: Menggunakan SSH Key
```bash
# 1. Generate SSH key jika belum ada
ssh-keygen -t ed25519 -C "tianji-backup@tianji.com"

# 2. Tambahkan public key ke GitHub Settings → SSH and GPG keys
cat ~/.ssh/id_ed25519.pub

# 3. Ubah remote ke SSH
cd /opt/tianji-caishe-v6.1
git remote set-url origin git@github.com:Tianji99/Tianji-Caishi_V6-1.git

# 4. Push
git push -u origin main
```

### Opsi 3: Push Manual dari Local Machine
```bash
# 1. Copy archive ke local machine
scp root@43.157.224.44:/opt/tianji-caishe-v6.1-backup-20260320_175325.tar.gz .

# 2. Extract dan push dari komputer Anda
tar -xzf tianji-caishe-v6.1-backup-20260320_175325.tar.gz
cd tianji-caishe-v6.1
git remote add origin https://github.com/Tianji99/Tianji-Caishi_V6-1.git
git push -u origin main
```

## Verifikasi Backup:
```bash
# Cek commit
cd /opt/tianji-caishe-v6.1
git log --oneline

# Cek file yang di-track
git ls-files | head -20

# Cek .gitignore bekerja
git status --short
```

## Informasi Project:
- **Version**: TianJi CaiShi v6.1
- **Installation Date**: 2026-03-20
- **Production URL**: http://43.157.224.44/
- **Admin Credentials**: `admin@tianji.com` / `TianJi2024!`
- **Demo Credentials**: `demo@tianji.com` / `Demo1234!`
- **Server**: OpenCloudOS 9.4, Python 3.11.6, Node.js 22.22.1, PostgreSQL 16.12

## Struktur Project:
```
tianji-caishe-v6.1/
├── backend/           # FastAPI backend dengan 6 metaphysical engines
├── frontend/          # Vue.js SPA dengan 10+ components
├── nginx/             # Production Nginx configuration
├── scripts/           # Deployment & seed scripts
├── .env.example       # Template environment variables
├── .gitignore         # File exclusion list
├── alembic.ini        # Database migration config
├── docker-compose.yml # Docker deployment
├── Dockerfile.*       # Docker images
├── deploy.sh          # Production deployment script
└── validate.sh        # System validation script
```

## Jika Ingin Restore dari Backup:
```bash
# Extract archive
tar -xzf tianji-caishe-v6.1-backup-20260320_175325.tar.gz

# Setup environment
cp tianji-caishe-v6.1/.env.example tianji-caishe-v6.1/.env
# Edit .env dengan values yang sesuai

# Install dependencies
cd tianji-caishe-v6.1/backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cd ../frontend
npm install
npm run build

# Deploy
./deploy.sh
```

---

**Backup selesai pada**: 2026-03-20 17:53 WIB  
**Commit hash**: `8deff38`  
**Archive size**: 353KB  
**Status**: Ready for GitHub push dengan autentikasi