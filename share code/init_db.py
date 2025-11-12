from app import create_app
from app.extensions import db  # 如果 db 在 app/extensions.py 里
# 或者 from app.models import db  # 如果 db 是在 app/models.py 里定义的

app = create_app()

with app.app_context():
    db.create_all()
    print("✅ 数据库创建成功！")
