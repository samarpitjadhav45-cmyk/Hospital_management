from flask import Flask, render_template, request, jsonify
from datetime import datetime

app = Flask(__name__)

hospital_db = {
    "patients": [
        {'name': 'Aarav Sharma', 'p_id': 101, 'age': 34, 'disease': 'Hypertension'},
        {'name': 'Priya Patel', 'p_id': 102, 'age': 29, 'disease': 'Type 2 Diabetes'}
    ],
    "doctors": [
        {'name': 'Dr. Ananya Iyer', 'doc_id': 201, 'specialty': 'Cardiology', 'consultation_fee': 1500},
        {'name': 'Dr. Vikram Malhotra', 'doc_id': 202, 'specialty': 'Endocrinology', 'consultation_fee': 1200}
    ],
    "consultations": [],
    "bills": [],
    "pricing_catalog": {
        "icu_bed_per_day": 7500,
        "oxygen_cylinder_per_unit": 1200,
        "equipment_per_day": {
            "ventilator": 5000,
            "cardiac_monitor": 1800,
            "infusion_pump": 900,
            "defibrillator": 2500
        }
    },
    "yearly_expenses": {
        "staff_salaries": 4500000,
        "medical_supplies": 1800000,
        "facility_utilities": 600000,
        "machinery_maintenance": 1200000
    }
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/patients', methods=['GET'])
def get_patients():
    return jsonify(hospital_db["patients"])

@app.route('/api/patients', methods=['POST'])
def add_patient():
    data = request.json or {}
    try:
        new_patient = {
            'name': data['name'],
            'p_id': int(data['p_id']),
            'age': int(data['age']),
            'disease': data['disease']
        }
        hospital_db["patients"].append(new_patient)
        return jsonify({'message': 'Success', 'patient': new_patient}), 201
    except:
        return jsonify({'error': 'Invalid data'}), 400

@app.route('/api/patients/search/<int:p_id>', methods=['GET'])
def search_patient(p_id):
    match = [s for s in hospital_db["patients"] if s['p_id'] == p_id]
    if match: return jsonify(match[0])
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/doctors', methods=['POST'])
def add_doctor():
    data = request.json or {}
    new_doc = {
        'name': data['name'], 'doc_id': int(data['doc_id']),
        'specialty': data['specialty'], 'consultation_fee': int(data['consultation_fee'])
    }
    hospital_db["doctors"].append(new_doc)
    return jsonify({'message': 'Success'}), 201

@app.route('/api/consultations', methods=['POST'])
def schedule_consultation():
    data = request.json or {}
    new_consult = {
        'consult_id': len(hospital_db["consultations"]) + 501,
        'p_id': int(data['p_id']), 'doc_id': int(data['doc_id']), 'notes': data['notes']
    }
    hospital_db["consultations"].append(new_consult)
    return jsonify({'message': 'Success'}), 201

@app.route('/api/billing/generate', methods=['POST'])
def generate_patient_bill():
    data = request.json or {}
    p_id = int(data['p_id'])
    base_charges = int(data['base_charges'])
    icu_days = int(data['icu_days'])
    oxygen_units = int(data['oxygen_cylinders'])
    equipment_requested = data.get('equipment_used', [])
    
    catalog = hospital_db["pricing_catalog"]
    icu_total = icu_days * catalog["icu_bed_per_day"]
    oxygen_total = oxygen_units * catalog["oxygen_cylinder_per_unit"]
    
    equipment_total = 0
    for eq in equipment_requested:
        if eq in catalog["equipment_per_day"]:
            equipment_total += catalog["equipment_per_day"][eq] * (icu_days if icu_days > 0 else 1)
            
    grand_total = base_charges + icu_total + oxygen_total + equipment_total
    
    new_bill = {'bill_id': len(hospital_db["bills"]) + 801, 'p_id': p_id, 'total': grand_total, 'status': data['status']}
    hospital_db["bills"].append(new_bill)
    return jsonify({'message': 'Success', 'invoice': new_bill}), 201

@app.route('/api/finances/report', methods=['GET'])
def generate_financial_report():
    total_revenue = sum(bill['total'] for bill in hospital_db["bills"] if bill['status'] == 'Paid')
    total_expenses = sum(hospital_db["yearly_expenses"].values())
    return jsonify({
        'gross_revenue_collected': total_revenue,
        'fixed_yearly_expenses': total_expenses,
        'expense_breakdown': hospital_db["yearly_expenses"],
        'net_operating_profit_loss': total_revenue - total_expenses,
        'report_timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)