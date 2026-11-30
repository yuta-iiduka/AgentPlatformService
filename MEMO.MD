
```
python 3.14
pip freeze > requirements.txt
pip download -r requirements.txt -d ./assets/lib
pip wheel -r requirements.txt -w ./assets/wheel
```


# 環境構築
```
python -m venv .venv
.venv\Script\activate
# 書き出し
# pip freeze > tools\requirements.txt
pip install -r tools\requirements.txt
$env:FLASK_APP="ap:get_app()"
flask db init --multidb
flask db migrate
flask db upgrade
```

# Redisサーバを構築する場合
```
# Windows
# Donwload: https://www.memurai.com/get-memurai?version=windows-valkey
# 管理者権限でインストール(Windows版)
Get-Service *memurai*
Start-Service Memurai
Stop-Service Memurai
Restart-Service Memurai
# Linux
# https://rhel.pkgs.org/8/raven-modular-x86_64/redis-7.0.5-1.el8.x86_64.rpm.html
pip install redis,celery
```


# GITにライブラリを追加
```
git lfs install

git lfs track "*.whl"
git lfs track "*.tar.gz"
git lfs track "*.zip"
```