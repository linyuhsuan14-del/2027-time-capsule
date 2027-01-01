# 2027・未來見
Python 3.11+。安裝 pip install -r requirements.txt，執行 python app.py，瀏覽 http://localhost:8000。
正式部署：使用支援 Python 的主機，啟動指令 gunicorn --bind 0.0.0.0:$PORT app:app。設定 CAPSULE_DB 指向永久磁碟上的 SQLite 檔案，使用 HTTPS、定期備份、設定反向代理請求速率限制。不要使用暫存磁碟或多個獨立資料庫實例。封存與解鎖依伺服器時間，台灣時間 2027-12-31 00:00。密碼衍生金鑰加密信件，無密碼重設。主機管理員仍需受信任；無法保證抵抗管理員修改程式或攔截密碼。公開前應進行安全及負載測試。
