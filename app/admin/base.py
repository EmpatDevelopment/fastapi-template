from starlette_admin.contrib.sqla import Admin

from app.admin.engine import get_admin_engine

admin = Admin(
    engine=get_admin_engine(),
    title='Admin Panel',
    base_url='/admin',
)
