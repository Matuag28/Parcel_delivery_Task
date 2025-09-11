from flask import Flask, request, redirect, url_for, render_template
from parcel_processor import ParcelProcessor
from database_manager import DatabaseManager
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    message = None
    if request.method == 'POST':
        if 'file' not in request.files:
            message = 'No file part'
        else:
            file = request.files['file']
            if file.filename == '':
                message = 'No selected file'
            elif file and file.filename.endswith('.xml'):
                filename = file.filename
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                processor = ParcelProcessor(filepath)
                processor.parse_and_save()
                message = 'File processed and data saved to the database successfully!'
    return render_template('upload.html', message=message)

@app.route('/departments')
def list_departments():
    with DatabaseManager() as db:
        departments = db.get_departments()
        parcels = db.get_all_parcels_with_recipient()
    dept_parcels = {dept[0]: [] for dept in departments}
    for parcel in parcels:
        parcel_id, weight, value, name, street, house_number, postal_code, city = parcel
        for dept in departments:
            dept_id, dept_name, rule = dept
            try:
                if eval(rule, {"__builtins__": None}, {"weight": weight, "value": value}):
                    dept_parcels[dept_id].append({
                        'parcel_id': parcel_id,
                        'weight': weight,
                        'value': value,
                        'recipient': f"{name}, {street} {house_number}, {postal_code} {city}"
                    })
                    # Do NOT break; allow parcel to be assigned to multiple departments (e.g., Insurance and Regular)
            except Exception:
                pass
    return render_template('departments.html', departments=departments, dept_parcels=dept_parcels)

@app.route('/departments/add', methods=['GET', 'POST'])
def add_department():
    if request.method == 'POST':
        name = request.form['name']
        rule = request.form['rule']
        with DatabaseManager() as db:
            db.add_department(name, rule)
        return redirect(url_for('list_departments'))
    return render_template('add_department.html')

@app.route('/departments/edit/<int:dept_id>', methods=['GET', 'POST'])
def edit_department(dept_id):
    with DatabaseManager() as db:
        departments = db.get_departments()
        dept = next((d for d in departments if d[0] == dept_id), None)
        if not dept:
            return 'Department not found', 404
        if request.method == 'POST':
            name = request.form['name']
            rule = request.form['rule']
            db.update_department(dept_id, name, rule)
            return redirect(url_for('list_departments'))
    return render_template('edit_department.html', dept=dept)

@app.route('/departments/delete/<int:dept_id>')
def delete_department(dept_id):
    with DatabaseManager() as db:
        db.delete_department(dept_id)
    return redirect(url_for('list_departments'))

@app.route('/assignments')
def show_assignments():
    with DatabaseManager() as db:
        departments = db.get_departments()
        parcels = db.get_all_parcels_with_recipient()
    assignments = []
    # Find the names of weight-based departments
    weight_depts = [d[1] for d in departments if d[1] != "Insurance"]
    for parcel in parcels:
        parcel_id, weight, value, name, street, house_number, postal_code, city = parcel
        insurance_approval = "No"
        weight_department = "None"
        # Check Insurance
        for dept in departments:
            dept_id, dept_name, rule = dept
            if dept_name == "Insurance":
                try:
                    if eval(rule, {"__builtins__": None}, {"weight": weight, "value": value}):
                        insurance_approval = "Yes"
                except Exception:
                    pass
        # Check weight-based departments
        for dept in departments:
            dept_id, dept_name, rule = dept
            if dept_name != "Insurance":
                try:
                    if eval(rule, {"__builtins__": None}, {"weight": weight, "value": value}):
                        weight_department = dept_name
                        break
                except Exception:
                    pass
        assignments.append({
            'parcel_id': parcel_id,
            'weight': weight,
            'value': value,
            'recipient': f"{name}, {street} {house_number}, {postal_code} {city}",
            'insurance_approval': insurance_approval,
            'weight_department': weight_department
        })
    return render_template('assignments.html', assignments=assignments)

@app.route('/parcels')
def show_parcels():
    with DatabaseManager() as db:
        parcels = db.get_all_parcels_with_recipient()
    return render_template('parcels.html', parcels=parcels)

if __name__ == '__main__':
    app.run(debug=True) 