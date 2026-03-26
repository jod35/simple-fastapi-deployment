## Step 1: Set Up A server
Set Up a server from your prefered cloud provider. I will use Amazon EC2 for this video. 

After accessing the server, I will use SSH to access my server locally.

## Step 2: Set Up your code or Clone it from a Repository


## Step 3: Install uv and Nginx

First, update your system:
```bash
sudo apt update && sudo apt upgrade -y
```

#### Install UV
```py
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### Install Nginx 
```bash
sudo apt install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
```
## Step 4: Allow HTTP/HTTPS 
Allow HTTP/HTTPS through the firewall (UFW is common on Ubuntu):
```bash
sudo ufw allow 'Nginx Full'
sudo ufw reload
```

Test Nginx: Open your server's IP in a browser — you should see the default "Welcome to nginx!" page.

### Step 5: Prepare Your App with uv
Navigate to your app directory:
```bash
cd /home/youruser/myapp
```

If needed, ensure your environment is set up:
```bash
uv sync  
```

To run your app, use something like:
- For **FastAPI** (ASGI): `uv run uvicorn main:app --host 127.0.0.1 --port 8000`
- For **Flask** or **Django** (WSGI): Use **Gunicorn** (recommended for production).

If it works on `http://127.0.0.1:8000`, proceed.

### Step 6: Create a Systemd Service (to run the app persistently)
Don't run the app manually in SSH — use **systemd** so it starts on boot and restarts on crash.

Create a service file:
```bash
sudo vim /etc/systemd/system/myapp.service
```

Paste this (customize paths and command):

```ini
[Unit]
Description=My Python Web App
After=network.target

[Service]
User=youruser          # your SSH username, not root
Group=www-data
WorkingDirectory=/home/youruser/myapp
Environment="PATH=/home/youruser/myapp/.venv/bin"  # adjust if your uv venv path differs

# For FastAPI/ASGI (recommended)
ExecStart=/home/youruser/.local/bin/uv run uvicorn main:app --host 127.0.0.1 --port 8000 --workers 2

# Alternative for WSGI (Flask/Django) with Gunicorn:
# ExecStart=/home/youruser/.local/bin/uv run gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 127.0.0.1:8000

Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Save and exit (`Ctrl+O`, `Enter`, `Ctrl+X`).

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl start myapp
sudo systemctl enable myapp
sudo systemctl status myapp   # check for errors
```

Check logs if needed: 
```sh
journalctl -u myapp -f
```

### Step 7: Configure Nginx as Reverse Proxy
Nginx will handle public traffic (port 80/443), serve static files efficiently, and forward requests to your app on port 8000.

Create a site config:
```bash
sudo nano /etc/nginx/sites-available/myapp
```

Paste a basic config (replace `yourdomain.com` with your domain or `_` for IP testing):

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;  # or just _ for any IP

    # Optional: Serve static files directly (faster)
    # location /static/ {
    #     alias /home/youruser/myapp/static/;
    # }

    location / {
        include proxy_params;
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:
```bash
sudo ln -s /etc/nginx/sites-available/myapp /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default   # disable default if not needed
```

Test config and restart Nginx:
```bash
sudo nginx -t
sudo systemctl restart nginx
```

### Step 8: Test & Go Live
- Visit `http://your-server-ip` or `http://yourdomain.com` in a browser.
- If it shows your app → success!

**Common fixes:**
- Check `sudo systemctl status myapp` and `sudo journalctl -u myapp` for app errors.
- Check `sudo systemctl status nginx` and `sudo tail -f /var/log/nginx/error.log` for proxy issues.
- Ensure your app binds only to `127.0.0.1` (not `0.0.0.0`) for security.
- Firewall: `sudo ufw status`
