import os
import json
from datetime import datetime

# ─────────────────────────────────────────────
#  FILE PATHS  (CO3 – File Handling)
# ─────────────────────────────────────────────
PATIENTS_FILE    = "patients.json"
APPOINTMENTS_FILE = "appointments.json"
BILLING_FILE     = "billing.json"

# ─────────────────────────────────────────────
#  HELPER – load / save JSON files  (CO3)
# ─────────────────────────────────────────────
def load_data(filepath):
    """Load records from a JSON file; return empty dict if missing."""
    try:
        if os.path.exists(filepath):
            with open(filepath, "r") as f:
                return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[Warning] Could not read {filepath}: {e}")
    return {}

def save_data(filepath, data):
    """Persist records to a JSON file."""
    try:
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)
    except IOError as e:
        print(f"[Error] Could not save {filepath}: {e}")

# ─────────────────────────────────────────────
#  PATIENT MODULE  (CO1 + CO2)
# ─────────────────────────────────────────────
def generate_patient_id(patients: dict) -> str:
    """Auto-increment patient IDs: P001, P002, …"""
    return f"P{len(patients) + 1:03d}"

def register_patient(patients: dict):
    print("\n--- Register New Patient ---")
    name = input("Patient Name       : ").strip()
    if not name:
        print("[Error] Name cannot be empty.")
        return

    # CO1 – data types & validation
    while True:
        try:
            age = int(input("Age                : "))
            if age <= 0:
                raise ValueError
            break
        except ValueError:
            print("[Error] Please enter a valid positive integer for age.")

    gender = input("Gender (M/F/Other) : ").strip().upper()
    contact = input("Contact Number     : ").strip()
    disease = input("Disease / Complaint: ").strip()
    doctor  = input("Doctor Name        : ").strip()

    pid = generate_patient_id(patients)
    # CO2 – dictionary to store patient record
    patients[pid] = {
        "name"   : name,
        "age"    : age,
        "gender" : gender,
        "contact": contact,
        "disease": disease,
        "doctor" : doctor,
        "registered_on": datetime.now().strftime("%Y-%m-%d %H:%M")
    }
    save_data(PATIENTS_FILE, patients)
    print(f"\n[Success] Patient registered! ID: {pid}")

def view_all_patients(patients: dict):
    print("\n--- All Patients ---")
    if not patients:
        print("No patients found.")
        return
    print(f"{'ID':<6} {'Name':<20} {'Age':<5} {'Gender':<8} {'Disease':<20} {'Doctor':<20}")
    print("-" * 80)
    for pid, info in patients.items():
        print(f"{pid:<6} {info['name']:<20} {info['age']:<5} {info['gender']:<8} "
              f"{info['disease']:<20} {info['doctor']:<20}")

def search_patient(patients: dict):
    print("\n--- Search Patient ---")
    keyword = input("Enter Patient ID or Name: ").strip().lower()
    found = False
    for pid, info in patients.items():
        if keyword == pid.lower() or keyword in info["name"].lower():
            print(f"\nID      : {pid}")
            for key, val in info.items():
                print(f"{key.capitalize():<15}: {val}")
            found = True
    if not found:
        print("No matching patient found.")

def update_patient(patients: dict):
    print("\n--- Update Patient Record ---")
    pid = input("Enter Patient ID to update: ").strip().upper()
    if pid not in patients:
        print("[Error] Patient not found.")
        return
    print(f"Updating record for: {patients[pid]['name']}")
    print("Press ENTER to keep existing value.\n")

    for field in ["name", "contact", "disease", "doctor"]:
        new_val = input(f"New {field} [{patients[pid][field]}]: ").strip()
        if new_val:
            patients[pid][field] = new_val

    save_data(PATIENTS_FILE, patients)
    print("[Success] Patient record updated.")

def delete_patient(patients: dict, appointments: dict, billing: dict):
    print("\n--- Delete Patient ---")
    pid = input("Enter Patient ID to delete: ").strip().upper()
    if pid not in patients:
        print("[Error] Patient not found.")
        return
    confirm = input(f"Delete {patients[pid]['name']}? (yes/no): ").strip().lower()
    if confirm == "yes":
        del patients[pid]
        # cascade-delete related records
        appointments.pop(pid, None)
        billing.pop(pid, None)
        save_data(PATIENTS_FILE, patients)
        save_data(APPOINTMENTS_FILE, appointments)
        save_data(BILLING_FILE, billing)
        print("[Success] Patient and related records deleted.")
    else:
        print("Delete cancelled.")

# ─────────────────────────────────────────────
#  APPOINTMENT MODULE  (CO1 + CO2)
# ─────────────────────────────────────────────
def book_appointment(patients: dict, appointments: dict):
    print("\n--- Book Appointment ---")
    pid = input("Patient ID: ").strip().upper()
    if pid not in patients:
        print("[Error] Patient not found. Please register first.")
        return

    date = input("Appointment Date (YYYY-MM-DD): ").strip()
    time = input("Appointment Time (HH:MM)    : ").strip()

    # CO1 – check for conflicts
    slot = f"{date} {time}"
    doctor = patients[pid]["doctor"]
    for existing_pid, appt in appointments.items():
        if appt.get("slot") == slot and appt.get("doctor") == doctor:
            print(f"[Error] Dr. {doctor} already has an appointment at {slot}.")
            return

    appointments[pid] = {
        "patient_name": patients[pid]["name"],
        "doctor"      : doctor,
        "slot"        : slot,
        "status"      : "Scheduled"
    }
    save_data(APPOINTMENTS_FILE, appointments)
    print(f"[Success] Appointment booked for {patients[pid]['name']} on {slot} with Dr. {doctor}.")

def view_appointments(appointments: dict):
    print("\n--- All Appointments ---")
    if not appointments:
        print("No appointments found.")
        return
    print(f"{'PID':<6} {'Patient':<20} {'Doctor':<20} {'Slot':<18} {'Status':<12}")
    print("-" * 78)
    for pid, appt in appointments.items():
        print(f"{pid:<6} {appt['patient_name']:<20} {appt['doctor']:<20} "
              f"{appt['slot']:<18} {appt['status']:<12}")

def cancel_appointment(appointments: dict):
    print("\n--- Cancel Appointment ---")
    pid = input("Patient ID: ").strip().upper()
    if pid not in appointments:
        print("[Error] No appointment found for this patient.")
        return
    appointments[pid]["status"] = "Cancelled"
    save_data(APPOINTMENTS_FILE, appointments)
    print("[Success] Appointment cancelled.")

# ─────────────────────────────────────────────
#  BILLING MODULE  (CO1 + CO2 + CO3)
# ─────────────────────────────────────────────
CONSULTATION_FEE = 500  # default consultation fee (₹)

def generate_bill(patients: dict, billing: dict):
    print("\n--- Generate Bill ---")
    pid = input("Patient ID: ").strip().upper()
    if pid not in patients:
        print("[Error] Patient not found.")
        return

    patient = patients[pid]
    print(f"\nGenerating bill for: {patient['name']}")
    print(f"Consultation Fee   : ₹{CONSULTATION_FEE}")

    # CO1 – numeric input & validation
    while True:
        try:
            medicine_cost = float(input("Medicine Cost (₹)  : "))
            if medicine_cost < 0:
                raise ValueError
            break
        except ValueError:
            print("[Error] Enter a valid non-negative amount.")

    while True:
        try:
            test_cost = float(input("Test/Lab Cost (₹)  : "))
            if test_cost < 0:
                raise ValueError
            break
        except ValueError:
            print("[Error] Enter a valid non-negative amount.")

    total = CONSULTATION_FEE + medicine_cost + test_cost

    billing[pid] = {
        "patient_name"    : patient["name"],
        "doctor"          : patient["doctor"],
        "consultation_fee": CONSULTATION_FEE,
        "medicine_cost"   : medicine_cost,
        "test_cost"       : test_cost,
        "total"           : total,
        "generated_on"    : datetime.now().strftime("%Y-%m-%d %H:%M"),
        "paid"            : False
    }
    save_data(BILLING_FILE, billing)
    print_bill(pid, billing[pid])

def print_bill(pid, bill):
    print("\n" + "=" * 45)
    print("       ALLIANCE HOSPITAL BILL")
    print("=" * 45)
    print(f"  Patient ID    : {pid}")
    print(f"  Patient Name  : {bill['patient_name']}")
    print(f"  Doctor        : {bill['doctor']}")
    print(f"  Date          : {bill['generated_on']}")
    print("-" * 45)
    print(f"  Consultation  : ₹{bill['consultation_fee']:>8.2f}")
    print(f"  Medicines     : ₹{bill['medicine_cost']:>8.2f}")
    print(f"  Lab / Tests   : ₹{bill['test_cost']:>8.2f}")
    print("-" * 45)
    print(f"  TOTAL         : ₹{bill['total']:>8.2f}")
    print(f"  Status        : {'PAID' if bill['paid'] else 'UNPAID'}")
    print("=" * 45)

def view_bill(billing: dict):
    print("\n--- View Bill ---")
    pid = input("Patient ID: ").strip().upper()
    if pid not in billing:
        print("[Error] No bill found for this patient.")
        return
    print_bill(pid, billing[pid])

def mark_paid(billing: dict):
    print("\n--- Mark Bill as Paid ---")
    pid = input("Patient ID: ").strip().upper()
    if pid not in billing:
        print("[Error] No bill found for this patient.")
        return
    billing[pid]["paid"] = True
    save_data(BILLING_FILE, billing)
    print(f"[Success] Bill for {billing[pid]['patient_name']} marked as PAID.")

def view_all_bills(billing: dict):
    print("\n--- All Bills ---")
    if not billing:
        print("No bills found.")
        return
    print(f"{'PID':<6} {'Patient':<20} {'Total':>10}  {'Status'}")
    print("-" * 50)
    for pid, bill in billing.items():
        status = "PAID" if bill["paid"] else "UNPAID"
        print(f"{pid:<6} {bill['patient_name']:<20} ₹{bill['total']:>8.2f}  {status}")

# ─────────────────────────────────────────────
#  REPORT  (CO2 + CO3)
# ─────────────────────────────────────────────
def summary_report(patients, appointments, billing):
    print("\n" + "=" * 40)
    print("         HOSPITAL SUMMARY REPORT")
    print("=" * 40)
    print(f"  Total Patients     : {len(patients)}")
    print(f"  Total Appointments : {len(appointments)}")
    scheduled  = sum(1 for a in appointments.values() if a["status"] == "Scheduled")
    cancelled  = sum(1 for a in appointments.values() if a["status"] == "Cancelled")
    print(f"    - Scheduled      : {scheduled}")
    print(f"    - Cancelled      : {cancelled}")
    print(f"  Total Bills        : {len(billing)}")
    total_rev  = sum(b["total"] for b in billing.values() if b["paid"])
    pending    = sum(b["total"] for b in billing.values() if not b["paid"])
    print(f"  Revenue Collected  : ₹{total_rev:.2f}")
    print(f"  Pending Payment    : ₹{pending:.2f}")
    print("=" * 40)

# ─────────────────────────────────────────────
#  MENUS
# ─────────────────────────────────────────────
def patient_menu(patients, appointments, billing):
    while True:
        print("\n=== PATIENT MANAGEMENT ===")
        print(" 1. Register Patient")
        print(" 2. View All Patients")
        print(" 3. Search Patient")
        print(" 4. Update Patient")
        print(" 5. Delete Patient")
        print(" 0. Back")
        choice = input("Choice: ").strip()
        if   choice == "1": register_patient(patients)
        elif choice == "2": view_all_patients(patients)
        elif choice == "3": search_patient(patients)
        elif choice == "4": update_patient(patients)
        elif choice == "5": delete_patient(patients, appointments, billing)
        elif choice == "0": break
        else: print("[Error] Invalid option.")

def appointment_menu(patients, appointments):
    while True:
        print("\n=== APPOINTMENT MANAGEMENT ===")
        print(" 1. Book Appointment")
        print(" 2. View All Appointments")
        print(" 3. Cancel Appointment")
        print(" 0. Back")
        choice = input("Choice: ").strip()
        if   choice == "1": book_appointment(patients, appointments)
        elif choice == "2": view_appointments(appointments)
        elif choice == "3": cancel_appointment(appointments)
        elif choice == "0": break
        else: print("[Error] Invalid option.")

def billing_menu(patients, billing):
    while True:
        print("\n=== BILLING MANAGEMENT ===")
        print(" 1. Generate Bill")
        print(" 2. View Bill")
        print(" 3. View All Bills")
        print(" 4. Mark Bill as Paid")
        print(" 0. Back")
        choice = input("Choice: ").strip()
        if   choice == "1": generate_bill(patients, billing)
        elif choice == "2": view_bill(billing)
        elif choice == "3": view_all_bills(billing)
        elif choice == "4": mark_paid(billing)
        elif choice == "0": break
        else: print("[Error] Invalid option.")

# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    # CO3 – load persisted data on startup
    patients     = load_data(PATIENTS_FILE)
    appointments = load_data(APPOINTMENTS_FILE)
    billing      = load_data(BILLING_FILE)

    print("\n" + "=" * 45)
    print("   ALLIANCE HOSPITAL MANAGEMENT SYSTEM")
    print("=" * 45)

    while True:
        print("\n=== MAIN MENU ===")
        print(" 1. Patient Management")
        print(" 2. Appointment Management")
        print(" 3. Billing Management")
        print(" 4. Summary Report")
        print(" 0. Exit")
        choice = input("Choice: ").strip()

        if   choice == "1": patient_menu(patients, appointments, billing)
        elif choice == "2": appointment_menu(patients, appointments)
        elif choice == "3": billing_menu(patients, billing)
        elif choice == "4": summary_report(patients, appointments, billing)
        elif choice == "0":
            print("Exiting... Goodbye!")
            break
        else:
            print("[Error] Invalid option. Please try again.")

if __name__ == "__main__":
    main()
