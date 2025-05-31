# 🛠 Admin Panel Module

This module provides an extendable admin interface for your FastAPI project using [Starlette-Admin](https://jowilf.github.io/starlette-admin/). It allows you to manage your SQLAlchemy models through a user-friendly, customizable web UI.

---

## 📁 Folder Structure

admin/
├── init.py                    
├── engine.py                  # Database and middleware configuration
├── register.py                # Admin views registration logic
└── views/                     # Directory for model views
    └── <your_model_view>.py   # ModelViews

---

## 🚀 Getting Started

### ➕ Adding a New Model

1. **Create a view file** in the `views/` directory:

```python
# admin/views/your_model.py

from starlette_admin.contrib.sqla import ModelView
from your_app.models import YourModel

class YourModelAdmin(ModelView):
    model = YourModel
    name = "Your Model"
    icon = "fa fa-database"
    category = "Your Category"
```

2.	**Register your view in register.py:

**admin/register.py**

```python
from .views.your_model import YourModelAdmin

def init_admin():
    admin.add_view(YourModelAdmin())
```
Your model will now appear in the admin panel, accessible at the /admin route.

---

## 🎨 Customization

You can customize the admin interface by modifying the `ModelView` class in your view files. You can change the displayed fields, add filters, and customize the layout.
Read more in the [Starlette-Admin documentation](https://jowilf.github.io/starlette-admin/).
