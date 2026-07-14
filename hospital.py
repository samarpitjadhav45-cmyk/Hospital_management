from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Core patient database matching your original structure
patient = [
    {'name': 'Aarav Sharma', 'p_id': 101, 'age': 34, 'disease': 'Hypertension'},
    {'name': 'Priya Patel', 'p_id': 102, 'age': 29, 'disease': 'Type 2 Diabetes'}
]

# Route to serve your professional HTML interface
@app.route('/')
def index():
    return render_template('index.html')

# API Link: Get all patients
@app.route('/api/patients', methods=['GET'])
def get_patients():
    return jsonify(patient)

# API Link: Register a new patient
@app.route('/api/patients', methods=['POST'])
def add_patient():
    data = request.json
    dic = {
        'name': data['name'],
        'p_id': int(data['p_id']),
        'age': int(data['age']),
        'disease': data['disease']
    }
    patient.append(dic)
    return jsonify({'message': 'Patient added successfully'})

# API Link: Search profiles
@app.route('/api/patients/search/<int:p_id>', methods=['GET'])
def search_patient(p_id):
    match = [s for s in patient if s['p_id'] == p_id]
    if match:
        return jsonify(match)
    return jsonify([]), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)