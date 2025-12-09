from flask import Flask, render_template, request, redirect, url_for, jsonify

app = Flask(__name__)

# Diccionario para almacenar los datos de los jugadores (simulando una DB)
# La clave (key) será el email para asegurar que sea único.
jugadores_db = {
    "carlos.martinez@email.com": {
        "nombre": "Carlos",
        "apellido": "Martinez",
        "email": "carlos.martinez@email.com",
        "edad": 28,
        "partidas": 4,
        "balance": "S/173.00",
        "interacciones": [
            {"juego": "Poker", "resultado": "Ganada", "monto": 50},
            {"juego": "Slots", "resultado": "Perdida", "monto": 20},
        ]
    },
    "ana.garcia@email.com": {
        "nombre": "Ana",
        "apellido": "Garcia",
        "email": "ana.garcia@email.com",
        "edad": 35,
        "partidas": 3,
        "balance": "S/1300.00",
        "interacciones": [
            {"juego": "Baccarat", "resultado": "Perdida", "monto": 800},
            {"juego": "Blackjack", "resultado": "Ganada", "monto": 700},
        ]
    }
    # Añade más jugadores aquí
}

@app.route('/', methods=['GET', 'POST']) # <-- Cambiamos la ruta principal para aceptar POST
def index():
    if request.method == 'POST':
        # Esta lógica se activa solo si se envió el formulario de registro.
        data = request.form
        email = data['email']
        
        if email not in jugadores_db:
            nuevo_jugador = {
                "nombre": data['nombre'],
                "apellido": data['apellido'],
                "email": email,
                "edad": data.get('edad', 0),
                "partidas": 0,
                "balance": "S/0.00",
                "interacciones": []
            }
            jugadores_db[email] = nuevo_jugador
                        # IMPORTANTE: Redirigir al usuario a la página GET después de guardar.
        return redirect(url_for('index'))

        # Si el método es 'GET' (carga normal de la página), renderiza la plantilla.
        # Aquí es donde Flask pasa los datos actualizados.
    return render_template('index.html', jugadores=list(jugadores_db.values()))

@app.route('/registrar', methods=['POST'])
def registrar_jugador():
    """Ruta para manejar el registro de un nuevo jugador."""
    data = request.form
    email = data['email']
    
    # Simple validación de email
    if email in jugadores_db:
        return "Error: El email ya está registrado.", 400

    # Crear el nuevo registro
    nuevo_jugador = {
        "nombre": data['nombre'],
        "apellido": data['apellido'],
        "email": email,
        "edad": data['edad'],
        "partidas": 0,
        "balance": "S/0.00",
        "interacciones": []
    }
    
    # Guardar en el diccionario
    jugadores_db[email] = nuevo_jugador
    
    # Redirigir a la página principal para ver el cambio
    return redirect(url_for('index'))

@app.route('/api/jugadores')
def get_jugadores():
    """API para obtener la lista de jugadores en formato JSON."""
    # Convertir el diccionario de jugadores a una lista de diccionarios para el frontend
    return jsonify(list(jugadores_db.values()))

@app.route('/api/interacciones/<email>/<juego>')
def get_interacciones(email, juego):
    """API para obtener interacciones de un jugador filtradas por juego."""
    jugador = jugadores_db.get(email)
    if not jugador:
        return jsonify({"error": "Jugador no encontrado"}), 404

    interacciones = jugador["interacciones"]
    
    # Filtrar por juego si no es "Todos"
    if juego != "Todos":
        interacciones = [i for i in interacciones if i["juego"] == juego]
        
    # Calcular estadísticas básicas
    partidas_ganadas = len([i for i in interacciones if i["resultado"] == "Ganada"])
    partidas_perdidas = len([i for i in interacciones if i["resultado"] == "Perdida"])
    total_partidas = len(interacciones)
    
    # Calcular porcentaje de victorias
    porcentaje_victoria = 0
    if total_partidas > 0:
        porcentaje_victoria = (partidas_ganadas / total_partidas) * 100

    return jsonify({
        "jugador": jugador,
        "juego_filtrado": juego,
        "total_partidas": total_partidas,
        "ganadas": partidas_ganadas,
        "perdidas": partidas_perdidas,
        "porcentaje_victoria": f"{porcentaje_victoria:.2f}%"
    })

if __name__ == '__main__':
    app.run(debug=True)