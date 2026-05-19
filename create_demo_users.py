from app import create_app, db
from app.models import User, Role

app = create_app()

with app.app_context():
    roles_usuarios = [
        ('Admin', 'Administrator', 'admin@example.com', 'admin123'),
        ('Medico', 'Dr. Rivera', 'medico@example.com', 'medico123'),
        ('Paciente', 'Juan Perez', 'paciente@example.com', 'paciente123'),
    ]

    for role_name, username, email, password in roles_usuarios:
        role = Role.query.filter_by(name=role_name).first()
        if not role:
            role = Role(name=role_name)
            db.session.add(role)
            db.session.commit()
            print(f'✅ Rol "{role_name}" creado.')

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(username=username, email=email, role_id=role.id)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            print(f'✅ Usuario "{username}" creado con rol "{role_name}".')

    print('✅ Todos los usuarios fueron procesados correctamente.')