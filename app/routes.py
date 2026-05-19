from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app.forms import CitaMedicaForm, ChangePasswordForm
from app.models import db, CitaMedica, User

# Blueprint principal que maneja el dashboard, gestión de citas y cambio de contraseña
main = Blueprint('main', __name__)

@main.route('/')
def index():
    """
    Página de inicio pública (home).
    """
    return render_template('index.html')

@main.route('/cambiar-password', methods=['GET', 'POST'])
@login_required
def cambiar_password():
    """
    Permite al usuario autenticado cambiar su contraseña.
    """
    form = ChangePasswordForm()

    if form.validate_on_submit():
        # Verifica que la contraseña actual sea correcta
        if not current_user.check_password(form.old_password.data):
            flash('Current password is incorrect.')  # 🔁 Traducido
            return render_template('cambiar_password.html', form=form)

        # Actualiza la contraseña y guarda
        current_user.set_password(form.new_password.data)
        db.session.commit()
        flash('✅ Password updated successfully.')  # 🔁 Traducido
        return redirect(url_for('main.dashboard'))

    return render_template('cambiar_password.html', form=form)

@main.route('/dashboard')
@login_required
def dashboard():
    """
    Panel principal del usuario. Muestra los cursos si no es estudiante.
    """
    if current_user.role.name == 'Paciente': # Change this for your project
        citas = CitaMedica.query.filter_by(
            paciente=current_user.username
        ).all()
    elif current_user.role.name == 'Medico':
        citas = CitaMedica.query.filter_by(
            medico=current_user.username
        ).all()

    else:
        citas = CitaMedica.query.all()

    return render_template('dashboard.html', citas=citas)
    


@main.route('/citas', methods=['GET', 'POST'])
@login_required
def citas():
    """
    Permite crear una nueva cita. Solo disponible para medicos o admins.
    """
    form = CitaMedicaForm()
    if form.validate_on_submit():
        cita = CitaMedica(
            fecha_hora=form.fecha_hora.data,
            medico=form.medico.data,
            paciente=form.paciente.data,
            motivo=form.motivo.data,
            estado=form.estado.data,
            observaciones=form.observaciones.data,
            user_id=current_user.id
        )
        db.session.add(cita)
        db.session.commit()
        flash("Appointment created successfully.")  # 🔁 Traducido
        return redirect(url_for('main.dashboard'))

    return render_template('cita_form.html', form=form)

@main.route('/citas/<int:id>/editar', methods=['GET', 'POST'])
@login_required
def editar_cita(id):
    """
    Permite editar un cita medica existente.
    """
    cita = CitaMedica.query.get_or_404(id)

    # Validación de permisos
    if current_user.role.name not in ['Admin', 'Medico'] or (
        cita.user_id != current_user.id and current_user.role.name != 'Admin'):
        flash('You do not have permission to edit this appointment.')  # 🔁 Traducido
        return redirect(url_for('main.dashboard'))

    form = CitaMedicaForm(obj=cita)

    if form.validate_on_submit():
        cita.fecha_hora = form.fecha_hora.data
        cita.medico = form.medico.data
        cita.paciente = form.paciente.data
        cita.motivo = form.motivo.data
        cita.estado = form.estado.data
        cita.observaciones = form.observaciones.data
        db.session.commit()
        flash("Appointment updated successfully.")  # 🔁 Traducido
        return redirect(url_for('main.dashboard'))

    return render_template('cita_form.html', form=form, editar=True)

@main.route('/citas/<int:id>/eliminar', methods=['POST'])
@login_required
def eliminar_cita(id):
    """
    Elimina una cita medica si el usuario es admin o su profesor creador.
    """
    cita = CitaMedica.query.get_or_404(id)

    if current_user.role.name not in ['Admin', 'Medico'] or (
        cita.user_id != current_user.id and current_user.role.name != 'Admin'):
        flash('You do not have permission to delete this appointment.')  # 🔁 Traducido
        return redirect(url_for('main.dashboard'))

    db.session.delete(cita)
    db.session.commit()
    flash("Appointment deleted successfully.")  # 🔁 Traducido
    return redirect(url_for('main.dashboard'))

@main.route('/usuarios')
@login_required
def listar_usuarios():
    if current_user.role.name != 'Admin':
        flash("You do not have permission to view this page.")
        return redirect(url_for('main.dashboard'))

    # Obtener instancias completas de usuarios con sus roles (no usar .add_columns)
    usuarios = User.query.join(User.role).all()

    return render_template('usuarios.html', usuarios=usuarios)
