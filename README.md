# 📦 MonDrive

Un mini Google Drive auto-hébergé en Django, pensé pour tourner sur Raspberry Pi.

## ✨ Fonctionnalités

- 🖼️ Upload d'images, vidéos et documents (jusqu'à 500 Mo)
- 👁️ Aperçu des images, lecture vidéo dans le navigateur, prévisualisation PDF
- 🔍 Recherche et filtres par type
- 🔐 Authentification utilisateurs (chacun voit ses fichiers)
- 📱 Interface responsive (mobile / desktop)
- 🎨 Design sombre moderne

## 🚀 Installation sur ton Pi

### 1. Cloner le projet

```bash
cd ~
git clone https://github.com/TON_PSEUDO/mondrive.git
cd mondrive
```

### 2. Créer un environnement virtuel Python

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Initialiser la base de données

```bash
python manage.py migrate
```

### 5. Créer un compte admin

```bash
python manage.py createsuperuser
```

Suis les instructions (nom d'utilisateur, email, mot de passe).

### 6. Lancer le serveur

**Pour tester :**
```bash
python manage.py runserver 0.0.0.0:8000
```

Puis accède au site via :
- En local : `http://192.168.1.50:8000` (remplace par l'IP de ton Pi)
- Via Tailscale : `http://100.x.x.x:8000`
- Via ton domaine Pi-hole : `http://mondrive.home:8000`

## 🔧 Mise en production (recommandé)

Pour un usage durable, utilise **Gunicorn** + **Nginx** :

### Installer Gunicorn

```bash
pip install gunicorn
```

### Tester avec Gunicorn

```bash
gunicorn mondrive.wsgi:application --bind 0.0.0.0:8000
```

### Créer un service systemd

Crée `/etc/systemd/system/mondrive.service` :

```ini
[Unit]
Description=MonDrive Django
After=network.target

[Service]
User=pi
Group=www-data
WorkingDirectory=/home/pi/mondrive
ExecStart=/home/pi/mondrive/venv/bin/gunicorn \
    --workers 2 \
    --bind 127.0.0.1:8000 \
    mondrive.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

Active-le :

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now mondrive
sudo systemctl status mondrive
```

### Configurer Nginx en reverse proxy

Crée `/etc/nginx/sites-available/mondrive` :

```nginx
server {
    listen 8080;
    server_name mondrive.home mondrive 100.x.x.x;
    
    client_max_body_size 500M;
    
    location /media/ {
        alias /home/pi/mondrive/media/;
    }
    
    location /static/ {
        alias /home/pi/mondrive/staticfiles/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Active :

```bash
sudo ln -s /etc/nginx/sites-available/mondrive /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Collecter les fichiers statiques

```bash
python manage.py collectstatic
```

## 🌐 Ajouter le domaine custom dans Pi-hole

Dans Pi-hole admin → **Local DNS → DNS Records** :

- Domain : `mondrive.home`
- IP : IP locale du Pi (ex: `192.168.1.50`)

Maintenant `http://mondrive.home:8080` marche depuis tous tes appareils utilisant Pi-hole comme DNS, y compris via Tailscale ! 🎉

## 🔄 Workflow de mise à jour

Quand tu modifies le code sur ton PC :

**PC :**
```bash
git add .
git commit -m "Update"
git push
```

**Pi :**
```bash
cd ~/mondrive
git pull
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart mondrive
```

## ⚠️ Important pour la production

Dans `mondrive/settings.py` :

1. **Change `SECRET_KEY`** : génère une nouvelle clé avec :
   ```python
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

2. **Passe `DEBUG = False`**

3. **Précise `ALLOWED_HOSTS`** :
   ```python
   ALLOWED_HOSTS = ['mondrive.home', '192.168.1.50', '100.x.x.x', 'raspberrypi']
   ```

## 📁 Structure du projet

```
mondrive/
├── manage.py
├── requirements.txt
├── mondrive/              # Config Django
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── drive/                 # App principale
│   ├── models.py          # Modèle Fichier
│   ├── views.py           # Vues
│   ├── urls.py
│   ├── forms.py
│   └── admin.py
├── templates/             # Templates HTML
│   ├── base.html
│   ├── drive/
│   └── registration/
└── media/                 # Fichiers uploadés (créé auto)
```

## 🎯 Accès au site

Une fois en route :

- **Page principale** : `/`
- **Upload** : `/upload/`
- **Admin Django** : `/admin/` (avec ton compte superuser)
- **Connexion** : `/accounts/login/`
