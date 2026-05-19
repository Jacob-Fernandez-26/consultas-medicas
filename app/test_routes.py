from flask import Blueprint, request, jsonify
from app.models import db, CitaMedica

# Blueprint solo con endpoints de prueba para citas médicas
main = Blueprint('main', __name__)

@main.route('/')
@main.route('/dashboard')
def index():
    return '<h1>Corriendo en Modo de Prueba.</h1>'


@main.route('/citas', methods=['GET'])
def listar_citas():
    citas = CitaMedica.query.all()
    data = [
        {
            'id': cita.id,
            'fecha_hora': cita.fecha_hora,
            'medico': cita.medico,
            'paciente': cita.paciente,
            'motivo': cita.motivo,
            'estado': cita.estado,
            'observaciones': cita.observaciones
        }
        for cita in citas
    ]
    return jsonify(data), 200


@main.route('/citas/<int:id>', methods=['GET'])
def listar_una_cita(id):
    cita = CitaMedica.query.get_or_404(id)
    data = {
        'id': cita.id,
        'fecha_hora': cita.fecha_hora,
        'medico': cita.medico,
        'paciente': cita.paciente,
        'motivo': cita.motivo,
        'estado': cita.estado,
        'observaciones': cita.observaciones
    }
    return jsonify(data), 200


@main.route('/citas', methods=['POST'])
def crear_cita():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No se recibieron datos'}), 400
    cita = CitaMedica(
        fecha_hora=data.get('fecha_hora'),
        medico=data.get('medico'),
        paciente=data.get('paciente'),
        motivo=data.get('motivo'),
        estado=data.get('estado', 'Agendada'),
        observaciones=data.get('observaciones', ''),
        user_id=data.get('user_id', 1)
    )
    db.session.add(cita)
    db.session.commit()
    return jsonify({'message': 'Cita creada', 'id': cita.id}), 201


@main.route('/citas/<int:id>', methods=['PUT'])
def actualizar_cita(id):
    cita = CitaMedica.query.get_or_404(id)
    data = request.get_json()
    cita.fecha_hora = data.get('fecha_hora', cita.fecha_hora)
    cita.medico = data.get('medico', cita.medico)
    cita.paciente = data.get('paciente', cita.paciente)
    cita.motivo = data.get('motivo', cita.motivo)
    cita.estado = data.get('estado', cita.estado)
    cita.observaciones = data.get('observaciones', cita.observaciones)
    db.session.commit()
    return jsonify({'message': 'Cita actualizada', 'id': cita.id}), 200


@main.route('/citas/<int:id>', methods=['DELETE'])
def eliminar_cita(id):
    cita = CitaMedica.query.get_or_404(id)
    db.session.delete(cita)
    db.session.commit()
    return jsonify({'message': 'Cita eliminada', 'id': cita.id}), 200